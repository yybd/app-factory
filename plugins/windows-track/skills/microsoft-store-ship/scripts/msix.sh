#!/usr/bin/env bash
# Build a Tauri app's Microsoft Store package (MSIX) on a Mac, and prove it installs and
# starts in a local Parallels VM. Nothing is uploaded or submitted from here.
#
#   msix.sh init              put the manifest, the identity file and the Store config in src-tauri/
#   msix.sh build [x64|arm64] cross-compile the exe (cargo-xwin), no installer, no updater
#   msix.sh pack  [x64|arm64] the Store package        → release/msstore/<Product>-<v>-<arch>.msix
#   msix.sh pack-test [arch]  the same files under a test identity Windows 11 installs unsigned
#   msix.sh install-test      install that package in the VM (replaces an earlier one)
#   msix.sh check             start it, time it, list its processes, ports and firewall rules
#   msix.sh uninstall-test    remove it from the VM
#
# Run it from the app's directory (the one holding src-tauri/), or copy it into the repo.
#   WIN_VM            the Parallels VM's name             (default: "Windows 11")
#   WIN_STAGE         a Mac folder the VM can see         (default: ~/Downloads/<bin>-msix)
#   WIN_HOME_VM       how the VM sees the Mac's $HOME     (default: \\Mac\Home)
#   MSIX_OUT          where packages land                 (default: release/msstore)
#   MSIX_ICON         a square PNG, 400 px or more        (default: src-tauri/icons/icon.png)
#   MSIX_CARGO_ARGS   what drops the updater from the build (default: --no-default-features when
#                     Cargo.toml has an `updater` feature, else nothing)
#   MSIX_FORBID       extra grep -E pattern that must not be in the exe (the update feed's address)
#
# Needs on the Mac: brew install llvm imagemagick; cargo install --locked cargo-xwin; the
# *-pc-windows-msvc Rust targets; python3. makepri and makeappx run only on Windows: they
# come from Microsoft's BuildTools NuGet package, fetched once, and run in the VM.

case "${1:-}" in -h|--help|"") awk 'NR>1 && !/^#/{exit} NR>1{sub(/^# ?/,""); print}' "$0"; exit 0;; esac
set -euo pipefail
export LC_ALL=en_US.UTF-8 LANG=en_US.UTF-8

HERE="$(cd "$(dirname "$0")" && pwd)"
APP="$PWD"; TAURI="$APP/src-tauri"; STORE="$TAURI/msstore"
[ -f "$TAURI/tauri.conf.json" ] || { echo "no src-tauri/tauri.conf.json here — run from the app's directory" >&2; exit 2; }
VM="${WIN_VM:-Windows 11}"
OUT="${MSIX_OUT:-$APP/release/msstore}"
SDK_VERSION=10.0.26100.9457
TEST_NAME_SUFFIX=MsixTest
# Microsoft's marker in a Publisher for a package that may be installed unsigned.
UNSIGNED_OID="OID.2.25.311729368913984317654407730594956997722=1"

# The exe is named by Tauri's mainBinaryName when a config sets it, else by the crate.
BIN="$(python3 -c 'import json,os,sys
for f in ("tauri.windows.conf.json","tauri.conf.json"):
    p=os.path.join(sys.argv[1],f)
    if os.path.exists(p):
        n=json.load(open(p,encoding="utf-8")).get("mainBinaryName")
        if n: print(n); break' "$TAURI")"
