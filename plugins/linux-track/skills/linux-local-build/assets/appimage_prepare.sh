#!/usr/bin/env bash
# An example of a LINUX_APPIMAGE_PREPARE script: <this> <AppDir>
# Takes out of the folder Tauri gathered what is under the GPL — JBIG, and with it TIFF
# and the image loaders that need it (the ICNS loader's own file says GPL). Copy it into
# the project and change the list: what an app can do without is the app's decision.
# Run on one app, 2026-12-28: the AppImage opened and showed a document; TIFF pictures
# are what it gave up.
case "${1:-}" in -h|--help|"") awk 'NR>1 && !/^#/{exit} NR>1{sub(/^# ?/,""); print}' "$0"; exit 0;; esac
set -euo pipefail; D=$1
find "$D" -type f \( -name 'libjbig*' -o -name 'libtiff*' -o -name 'libpixbufloader-tiff*' -o -name 'libpixbufloader-icns*' \) -delete
find "$D" -xtype l -delete          # the links that pointed at them
rm -rf "$D/usr/share/doc/libjbig0" "$D/usr/share/doc/libtiff5"
# A loader that is gone must not stay in the list GTK reads.
C="$(find "$D" -name loaders.cache | sort | sed -n 1p)"
[ -z "$C" ] || python3 - "$C" <<'P'
import re, sys
p = sys.argv[1]; s = open(p).read()
open(p, "w").write("\n\n".join(x for x in s.split("\n\n") if not re.search(r"pixbufloader-(tiff|icns)", x)))
P
# Nothing that is left may still need what was taken out.
if find "$D" -name '*.so*' -type f -exec objdump -p {} + 2>/dev/null | grep -E 'NEEDED +lib(jbig|tiff)'; then
  echo "a library that is left needs one that was taken out" >&2; exit 1
fi
