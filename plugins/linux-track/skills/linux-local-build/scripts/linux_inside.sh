#!/usr/bin/env bash
# The part of linux_local.sh that runs inside the VM, as root:
#   linux_inside.sh <amd64|arm64> <the hand-over folder, as the VM sees it>
# It keeps one build root per architecture in /srv/<release>-<arch> (an older Ubuntu,
# made once with debootstrap), builds there, installs the package, opens it as an
# ordinary user on a virtual screen, takes a picture, and removes it. An AppImage is
# opened in a second root, /srv/bare-<arch>: a Debian with no WebKit and no GTK, where
# what the file lacks shows.
case "${1:-}" in -h|--help|"") awk 'NR>1 && !/^#/{exit} NR>1{sub(/^# ?/,""); print}' "$0"; exit 0;; esac
set -euo pipefail
# What is packed is for every user, and commands sent into a VM may start with umask 077.
umask 022
ARCH=$1 IN=$2
# shellcheck disable=SC1091
. "$IN/env.sh"   # BASE NODE CLI BUNDLES REL_APP OPEN WAIT APT FORBID KEY BARE PREPARE
J=/srv/$BASE-$ARCH; R=/srv/bare-$ARCH; export DEBIAN_FRONTEND=noninteractive
appimage=0; case ",$BUNDLES," in *,appimage,*) appimage=1;; esac
case $ARCH in
  amd64) URL=http://archive.ubuntu.com/ubuntu N=x64;;
  arm64) URL=http://ports.ubuntu.com/ubuntu-ports N=arm64;;
  *) echo "amd64 or arm64" >&2; exit 2;;
esac

# Another build in the same root — this script's or a project's own — shares its mounts
# and its package database. Two at once is how a root ends up half-installed.
for p in /proc/[0-9]*; do
  case "$(readlink "$p/root" 2>/dev/null)" in "$J"|"$R")
    echo "another build is running in $(readlink "$p/root") ($(cat "$p/comm" 2>/dev/null)); wait for it and run again" >&2; exit 3;;
  esac
done
# Only what this run mounted is unmounted at the end.
MINE=""
join() { mountpoint -q "$1" && return 0; mount "${@:2}" "$1"; MINE="$1 $MINE"; }
off() { for m in $MINE; do umount "$m" 2>/dev/null || umount -l "$m" || true; done; MINE=""; }
trap off EXIT

# A root is whole when apt is in it and debootstrap's own folder is gone.
whole() { [ -x "$1/usr/bin/apt-get" ] && [ ! -d "$1/debootstrap" ]; }
system() {  # <folder> <release> <mirror> <components>
  command -v debootstrap >/dev/null || apt-get install -y debootstrap >/dev/null
  # A root that is not whole is made anew, once nothing of the VM is joined to it.
  ! grep -q " $1/" /proc/mounts || { echo "$1 is not whole and something is mounted in it: unmount it by hand" >&2; exit 3; }
  rm -rf --one-file-system "$1"
  debootstrap --foreign --arch="$ARCH" --variant=minbase --components="$4" "$2" "$1" "$3" | tail -1
  # Rosetta reads /proc, which the second stage would take away in the middle.
  join "$1/proc" -t proc proc; printf '\nsetup_proc () { :; }\n' >> "$1/debootstrap/functions"
  chroot "$1" /debootstrap/debootstrap --second-stage | tail -1
}
if ! whole "$J"; then
  system "$J" "$BASE" "$URL" main,universe
  printf 'deb %s %s main universe\ndeb %s %s-updates main universe\ndeb %s %s-security main universe\n' \
    "$URL" "$BASE" "$URL" "$BASE" "$URL" "$BASE" > "$J/etc/apt/sources.list"
fi
join "$J/proc" -t proc proc; join "$J/dev" --bind /dev; join "$J/sys" -t sysfs sys
cp /etc/resolv.conf "$J/etc/resolv.conf"

