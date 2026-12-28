#!/usr/bin/env bash
# Build a Tauri app's Linux packages on a Mac, in a local Parallels VM — no GitHub
# Actions, no Linux PC. Each package is built in an older Ubuntu kept in a folder of the
# VM, so that it runs on older systems too; then it is installed there, opened as an
# ordinary user, photographed, and removed. Nothing is uploaded.
#
#   linux_local.sh check                    the VM, what it sees of the Mac, Rosetta
#   linux_local.sh build [amd64|arm64|all]  build, install, open, screenshot, remove
#   linux_local.sh licenses <amd64|arm64> <AppDir|file.AppImage> [--own NAME] [--allow FILE]
#   linux_local.sh licenses <amd64|arm64> --ldd <a binary inside the build root>
#                                           what is packed and under what licence, read in that
#                                           architecture's build root; exits 1 on GPL, AGPL, an
#                                           unowned binary, or a package nobody settled
#
# Run it from the app's directory (the one holding package.json and src-tauri/), or copy
# it into the repo together with linux_inside.sh. Everything app-specific is read from
# the project or set here:
#   LINUX_VM        the Parallels VM's name — a Linux on ARM       (required; `prlctl list -a`)
#   LINUX_APP_DIR   the Tauri project                               (default: the current directory)
#   LINUX_SRC       what to send to the VM, relative to the repo's root, space-separated
#                                                                   (default: the app directory)
#   LINUX_BUNDLES   deb | appimage | deb,appimage                   (default: deb)
#   LINUX_BASE      the Ubuntu release packages are built in        (default: jammy — 22.04)
#   LINUX_OPEN      a document to open in the installed app, relative to the repo's root
#                                                                   (default: none — the app opens empty)
#   LINUX_WAIT      seconds between opening and the screenshot      (default: 25)
#   LINUX_OUT       where the packages and pictures land            (default: <app>/release/linux/<version>)
#   LINUX_NAME      the file name's first part                      (default: productName)
#   LINUX_FRONTEND  the command that builds the web layer on the Mac, or `skip`
#                                                                   (default: build.beforeBuildCommand)
#   LINUX_NODE      the Node version inside the build root          (default: the Mac's `node -v`)
#   LINUX_APT       more apt packages the build needs, space-separated
#   LINUX_BARE     the Debian release an AppImage is opened in, in a root with no WebKit
#                   and no GTK, or `skip`                           (default: trixie — 13)
#   LINUX_APPIMAGE_PREPARE
#                   a script, relative to the repo's root or a full path, run in the
#                   build root as `<script> <AppDir>` before the AppImage is packed
#                   again: where a GPL library is taken out. A .mjs or .js runs with
#                   node, a .py with python3, anything else with bash.
#   LINUX_FORBID    a string that must not be in the shipped binary, e.g. the name of a
#                   self-test switch that only a test build carries
#   LINUX_VM_HOME   how the VM sees the Mac's $HOME                 (default: /media/psf/Home)
#   LINUX_STAGE     a Mac folder under $HOME for the hand-over      (default: a temporary one in ~/Library/Caches)
#
# One-time setup: Parallels Desktop with a Linux VM on ARM, the Mac's home folder shared
# with it, and Rosetta for Linux on:  prlctl set "<vm>" --rosetta-linux on
# (amd64 packages are built through Rosetta; without it, build arm64 only).

# -h / --help prints the header above and touches nothing.
case "${1:-}" in -h|--help|"") awk 'NR>1 && !/^#/{exit} NR>1{sub(/^# ?/,""); print}' "$0"; exit 0;; esac
set -euo pipefail

die() { echo "linux_local: $*" >&2; exit 1; }
HERE="$(cd "$(dirname "$0")" && pwd)"
command -v prlctl >/dev/null || die "prlctl is not here — Parallels Desktop is what drives the VM"
VM="${LINUX_VM:-}"
[ -n "$VM" ] || { prlctl list -a >&2; die "set LINUX_VM to the name of a Linux VM on ARM"; }
VM_HOME="${LINUX_VM_HOME:-/media/psf/Home}"

# The VM sleeps when nobody touches it — in the middle of a step too. Wake it every few
# seconds for as long as this script lives.
keep_awake() {
  ( while kill -0 $$ 2>/dev/null; do prlctl resume "$VM" >/dev/null 2>&1 || true; sleep 3; done ) 2>/dev/null &
  AWAKE=$!; disown "$AWAKE" 2>/dev/null || true
  prlctl start "$VM" >/dev/null 2>&1 || true
}
in_vm() { prlctl exec "$VM" "$@"; }
wait_for() {  # a path inside the VM
  for _ in $(seq 1 60); do in_vm test -e "$1" >/dev/null 2>&1 && return 0; sleep 2; done
  return 1
}