[ -n "$BIN" ] || BIN="$(awk '/^\[package\]/{p=1; next} /^\[/{p=0} p && /^name *=/{gsub(/.*= *"|".*/, ""); print; exit}' "$TAURI/Cargo.toml")"
conf() { python3 -c 'import json,sys; print(json.load(open(sys.argv[1],encoding="utf-8")).get(sys.argv[2],""))' "$TAURI/tauri.conf.json" "$1"; }
PRODUCT="$(conf productName)"; VERSION="$(conf version)"
TEST_NAME="$(echo "$BIN" | tr -cd 'A-Za-z0-9.-').$TEST_NAME_SUFFIX"
STAGE="${WIN_STAGE:-$HOME/Downloads/$BIN-msix}"
case "$STAGE" in "$HOME"/*) ;; *) echo "WIN_STAGE must be under \$HOME, in a folder the VM sees" >&2; exit 2;; esac
rel="${STAGE#"$HOME"/}"; STAGE_VM="${WIN_HOME_VM:-\\\\Mac\\Home}\\${rel//\//\\}"

arch="${2:-x64}"
case "$arch" in x64) TRIPLE=x86_64-pc-windows-msvc;; arm64) TRIPLE=aarch64-pc-windows-msvc;; *) echo "arch is x64 or arm64" >&2; exit 2;; esac
REL="$TAURI/target/$TRIPLE/release"
identity() { python3 -c 'import json,sys; print(json.load(open(sys.argv[1],encoding="utf-8")).get(sys.argv[2],""))' "$STORE/identity.json" "$1"; }

# Run a PowerShell file in the VM as the signed-in user, in their session; with `admin`,
# elevated (a scheduled task made by SYSTEM — no UAC click). Waits for its "@@done" line.
vm_ps() { # <name> [admin]
  local log="$STAGE/$1.log" user task="$BIN-msix" rl=""
  [ "${2:-}" = admin ] && rl="/rl highest"
  rm -f "$log"
  user="$(prlctl exec "$VM" --current-user cmd /c whoami </dev/null | tr -d '\r' | tail -1)"
  prlctl exec "$VM" cmd /c "schtasks /create /f /tn $task /sc once /st 00:00 /ru $user /it $rl /tr \"powershell -NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File $STAGE_VM\\$1.ps1\" & schtasks /run /tn $task" </dev/null >/dev/null 2>&1
  local i; for i in $(seq 1 150); do grep -q '@@done' "$log" 2>/dev/null && break; perl -e 'select undef,undef,undef,2'; done
  prlctl exec "$VM" cmd /c "schtasks /delete /f /tn $task" </dev/null >/dev/null 2>&1 || true
  grep -q '@@done' "$log" 2>/dev/null || { echo "❌ no answer from the VM ($STAGE/$1.ps1) — is someone signed in to it?" >&2; return 1; }
  grep -v '@@done' "$log" | tr -d '\r'
}

pack() { # store|test
  local mode="$1" name publisher pubname display out="$OUT"
  [ -f "$STORE/AppxManifest.xml" ] || { echo "no src-tauri/msstore — msix.sh init" >&2; exit 2; }
  if [ "$mode" = test ]; then
    name="$TEST_NAME"; publisher="CN=$TEST_NAME, $UNSIGNED_OID"; pubname="$PRODUCT test"; display="$PRODUCT Test"; out="$OUT/test"
  else
    name="$(identity name)"; publisher="$(identity publisher)"; pubname="$(identity publisherDisplayName)"; display="$(identity displayName)"; display="${display:-$PRODUCT}"
    [ -n "$name" ] && [ -n "$publisher" ] && [ -n "$pubname" ] || { echo "❌ src-tauri/msstore/identity.json is empty — Partner Center → the app → Product identity" >&2; exit 1; }
  fi
  [ -f "$REL/$BIN.exe" ] || { echo "no $REL/$BIN.exe — msix.sh build $arch" >&2; exit 1; }
  # The exe carries its version: a package labelled otherwise means an old build.
  python3 - "$REL/$BIN.exe" "$VERSION" <<'PY' || exit 1
import sys
data = open(sys.argv[1], "rb").read()
key = "ProductVersion".encode("utf-16le")
at = data.rfind(key)
if at >= 0 and sys.argv[2].encode("utf-16le") not in data[at:at + 120]:
    sys.exit(f"❌ the exe was not built as {sys.argv[2]} — build again")
PY

  rm -rf "$STAGE/layout" "$STAGE/out"; mkdir -p "$STAGE/layout/Assets" "$STAGE/out" "$out"
  local L="$STAGE/layout"
  cp "$REL/$BIN.exe" "$L/"
  # Sidecars and resources sit beside the exe after `tauri build`; which ones is in the
  # merged config (a null in tauri.msstore.conf.json drops one).
  python3 - "$TAURI" <<'PY' | while IFS= read -r item; do
import json, os, sys
root = sys.argv[1]
def merge(a, b):
    if not isinstance(b, dict): return b
    a = dict(a) if isinstance(a, dict) else {}
    for k, v in b.items():
        if v is None: a.pop(k, None)
        else: a[k] = merge(a.get(k), v)
    return a
cfg = {}
for f in ("tauri.conf.json", "tauri.windows.conf.json", "tauri.msstore.conf.json"):
    p = os.path.join(root, f)
    if os.path.exists(p): cfg = merge(cfg, json.load(open(p, encoding="utf-8")))
bundle = cfg.get("bundle", {})
items = [os.path.basename(b) + ".exe" for b in bundle.get("externalBin", [])]
res = bundle.get("resources", {})
dests = res.values() if isinstance(res, dict) else [r.replace("../", "_up_/") for r in res]
for d in dests:
    d = d.strip("./") or sys.exit("a resource goes to the app's root folder by a glob: copy it by hand")
    items.append(d.split("/")[0])
print("\n".join(dict.fromkeys(items)))
PY
    [ -z "$item" ] && continue
    [ -e "$REL/$item" ] || { echo "❌ $item is in the config but not in $REL" >&2; exit 1; }
    cp -R "$REL/$item" "$L/"
  done
  find "$L" -name .DS_Store -delete

  ! find "$L" -iname '*sparkle*' | grep -q . || { echo "❌ an updater file is in the package: the Store updates the app" >&2; exit 1; }
  ! grep -aqiE "winsparkle${MSIX_FORBID:+|$MSIX_FORBID}" "$L/$BIN.exe" || { echo "❌ the updater is compiled into the exe" >&2; exit 1; }

  local icon="${MSIX_ICON:-$TAURI/icons/icon.png}" s
  logo() { magick "$icon" -resize "$1x$1" -strip "$L/Assets/$2"; }
  for s in 100 125 150 200 400; do
    logo $((50 * s / 100)) "StoreLogo.scale-$s.png"
    logo $((44 * s / 100)) "Square44x44Logo.scale-$s.png"
    logo $((150 * s / 100)) "Square150x150Logo.scale-$s.png"
  done
  for s in 16 20 24 30 32 36 40 48 60 64 72 80 96 256; do
    logo $s "Square44x44Logo.targetsize-$s.png"
    logo $s "Square44x44Logo.targetsize-${s}_altform-unplated.png"
    logo $s "Square44x44Logo.targetsize-${s}_altform-lightunplated.png"
  done

  NAME="$name" PUBLISHER="$publisher" PUBLISHER_DISPLAY_NAME="$pubname" DISPLAY_NAME="$display" \
  VERSION="$VERSION.0" ARCH="$arch" EXE="$BIN.exe" python3 - "$STORE" "$L/AppxManifest.xml" <<'PY'
import json, os, re, sys
from xml.sax.saxutils import escape
store, dest = sys.argv[1:]
langs = json.load(open(f"{store}/identity.json", encoding="utf-8")).get("languages") or ["en-US"]
if not re.fullmatch(r"[1-9]\d*\.\d+\.\d+\.0", os.environ["VERSION"]):
    sys.exit(f"❌ the Store wants x.y.z.0 with x of 1 or more, got {os.environ['VERSION']}")
text = open(f"{store}/AppxManifest.xml", encoding="utf-8").read()
text = text.replace("@RESOURCES@", "\n".join(f'    <Resource Language="{l}" />' for l in langs))
for k in ("NAME", "PUBLISHER", "PUBLISHER_DISPLAY_NAME", "DISPLAY_NAME", "VERSION", "ARCH", "EXE"):
    text = text.replace(f"@{k}@", escape(os.environ[k], {'"': "&quot;"}))
left = re.findall(r"@[A-Z_]+@", text)
if left: sys.exit(f"unfilled in the manifest: {left}")
open(dest, "w", encoding="utf-8").write(text)
PY

  local sdk="$HOME/Library/Caches/windows-sdk-buildtools/$SDK_VERSION"
  if [ ! -f "$sdk/makeappx.exe" ]; then
    echo "▶︎ fetching Microsoft's BuildTools $SDK_VERSION…"
    local tmp; tmp="$(mktemp -d)"
    curl -fsSL -o "$tmp/sdk.zip" "https://api.nuget.org/v3-flatcontainer/microsoft.windows.sdk.buildtools/$SDK_VERSION/microsoft.windows.sdk.buildtools.$SDK_VERSION.nupkg"
    unzip -q "$tmp/sdk.zip" 'bin/*/x64/*' -d "$tmp"
    mkdir -p "$sdk"; cp -R "$tmp"/bin/*/x64/ "$sdk/"; rm -rf "$tmp"
  fi
  rm -rf "$STAGE/sdk"; mkdir -p "$STAGE/sdk"; cp -R "$sdk/" "$STAGE/sdk/"

  local msix="${PRODUCT// /-}-$VERSION-$arch.msix"
  # On the VM's own disk: makeappx over a shared folder is slow and locks files.
  cat > "$STAGE/pack.cmd" <<CMD
