#!/usr/bin/env bash
# The part of linux_local.sh that runs inside the VM, as root:
#   linux_inside.sh <amd64|arm64> <the hand-over folder, as the VM sees it>
# It keeps one build root per architecture in /srv/<release>-<arch> (an older Ubuntu,
# made once with debootstrap), builds there, installs the package, opens it as an
# ordinary user on a virtual screen, takes a picture, and removes it.
case "${1:-}" in -h|--help|"") awk 'NR>1 && !/^#/{exit} NR>1{sub(/^# ?/,""); print}' "$0"; exit 0;; esac
set -euo pipefail
# What is packed is for every user, and commands sent into a VM may start with umask 077.
umask 022
ARCH=$1 IN=$2
# shellcheck disable=SC1091
. "$IN/env.sh"   # BASE NODE CLI BUNDLES REL_APP OPEN WAIT APT FORBID KEY
J=/srv/$BASE-$ARCH; export DEBIAN_FRONTEND=noninteractive
case $ARCH in
  amd64) URL=http://archive.ubuntu.com/ubuntu N=x64;;
  arm64) URL=http://ports.ubuntu.com/ubuntu-ports N=arm64;;
  *) echo "amd64 or arm64" >&2; exit 2;;
esac

# Another build in the same root — this script's or a project's own — shares its mounts
# and its package database. Two at once is how a root ends up half-installed.
for p in /proc/[0-9]*; do
  if [ "$(readlink "$p/root" 2>/dev/null)" = "$J" ]; then
    echo "another build is running in $J ($(cat "$p/comm" 2>/dev/null)); wait for it and run again" >&2; exit 3
  fi
done
# Only what this run mounted is unmounted at the end.
MINE=""
join() { mountpoint -q "$J/$1" && return 0; shift; mount "$@"; MINE="${@: -1} $MINE"; }
off() { for m in $MINE; do umount "$m" 2>/dev/null || umount -l "$m" || true; done; MINE=""; }
trap off EXIT

# A root is whole when apt is in it and debootstrap's own folder is gone.
if [ ! -x "$J/usr/bin/apt-get" ] || [ -d "$J/debootstrap" ]; then
  command -v debootstrap >/dev/null || apt-get install -y debootstrap >/dev/null
  # A root that is not whole is made anew, once nothing of the VM is joined to it.
  ! grep -q " $J/" /proc/mounts || { echo "$J is not whole and something is mounted in it: unmount it by hand" >&2; exit 3; }
  rm -rf --one-file-system "$J"
  debootstrap --foreign --arch="$ARCH" --variant=minbase --components=main,universe "$BASE" "$J" "$URL" | tail -1
  # Rosetta reads /proc, which the second stage would take away in the middle.
  join proc -t proc proc "$J/proc"; printf '\nsetup_proc () { :; }\n' >> "$J/debootstrap/functions"
  chroot "$J" /debootstrap/debootstrap --second-stage | tail -1
  printf 'deb %s %s main universe\ndeb %s %s-updates main universe\ndeb %s %s-security main universe\n' \
    "$URL" "$BASE" "$URL" "$BASE" "$URL" "$BASE" > "$J/etc/apt/sources.list"
fi
join proc -t proc proc "$J/proc"; join dev --bind /dev "$J/dev"; join sys -t sysfs sys "$J/sys"
cp /etc/resolv.conf "$J/etc/resolv.conf"