# The hand-over folder: under $HOME, which is what the VM sees of the Mac.
STAGE="${LINUX_STAGE:-}"
if [ -z "$STAGE" ]; then mkdir -p "$HOME/Library/Caches"; STAGE="$(mktemp -d "$HOME/Library/Caches/linux-local.XXXXXX")"; MADE=1
else mkdir -p "$STAGE"; MADE=0; fi
case "$STAGE" in "$HOME"/*) ;; *) die "LINUX_STAGE must be under \$HOME, which is what the VM sees";; esac
IN="$VM_HOME/${STAGE#"$HOME/"}"
keep_awake
trap 'kill $AWAKE 2>/dev/null || true; [ "$MADE" = 1 ] && rm -rf "$STAGE"' EXIT
# prlctl exec joins its arguments into one line for a shell, so quotes do not survive
# it. Anything longer than a plain command goes in as a file.
vm_script() { cat > "$STAGE/cmd.sh"; wait_for "$IN/cmd.sh" && in_vm bash "$IN/cmd.sh"; }

cmd="$1"; shift
case "$cmd" in
check)
  wait_for / || die "the VM \"$VM\" does not answer"
  if ! in_vm test -d "$VM_HOME/Library"; then
    echo "the Mac's home is NOT at $VM_HOME — share it (Parallels: Options → Sharing → Share Mac), or set LINUX_VM_HOME"; exit 1
  fi
  echo "the Mac's home: $VM_HOME"
  vm_script <<'C' || die "the VM does not see $STAGE"
. /etc/os-release; echo "$PRETTY_NAME · $(uname -m)"
if grep -qsi rosetta /proc/sys/fs/binfmt_misc/* 2>/dev/null; then echo "Rosetta: on — amd64 can be built"
else echo "Rosetta: not registered — arm64 only, until: prlctl set \"<vm>\" --rosetta-linux on"; fi
for d in /srv/*-amd64 /srv/*-arm64; do [ -x "$d/usr/bin/apt-get" ] && echo "build root: $d ($(du -sh "$d" 2>/dev/null | cut -f1))"; done
df -h / | awk 'NR==2{print "free on the VM\x27s disk: " $4}'
C
  exit 0;;
build|licenses) ;;
*) die "unknown command: $cmd (see --help)";;
esac

APP="$(cd "${LINUX_APP_DIR:-.}" && pwd)"
TAURI="$APP/src-tauri"
[ -f "$TAURI/tauri.conf.json" ] || die "no src-tauri/tauri.conf.json under $APP — run from the app's directory or set LINUX_APP_DIR"
ROOT="$(git -C "$APP" rev-parse --show-toplevel 2>/dev/null || echo "$APP")"
conf() { python3 -c 'import json,sys; d=json.load(open(sys.argv[1]))
for k in sys.argv[2].split("."): d=d.get(k) if isinstance(d,dict) else None
print(d if d is not None else "")' "$TAURI/tauri.conf.json" "$1"; }
VERSION="$(conf version)"; PRODUCT="$(conf productName)"
[ -n "$VERSION" ] || die "tauri.conf.json has no version"
BASE="${LINUX_BASE:-jammy}"

if [ "$cmd" = licenses ]; then
  ARCH="${1:?licenses <amd64|arm64> <dir|AppImage>}"; TARGET="${2:?licenses <amd64|arm64> <dir|AppImage>}"; shift 2
  cp "$HERE/appimage_licenses.py" "$STAGE/"
  # A path on the Mac is handed over; anything else is taken as a path inside the build root.
  if [ -e "$TARGET" ]; then cp -R "$TARGET" "$STAGE/target"; T="/work/lic/target"; else T="$TARGET"; fi
  wait_for "$IN/appimage_licenses.py" || die "the VM does not see $STAGE — run \`linux_local.sh check\`"
  J="/srv/$BASE-$ARCH"; L="$J/work/lic"
  in_vm test -x "$J/usr/bin/python3" || die "no build root at $J yet — \`build $ARCH\` makes it"
  q1() { printf "'%s' " "$(printf '%s' "$1" | sed "s/'/'\\\\''/g")"; }
  ARGS="$(q1 "$T")"; for x in "$@"; do ARGS="$ARGS$(q1 "$x")"; done
  vm_script <<C && status=0 || status=$?
rm -rf $L; mkdir -p $L; cp -R '$IN'/. $L/
chroot $J python3 /work/lic/appimage_licenses.py $ARGS --out /work/lic; s=\$?
cp $L/*.tsv '$IN'/ 2>/dev/null; exit \$s
C
  OUT="${LINUX_OUT:-$APP/release/linux/$VERSION}"
  for f in licenses.tsv sources.tsv; do [ -f "$STAGE/$f" ] && { mkdir -p "$OUT"; cp "$STAGE/$f" "$OUT/$ARCH.$f"; }; done
  exit "$status"
fi

# ── build ────────────────────────────────────────────────────────────────────────────
case "${1:-all}" in all) ARCHS="amd64 arm64";; amd64|arm64) ARCHS="$1";; *) die "amd64, arm64 or all";; esac
BUNDLES="${LINUX_BUNDLES:-deb}"
OUT="${LINUX_OUT:-$APP/release/linux/$VERSION}"; NAME="${LINUX_NAME:-$PRODUCT}"
CLI="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["version"])' "$APP/node_modules/@tauri-apps/cli/package.json" 2>/dev/null)" \
  || die "no @tauri-apps/cli in $APP/node_modules — install the project's packages first"
NODE="${LINUX_NODE:-$(node -v)}"
REL_APP="${APP#"$ROOT"}"; REL_APP="${REL_APP#/}"

# The web layer is built here, on the Mac: it is the same for every platform, and the
# build root then needs no package manager of the project's.
FRONT="${LINUX_FRONTEND:-$(conf build.beforeBuildCommand)}"
if [ -n "$FRONT" ] && [ "$FRONT" != skip ]; then (cd "$APP" && sh -c "$FRONT"); fi
DIST_REL="$(conf build.frontendDist)"; DIST="$(cd "$TAURI" && cd "${DIST_REL:-../dist}" 2>/dev/null && pwd)" \
  || die "the built web layer ($DIST_REL, from build.frontendDist) is not there"
case "$DIST" in "$ROOT"/*) ;; *) die "build.frontendDist is outside the repo";; esac

export COPYFILE_DISABLE=1   # no ._ files in the archive
# What git knows, tracked or not ignored — never node_modules or target.
# shellcheck disable=SC2086
(cd "$ROOT" && git ls-files -co --exclude-standard -z -- ${LINUX_SRC:-${REL_APP:-.}} ${LINUX_OPEN:-} \
  | tar --no-xattrs --null -czf "$STAGE/src.tgz" -T -)
tar --no-xattrs -czf "$STAGE/dist.tgz" -C "$ROOT" "${DIST#"$ROOT/"}"
cp "$HERE/linux_inside.sh" "$HERE/appimage_licenses.py" "$STAGE/"
PREPARE=""
if [ -n "${LINUX_APPIMAGE_PREPARE:-}" ]; then
  case "$LINUX_APPIMAGE_PREPARE" in /*) P="$LINUX_APPIMAGE_PREPARE";; *) P="$ROOT/$LINUX_APPIMAGE_PREPARE";; esac
  [ -f "$P" ] || die "LINUX_APPIMAGE_PREPARE: $P is not here"
  PREPARE="prepare.${P##*.}"; cp "$P" "$STAGE/$PREPARE"
fi
q() { printf "%s='%s'\n" "$1" "$(printf '%s' "$2" | sed "s/'/'\\\\''/g")"; }
{ q BASE "$BASE"; q NODE "$NODE"; q CLI "$CLI"; q BUNDLES "$BUNDLES"; q REL_APP "$REL_APP"
  q OPEN "${LINUX_OPEN:-}"; q WAIT "${LINUX_WAIT:-25}"; q APT "${LINUX_APT:-}"; q FORBID "${LINUX_FORBID:-}"
  q BARE "${LINUX_BARE:-trixie}"; q PREPARE "$PREPARE"
  q KEY "$(printf '%s' "$PRODUCT" | tr -c 'A-Za-z0-9' '-' | tr 'A-Z' 'a-z')"; } > "$STAGE/env.sh"
wait_for "$IN/linux_inside.sh" || die "the VM does not see $STAGE — run \`linux_local.sh check\`"

mkdir -p "$OUT"
for ARCH in $ARCHS; do
  echo "── $ARCH ──"
  # What was made is copied out before a failure is reported: the lists are how a
  # failed licence check gets fixed.
  status=0; in_vm bash "$IN/linux_inside.sh" "$ARCH" "$IN" || status=$?
  for f in "$STAGE/$ARCH".*; do
    [ -e "$f" ] || continue
    case "$f" in
      *.deb)      cp "$f" "$OUT/$NAME-$VERSION-$ARCH.deb";;
      *.AppImage) cp "$f" "$OUT/$NAME-$VERSION-$ARCH.AppImage";;
      *.AppImage.sig) cp "$f" "$OUT/$NAME-$VERSION-$ARCH.AppImage.sig";;
      *)          cp "$f" "$OUT/$(basename "$f")";;   # the pictures and the reports
    esac
  done
  [ "$status" = 0 ] || { ls -lh "$OUT"; die "$ARCH failed ($status). What it made before failing is in $OUT"; }
done
ls -lh "$OUT"
echo "Not uploaded. Look at the pictures first."