@echo off
set W=%LOCALAPPDATA%\\$BIN-msix
rmdir /s /q "%W%" 2>nul
robocopy "$STAGE_VM" "%W%" /e /njh /njs /ndl /nfl /np >nul
if errorlevel 8 exit /b 1
cd /d "%W%"
sdk\\makepri.exe createconfig /cf priconfig.xml /dq en-US /o >nul || exit /b 1
rem One resources.pri: the default config splits the scales into files only a bundle reads.
findstr /v /i "autoResourcePackage" priconfig.xml > pri.xml
rem The names in the index start at /pr, and the manifest says Assets\\...: index a folder that
rem holds Assets. From inside Assets the package installs, with a blank grey icon.
robocopy layout\\Assets pri\\Assets /e /njh /njs /ndl /nfl /np >nul
if errorlevel 8 exit /b 1
sdk\\makepri.exe new /pr pri /cf pri.xml /mn layout\\AppxManifest.xml /of layout\\resources.pri /o || exit /b 1
sdk\\makepri.exe dump /if layout\\resources.pri /of pri-dump.xml /o >nul || exit /b 1
findstr /c:"Files/Assets/Square44x44Logo.png" pri-dump.xml >nul || (echo the index does not name the icons as the manifest does & exit /b 1)
sdk\\makeappx.exe pack /d layout /p "out\\$msix" /h SHA256 /o || exit /b 1
copy /y "out\\$msix" "$STAGE_VM\\out\\" >nul || exit /b 1
cd /d "%TEMP%"
rmdir /s /q "%W%"
CMD
  perl -pi -e 's/\n/\r\n/' "$STAGE/pack.cmd"
  echo "▶︎ packing in \"$VM\"…"
  prlctl exec "$VM" --current-user cmd /c "$STAGE_VM\\pack.cmd" </dev/null > "$STAGE/pack.log" 2>&1 \
    || { tail -20 "$STAGE/pack.log"; echo "❌ packing failed ($STAGE/pack.log)" >&2; exit 1; }
  cp "$STAGE/out/$msix" "$out/$msix"
  unzip -p "$out/$msix" AppxManifest.xml | grep -F "<Identity"
  unzip -l "$out/$msix" | grep resources.pri >/dev/null || { echo "❌ resources.pri is missing" >&2; exit 1; }
  echo "✅ $out/$msix ($(du -h "$out/$msix" | cut -f1 | tr -d ' ')) — not signed (the Store signs it), not uploaded"
}

