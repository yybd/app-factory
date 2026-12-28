#!/usr/bin/env bash
# Put Linux packages on your own download server, in the order that keeps every
# installed copy safe: nothing that is up is written over, every file is read back and
# compared, and the file that announces the version goes last. The upload itself is the
# project's own command — this script decides nothing about hosting.
#
#   linux_publish.sh check   <file>...   each file is here, and none is up yet
#   linux_publish.sh upload  <file>...   check, upload each, read each back
#   linux_publish.sh verify  <file>...   each file at its URL is byte for byte the local one
#   linux_publish.sh replace <file>...   upload a file that is MEANT to change — the update
#                                        feed, the version file — and read it back
#
# A <file> is a path under LINUX_REL_ROOT, and the same path under LINUX_URL_BASE:
#   linux/1.4.0/App-1.4.0-amd64.deb  →  <LINUX_URL_BASE>/linux/1.4.0/App-1.4.0-amd64.deb
#
#   LINUX_URL_BASE    the public URL of the releases folder                  (required)
#   LINUX_REL_ROOT    the local folder the paths are under                   (default: release)
#   LINUX_UPLOAD_CMD  the project's upload command, run once per file with
#                     FILE (local path), REL (the path as given) and CONTENT_TYPE set
#                     (required for upload and replace), for example:
#                       'aws s3 cp "$FILE" "s3://<bucket>/<app>/releases/$REL" --content-type "$CONTENT_TYPE"'
#
# It signs in to nothing and holds no credential: the upload command uses whatever the
# project's tool is already signed in with.

case "${1:-}" in -h|--help|"") awk 'NR>1 && !/^#/{exit} NR>1{sub(/^# ?/,""); print}' "$0"; exit 0;; esac
set -euo pipefail
die() { echo "linux_publish: $*" >&2; exit 1; }
cmd="$1"; shift
[ $# -gt 0 ] || die "name at least one file"
BASE="${LINUX_URL_BASE:-}"; [ -n "$BASE" ] || die "set LINUX_URL_BASE"
BASE="${BASE%/}"; ROOT="${LINUX_REL_ROOT:-release}"
case "$BASE" in https://*) ;; *) die "LINUX_URL_BASE must be https";; esac

ctype() {
  case "$1" in
    *.deb)      echo application/vnd.debian.binary-package;;
    *.AppImage) echo application/vnd.appimage;;
    *.json)     echo application/json;;
    *.tar)      echo application/x-tar;;
    *.sig|*.txt|*.tsv) echo "text/plain; charset=utf-8";;
    *)          echo application/octet-stream;;
  esac
}
# A cache in front of the server answers for a file that is gone, or misses one that
# is there. Ask past it.
status() { curl -s -o /dev/null -w '%{http_code}' -H 'Cache-Control: no-cache' "$BASE/$1?t=$(date +%s)"; }

here()   { for f in "$@"; do [ -s "$ROOT/$f" ] || die "$ROOT/$f is not here"; done; }
not_up() {
  for f in "$@"; do
    s="$(status "$f")"
    case "$s" in
      404|403) ;;
      200) die "$f is up already. A published version is never written over: release a new version";;
      *)   die "$BASE/$f answered $s — cannot tell whether it is up";;
    esac
  done
}
send() {
  [ -n "${LINUX_UPLOAD_CMD:-}" ] || die "set LINUX_UPLOAD_CMD to the project's upload command"
  for f in "$@"; do
    FILE="$ROOT/$f" REL="$f" CONTENT_TYPE="$(ctype "$f")" sh -c "$LINUX_UPLOAD_CMD" \
      || die "the upload command failed on $f — files before it are up, this one and those after are not"
  done
}
verify() {
  W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
  for f in "$@"; do
    curl -fsS -H 'Cache-Control: no-cache' "$BASE/$f?t=$(date +%s)" -o "$W/back" || die "$BASE/$f does not open"
    cmp -s "$W/back" "$ROOT/$f" || die "$BASE/$f is not the local file"
    echo "up, and the same: $BASE/$f"
  done
}

case "$cmd" in
  check)   here "$@"; not_up "$@"; echo "ready: $# files here, none up yet";;
  upload)  here "$@"; not_up "$@"; send "$@"; verify "$@";;
  verify)  here "$@"; verify "$@";;
  replace) here "$@"; send "$@"; verify "$@";;
  *) die "unknown command: $cmd (see --help)";;
esac