W="$J/work"; mkdir -p "$W/$KEY" "$W/out"; rm -rf "$W/$KEY/src" "$W/out"/*; mkdir -p "$W/$KEY/src"
tar xzf "$IN/src.tgz" -C "$W/$KEY/src"; tar xzf "$IN/dist.tgz" -C "$W/$KEY/src"
cp "$IN/env.sh" "$IN/appimage_licenses.py" "$W/"; rm -f "$W"/prepare.*
[ -z "$PREPARE" ] || cp "$IN/$PREPARE" "$W/"
printf "ARCH='%s'\nN='%s'\n" "$ARCH" "$N" >> "$W/env.sh"

cat > "$W/build.sh" <<'U'
set -euo pipefail; umask 022
. /work/env.sh
export HOME=/root PATH=/root/.cargo/bin:/opt/node/bin:$PATH CI=true DEBIAN_FRONTEND=noninteractive
appimage=0; case ",$BUNDLES," in *,appimage,*) appimage=1;; esac
BINNAME=""

PK="ca-certificates curl build-essential pkg-config libwebkit2gtk-4.1-dev libgtk-3-dev file xz-utils binutils xvfb dbus-x11 imagemagick python3 $APT"
# What Tauri's AppImage bundler and linuxdeploy call, and what packs the file again.
[ $appimage = 1 ] && PK="$PK wget xdg-utils librsvg2-dev patchelf desktop-file-utils squashfs-tools"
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

# ── AppImage ──
# Tauri gathers the libraries. What may not be given is taken out by the project's own
# script, the licences of what is left are checked, and the file is packed again.
if [ $appimage = 1 ]; then
  B="$T/release/bundle/appimage"; I="$(ls "$B"/*.AppImage | sort | sed -n 1p)"
  rm -rf /work/ai; cp -a "$B"/*.AppDir /work/ai
  if [ -n "$PREPARE" ]; then
    P="/work/$PREPARE"
    case "$P" in *.mjs|*.js) node "$P" /work/ai;; *.py) python3 "$P" /work/ai;; *) bash "$P" /work/ai;; esac
    # What runs an AppImage is an ELF file, and the packed files begin where it ends.
    head -c "$(python3 -c 'import struct,sys; b=open(sys.argv[1],"rb").read(64); print(struct.unpack_from("<Q",b,40)[0]+struct.unpack_from("<H",b,58)[0]*struct.unpack_from("<H",b,60)[0])' "$I")" "$I" > /work/runtime
    rm -f /work/fs; mksquashfs /work/ai /work/fs -root-owned -noappend -comp zstd -Xcompression-level 19 -b 1M -quiet -no-progress
    cat /work/runtime /work/fs > /work/out/p.AppImage; rm -f /work/fs /work/runtime
    # Tauri signed the file it made. This one is another file: sign it again.
    echo "AppImage: packed again after $PREPARE — Tauri's .sig is not of this file" >> /work/out/report.txt
  else
    cp "$I" /work/out/p.AppImage
    ls "$B"/*.AppImage.sig >/dev/null 2>&1 && cp "$B"/*.AppImage.sig /work/out/p.AppImage.sig
  fi
  chmod 755 /work/out/p.AppImage
  echo "AppImage: $(du -h /work/out/p.AppImage | cut -f1)" >> /work/out/report.txt
  # What is packed, and under what licence. A failure here fails the build, after the
  # lists are written.
  allow=""; [ -f "/work/$KEY/src/$REL_APP/src-tauri/appimage-licenses.allow" ] && allow="--allow /work/$KEY/src/$REL_APP/src-tauri/appimage-licenses.allow"
  # shellcheck disable=SC2086
  python3 /work/appimage_licenses.py /work/ai --own "$(basename "$BINPATH")" --own AppRun --own AppRun.wrapped $allow --out /work/out \
    > /work/out/licenses.txt || echo "LICENCES FAILED" >> /work/out/report.txt
  grep -E "^Read| ok: |FORBIDDEN|UNOWNED|^FAILED|^Passed" /work/out/licenses.txt || true
  rm -rf /work/ai
  if [ "$BARE" = skip ]; then
    look "env APPIMAGE_EXTRACT_AND_RUN=1 /work/out/p.AppImage" /tmp/shot-appimage.png
    echo "AppImage: opened as an ordinary user in the build root, where WebKit is installed" >> /work/out/report.txt
    cp /tmp/shot-appimage.png /work/out/shot-appimage.png
  fi
fi
basename "$BINPATH" > /work/out/binary
cat /work/out/report.txt
U
chroot "$J" bash /work/build.sh

O="$W/out"
# ── The AppImage in a system that has nothing of WebKit or of GTK ──
# What it lacks shows here, and not in the root it was made in.
if [ $appimage = 1 ] && [ "$BARE" != skip ]; then
  whole "$R" || system "$R" "$BARE" http://deb.debian.org/debian main
  join "$R/proc" -t proc proc; join "$R/dev" --bind /dev
  cp /etc/resolv.conf "$R/etc/resolv.conf"; mkdir -p "$R/try"; rm -rf "$R/try"/*
  cp "$O/p.AppImage" "$R/try/p.AppImage"
  # Rosetta does not run a file with the AppImage mark in its head, so the copy that is
  # tried is without those three bytes. The file that ships is not touched.
  [ "$ARCH" = amd64 ] && printf '\0\0\0' | dd of="$R/try/p.AppImage" bs=1 seek=8 conv=notrunc status=none
  DOC=""; if [ -n "$OPEN" ]; then cp "$W/$KEY/src/$OPEN" "$R/try/doc.${OPEN##*.}"; chmod 644 "$R/try/doc.${OPEN##*.}"; DOC="/try/doc.${OPEN##*.}"; fi
  BINNAME="$(cat "$O/binary")"
  cat > "$R/try/try.sh" <<U
set -euo pipefail; umask 022; export DEBIAN_FRONTEND=noninteractive
# What a desktop has, and an AppImage leaves to it.
PK="xvfb xauth dbus-x11 imagemagick procps libgl1 libegl1 libgles2 libgbm1 libharfbuzz0b libfribidi0 libx11-xcb1 libwayland-client0 libstdc++6 libgpg-error0 libgmp10 libfontconfig1 libcom-err2"
mark="/try-apt-\$(printf '%s' "\$PK" | md5sum | cut -c1-12)"
if [ ! -f "\$mark" ]; then apt-get update >/dev/null; apt-get install -y --no-install-recommends \$PK | tail -1; touch "\$mark"; fi
if dpkg -l | grep -qE 'webkit|libgtk'; then echo "this root has WebKit or GTK installed: it proves nothing about the AppImage" >&2; exit 1; fi
cat > /try/run.sh <<'I'
export HOME=/tmp/home; mkdir -p \$HOME
/try/p.AppImage --appimage-extract-and-run $DOC & P=\$!
sleep $WAIT; import -window root /tmp/shot.png
W=\$(pgrep -x '${BINNAME:0:15}' | sed -n 1p)
[ -n "\$W" ] && grep -q 'appimage_extracted.*libwebkit2gtk' "/proc/\$W/maps" && echo runs, by its own WebKit
kill \$W \$P 2>/dev/null
I
rm -rf /tmp/shot.png /tmp/home; chmod 1777 /tmp
su nobody -s /bin/bash -c 'xvfb-run -a -s "-screen 0 1300x860x24" dbus-run-session bash /try/run.sh' 2>/dev/null | grep runs
U
  chroot "$R" bash /try/try.sh
  cp "$R/tmp/shot.png" "$O/shot-appimage.png"
  echo "AppImage: opened as an ordinary user in Debian $BARE with no WebKit and no GTK, and the WebKit that ran was its own" >> "$O/report.txt"
  cat "$O/report.txt" | tail -1
fi
[ -f "$O/p.deb" ] && cp "$O/p.deb" "$IN/$ARCH.deb"
[ -f "$O/shot.png" ] && cp "$O/shot.png" "$IN/$ARCH.png"
[ -f "$O/p.AppImage" ] && cp "$O/p.AppImage" "$IN/$ARCH.AppImage"
[ -f "$O/p.AppImage.sig" ] && cp "$O/p.AppImage.sig" "$IN/$ARCH.AppImage.sig"
[ -f "$O/shot-appimage.png" ] && cp "$O/shot-appimage.png" "$IN/$ARCH.appimage.png"
for f in report.txt licenses.txt licenses.tsv sources.tsv; do [ -f "$O/$f" ] && cp "$O/$f" "$IN/$ARCH.$f"; done
! grep -q "LICENCES FAILED" "$O/report.txt"