W="$J/work"; mkdir -p "$W/$KEY" "$W/out"; rm -rf "$W/$KEY/src" "$W/out"/*; mkdir -p "$W/$KEY/src"
tar xzf "$IN/src.tgz" -C "$W/$KEY/src"; tar xzf "$IN/dist.tgz" -C "$W/$KEY/src"
cp "$IN/env.sh" "$IN/appimage_licenses.py" "$W/"
printf "ARCH='%s'\nN='%s'\n" "$ARCH" "$N" >> "$W/env.sh"

cat > "$W/build.sh" <<'U'
set -euo pipefail; umask 022
. /work/env.sh
export HOME=/root PATH=/root/.cargo/bin:/opt/node/bin:$PATH CI=true DEBIAN_FRONTEND=noninteractive
appimage=0; case ",$BUNDLES," in *,appimage,*) appimage=1;; esac

PK="ca-certificates curl build-essential pkg-config libwebkit2gtk-4.1-dev libgtk-3-dev file xz-utils binutils xvfb dbus-x11 imagemagick python3 $APT"
# What Tauri's AppImage bundler and linuxdeploy call. NOT TESTED: no AppImage has been
# built through this script yet.
[ $appimage = 1 ] && PK="$PK wget xdg-utils librsvg2-dev patchelf desktop-file-utils"
mark="/work/.apt-$(printf '%s' "$PK" | md5sum | cut -c1-12)"
if [ ! -f "$mark" ]; then
  apt-get update >/dev/null
  # shellcheck disable=SC2086
  apt-get install -y --no-install-recommends $PK | tail -1
  touch "$mark"
fi
if [ "$(/opt/node/bin/node -v 2>/dev/null || true)" != "$NODE" ]; then
  rm -rf /opt/node; mkdir -p /opt/node
  curl -fsSL "https://nodejs.org/dist/$NODE/node-$NODE-linux-$N.tar.xz" | tar xJ --strip-components=1 -C /opt/node
fi
command -v cargo >/dev/null || curl -fsSL https://sh.rustup.rs | sh -s -- -y --profile minimal 2>&1 | tail -1
mkdir -p /opt/cli; cd /opt/cli
[ -d node_modules/@tauri-apps/cli ] && [ "$(node -p "require('@tauri-apps/cli/package.json').version")" = "$CLI" ] \
  || npm i --no-audit --no-fund "@tauri-apps/cli@$CLI" | tail -1

T="/work/$KEY/target"; cd "/work/$KEY/src/$REL_APP"; rm -rf "$T/release/bundle"
# The web layer came built from the Mac. An AppImage's tools are AppImages themselves,
# and a build root has no FUSE to mount them with.
export APPIMAGE_EXTRACT_AND_RUN=1
CARGO_TARGET_DIR="$T" /opt/cli/node_modules/.bin/tauri build --bundles "$BUNDLES" \
  --config '{"build":{"beforeBuildCommand":""}}' 2>&1 | grep -vE "Compiling|Download" | tail -15

# No `head` in these pipes: it closes early, the writer dies of SIGPIPE, and pipefail
# turns that into a failed build with nothing printed.
BINPATH="$(find "$T/release" -maxdepth 1 -type f -perm -u+x ! -name '*.so' ! -name '*.d' | sort | sed -n 1p)"
if [ -n "$FORBID" ] && grep -a -q -- "$FORBID" "$BINPATH"; then
  echo "the binary carries \"$FORBID\": a build that checks itself is not for others" >&2; exit 1
fi
{
  echo "base: $BASE · arch: $ARCH · tauri-cli: $CLI · node: $NODE · $(rustc --version)"
  echo "binary: $(basename "$BINPATH")"
  echo "needs glibc: $(objdump -T "$BINPATH" | grep -o 'GLIBC_[0-9.]*' | sort -Vu | tail -1)"
} > /work/out/report.txt

# One run of the app, as a user and not as root: a file that only root can read shows here.
look() {  # <command> <picture>
  { echo "export HOME=/tmp/home; rm -rf \$HOME; mkdir -p \$HOME"
    echo "$1 ${OPEN:+\"/work/$KEY/src/$OPEN\"} & P=\$!"
    echo "sleep $WAIT; import -window root $2; kill -0 \$P && echo runs; kill \$P"; } > /work/run.sh
  rm -rf "$2" /tmp/home; chmod 1777 /tmp
  su nobody -s /bin/bash -c 'xvfb-run -a -s "-screen 0 1300x860x24" dbus-run-session bash /work/run.sh' 2>/dev/null | grep runs
}

if ls "$T"/release/bundle/deb/*.deb >/dev/null 2>&1; then
  cp "$T"/release/bundle/deb/*.deb /work/out/p.deb; chmod 644 /work/out/p.deb
  dpkg-deb -I /work/out/p.deb | grep -E "Package|Version|Architecture|Depends" | sed 's/^ *//' >> /work/out/report.txt
  PKG="$(dpkg-deb -f /work/out/p.deb Package)"
  BIN="$(dpkg-deb -c /work/out/p.deb | awk '$NF ~ /^(\.\/)?usr\/bin\/[^\/]+$/ && !b {b=$NF} END {print b}')"; BIN="${BIN##*/}"
  [ -n "$BIN" ] || { echo "the deb installs nothing in /usr/bin" >&2; exit 1; }
  apt-get install -y /work/out/p.deb | tail -1
  look "$BIN" /tmp/shot.png
  echo "deb: installed, opened as an ordinary user, and it runs" >> /work/out/report.txt
  cp /tmp/shot.png /work/out/shot.png
  apt-get remove -y "$PKG" | tail -1
fi

# ── AppImage. NOT TESTED: written from Tauri's documentation, never run to the end. ──
if [ $appimage = 1 ]; then
  cp "$T"/release/bundle/appimage/*.AppImage /work/out/p.AppImage; chmod 755 /work/out/p.AppImage
  ls "$T"/release/bundle/appimage/*.AppImage.sig >/dev/null 2>&1 && cp "$T"/release/bundle/appimage/*.AppImage.sig /work/out/p.AppImage.sig
  echo "AppImage: $(du -h /work/out/p.AppImage | cut -f1)" >> /work/out/report.txt
  look "env APPIMAGE_EXTRACT_AND_RUN=1 /work/out/p.AppImage" /tmp/shot-appimage.png
  echo "AppImage: opened as an ordinary user, and it runs" >> /work/out/report.txt
  cp /tmp/shot-appimage.png /work/out/shot-appimage.png
  # What was packed, and under what licence. A failure here fails the build, after the
  # lists are written.
  allow=""; [ -f "/work/$KEY/src/$REL_APP/src-tauri/appimage-licenses.allow" ] && allow="--allow /work/$KEY/src/$REL_APP/src-tauri/appimage-licenses.allow"
  # shellcheck disable=SC2086
  python3 /work/appimage_licenses.py /work/out/p.AppImage --own "$(basename "$BINPATH")" --own AppRun $allow --out /work/out \
    | tee /work/out/licenses.txt || echo "LICENCES FAILED" >> /work/out/report.txt
fi
cat /work/out/report.txt
U
chroot "$J" bash /work/build.sh

O="$W/out"
[ -f "$O/p.deb" ] && cp "$O/p.deb" "$IN/$ARCH.deb"
[ -f "$O/shot.png" ] && cp "$O/shot.png" "$IN/$ARCH.png"
[ -f "$O/p.AppImage" ] && cp "$O/p.AppImage" "$IN/$ARCH.AppImage"
[ -f "$O/p.AppImage.sig" ] && cp "$O/p.AppImage.sig" "$IN/$ARCH.AppImage.sig"
[ -f "$O/shot-appimage.png" ] && cp "$O/shot-appimage.png" "$IN/$ARCH.appimage.png"
for f in report.txt licenses.txt licenses.tsv sources.tsv; do [ -f "$O/$f" ] && cp "$O/$f" "$IN/$ARCH.$f"; done
! grep -q "LICENCES FAILED" "$O/report.txt"