case "$1" in
  init)
    mkdir -p "$STORE"
    for pair in "AppxManifest.xml:$STORE/AppxManifest.xml" "identity.json:$STORE/identity.json" "tauri.msstore.conf.json:$TAURI/tauri.msstore.conf.json"; do
      dest="${pair#*:}"
      [ -e "$dest" ] && { echo "kept  ${dest#"$APP"/}"; continue; }
      cp "$HERE/../assets/${pair%%:*}" "$dest"; echo "wrote ${dest#"$APP"/}"
    done ;;
  build)
    command -v brew >/dev/null && PATH="$(brew --prefix llvm)/bin:$PATH" && export PATH
    # A stripped proc-macro dylib may not load on macOS 27 (E0463) — see windows-local-build.
    export CARGO_PROFILE_RELEASE_BUILD_OVERRIDE_STRIP="${CARGO_PROFILE_RELEASE_BUILD_OVERRIDE_STRIP:-none}"
    args="${MSIX_CARGO_ARGS-auto}"
    [ "$args" = auto ] && { grep -qE '^updater *=' "$TAURI/Cargo.toml" && args=--no-default-features || args=""; }
    # shellcheck disable=SC2086
    npx tauri build --runner cargo-xwin --target "$TRIPLE" --no-bundle --config src-tauri/tauri.msstore.conf.json ${args:+-- $args} ;;
  pack) pack store ;;
  pack-test) pack test ;;
  install-test)
    pkg="$(ls -t "$OUT"/test/*.msix 2>/dev/null | head -1)"; [ -n "$pkg" ] || { echo "no test package — msix.sh pack-test" >&2; exit 1; }
    mkdir -p "$STAGE"; cp "$pkg" "$STAGE/test.msix"
    cat > "$STAGE/install.ps1" <<PS
\$log='$STAGE_VM\\install.log'
\$out = & {
  Get-AppxPackage $TEST_NAME | Remove-AppxPackage
  # Rules Windows wrote when an earlier copy was blocked outlive the package.
  \$k = 'HKLM:\SYSTEM\CurrentControlSet\Services\SharedAccess\Parameters\FirewallPolicy\FirewallRules'
  foreach (\$r in (Get-Item \$k).Property) { if ((Get-ItemProperty \$k).\$r -like '*\\WindowsApps\\${TEST_NAME}_*') { Remove-NetFirewallRule -Name \$r; "removed an old firewall rule" } }
  Copy-Item '$STAGE_VM\\test.msix' "\$env:TEMP\\$BIN-test.msix" -Force
  try { Add-AppxPackage -Path "\$env:TEMP\\$BIN-test.msix" -AllowUnsigned -ErrorAction Stop } catch { "FAILED: \$_" }
  Remove-Item "\$env:TEMP\\$BIN-test.msix"
  Get-AppxPackage $TEST_NAME | Format-List PackageFullName,Status,InstallLocation
} 2>&1 | Out-String -Width 200
\$out + "@@done" | Out-File \$log -Encoding utf8
PS
    res="$(vm_ps install admin)"; echo "$res"; echo "$res" | grep -q "Status *: Ok" || exit 1 ;;
  check)
    cat > "$STAGE/check.ps1" <<PS
\$log='$STAGE_VM\\check.log'
\$out = & {
  \$pkg = Get-AppxPackage $TEST_NAME
  if (-not \$pkg) { "FAILED: not installed - msix.sh install-test"; return }
  \$mine = { Get-Process | Where-Object { \$_.Path -like "\$(\$pkg.InstallLocation)\\*" } }
  & \$mine | Stop-Process -Force; Start-Sleep 2
  \$t = Get-Date
  \$id = @((Get-AppxPackageManifest \$pkg).Package.Applications.Application)[0].Id
  Start-Process "shell:AppsFolder\\\$(\$pkg.PackageFamilyName)!\$id"
  do { Start-Sleep -Milliseconds 300; \$w = & \$mine | Where-Object MainWindowTitle; \$s = ((Get-Date)-\$t).TotalSeconds } until (\$w -or \$s -gt 150)
  "window: '\$(\$w.MainWindowTitle)' after \$([int]\$s) s"
  Start-Sleep 10
  "-- processes"; & \$mine | Format-Table Id,Name,MainWindowTitle -AutoSize
  "-- network profile"; Get-NetConnectionProfile | Format-Table Name,NetworkCategory -AutoSize
  "-- ports"; foreach (\$p in & \$mine) { netstat -ano | Select-String "\\s\$(\$p.Id)\\s*\$" | ForEach-Object { "\$(\$p.Name) \$_" } }
  "-- firewall rules for its files (a Block line = Windows prompted: the manifest does not cover this profile)"
  netsh advfirewall firewall show rule name=all verbose | Out-String | ForEach-Object { \$_ -split "(?m)^\\s*\$" } |
    Where-Object { \$_ -like "*\$(\$pkg.InstallLocation)*" } | ForEach-Object { ((\$_ -split "\`n") | Select-String '^(Rule Name|Profiles|Protocol|Program|Action|Direction)') -join ' | ' -replace '\\s+',' ' }
  "-- data in the package's own folder"; Get-ChildItem -Recurse -File "\$env:LOCALAPPDATA\\Packages\\\$(\$pkg.PackageFamilyName)\\LocalCache" -EA 0 | Select-Object -First 15 -Expand FullName
} 2>&1 | Out-String -Width 220
\$out + "@@done" | Out-File \$log -Encoding utf8
PS
    vm_ps check; prlctl capture "$VM" --file "$STAGE/check.png" >/dev/null && echo "screen: $STAGE/check.png" ;;
  uninstall-test)
    printf '$o = Get-AppxPackage %s | Remove-AppxPackage 2>&1 | Out-String\n"$o" + "removed`n@@done" | Out-File "%s" -Encoding utf8\n' "$TEST_NAME" "$STAGE_VM\\uninstall.log" > "$STAGE/uninstall.ps1"
    vm_ps uninstall admin ;;
  *) echo "unknown command: $1 — msix.sh --help" >&2; exit 2 ;;
esac
