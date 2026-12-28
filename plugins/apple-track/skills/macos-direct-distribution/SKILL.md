---
name: macos-direct-distribution
description: >-
  Set up direct (outside the Mac App Store) distribution for a macOS Xcode app: a
  dedicated "Direct" target — sandbox off, hardened runtime on, a DIRECT flag,
  direct-only frameworks linked to it alone — wired to Sparkle auto-updates with EdDSA
  signing keys, a SUFeedURL, a "Check for Updates" menu item and an appcast signing
  script. Use whenever the user wants automatic updates for a Mac app distributed
  outside the App Store ("הפצה ישירה", "עדכונים אוטומטיים"), add Sparkle, create a
  second non-MAS target alongside an App Store build, set up an appcast, or ask how to
  keep Sparkle out of the App Store build. Pairs with `notarize-and-distribute`, which
  builds the signed DMG this skill's appcast points at. It does NOT set up payment or
  licence keys for a paid direct build: `direct-licensing` owns that, and this skill
  keeps only a generic reference for an app with no licence server of its own.
---

# Direct distribution + auto-updates for a macOS app

> **Conversational language:** talk to the user — questions, summaries, reports — in **the language the user writes in** — unless a `conversational language` is set in the hub `DATA.md` (`$APP_HUB/DATA.md`), which overrides it. This sets the *conversation* language only — content/deliverables follow the app's target locales.

Give a macOS app a second distribution channel — a notarized DMG downloaded from
your own site — that lives **alongside** the App Store build from one codebase,
and updates itself via Sparkle. This skill creates the build target and the
update mechanism; the **notarize-and-distribute** skill builds the signed DMG.

The hard part is keeping the two channels cleanly separated. The key constraint:
**a linked framework is embedded per-target, not per-configuration**, so keeping
Sparkle out of the App Store build (required by Guideline 2.4.5) means the direct
build needs its own *target*, not just a build config. See
[references/xcode-target.md](references/xcode-target.md) for the full rationale.

## Prerequisites

- **Tools:** Xcode 16, and the `xcodeproj` Ruby gem (`gem install xcodeproj`, or via
  the project's `bundle`) — the scripts use it to edit the project safely. Sparkle
  itself is added as a package dependency, not installed.
- **Credentials:** a Developer ID Application certificate, plus the Sparkle EdDSA key
  pair this skill generates and stores in the keychain. Notarization credentials belong
  to `notarize-and-distribute`.
- **Which key or certificate:** if `$KEYS_ROOT/APPLE.md` exists, look there first —
  the owner's map of the team, each certificate and its expiry, and which App Store
  Connect key under `$KEYS_ROOT/store-api/appstoreconnect/<name>/` serves what (no secrets).
  `apple-credentials` reads it, reconciles it with the keychain, and keeps it current.
- **Hub (`$APP_HUB`):** optional — only the conversational-language default in `DATA.md`;
  everything else is in the app's own repo.
- **Other tracks:** none; `notarize-and-distribute` and `apple-credentials` ship in this
  same plugin.

And before starting:

- A macOS Xcode project that builds for the App Store, using an Xcode 16 **synced
  source folder** (`PBXFileSystemSynchronizedRootGroup`). Projects with explicit
  per-file membership need a different path — see
  [references/xcode-target.md](references/xcode-target.md).
- Decide the **hosting URL** up front (where the DMG + appcast will live), and
  talk to the user about the **sandbox**: the Direct target ships non-sandboxed
  (simplest for Sparkle, and direct distribution doesn't require it).

## Workflow

Work in order. Steps 2–4 have a deliberate ordering wrinkle around the Sparkle key
(you need the package resolved before you can generate the key, then you re-run the
target script to embed the key) — follow it and it's smooth.

### 1. Find the app target and confirm the plan

Identify the App Store application target and confirm with the user: the new target
name (default `<App> Direct`), the **appcast URL** (`SUFeedURL`), and that the
direct build will be **non-sandboxed**. Inspect:

```bash
xcodebuild -list                      # targets + schemes
ruby -e 'require "xcodeproj"; p=Xcodeproj::Project.open(Dir.glob("*.xcodeproj").first); \
  p.targets.each{|t| puts "#{t.name}  #{t.respond_to?(:product_type) ? t.product_type : ""}"}'
```

### 2. Create the Direct target (placeholder key)

Run [scripts/add_direct_target.rb](scripts/add_direct_target.rb) from the project
directory. On this first pass the Sparkle public key is a placeholder — you'll
patch it in step 3. It also adds the Sparkle SPM dependency.

```bash
SUFEED_URL='https://downloads.example.com/myapp/releases/appcast.xml' \
  ruby ${CLAUDE_PLUGIN_ROOT}/skills/macos-direct-distribution/scripts/add_direct_target.rb
```

Config is via environment variables (all optional except where noted) — see the
header of the script: `PROJECT`, `APP_TARGET`, `DIRECT_TARGET`, `SCHEME`,
`SUFEED_URL`, `SPARKLE_PUBKEY`, `SPARKLE_MIN`, `LINK_SPARKLE`. The script is
idempotent. It clones the App Store target's settings, then sets sandbox off,
hardened runtime on, the `DIRECT` flag, the Sparkle Info.plist keys, links Sparkle
to the new target only, and creates a `<App> (Direct)` scheme.

### 3. Generate the Sparkle signing key, then embed it

Resolve the package so Sparkle's tools exist, generate (or read) the EdDSA key,
then **re-run the target script** with the real public key to patch the Info.plist:

```bash
xcodebuild -scheme '<App> (Direct)' -resolvePackageDependencies
GK=$(find ~/Library/Developer/Xcode/DerivedData -path "*artifacts/sparkle/Sparkle/bin/generate_keys" | head -1)
"$GK" --account '<App>'              # prints SUPublicEDKey; private key → login Keychain

SUFEED_URL='…/appcast.xml' SPARKLE_PUBKEY='<the base64 key>' \
  ruby ${CLAUDE_PLUGIN_ROOT}/skills/macos-direct-distribution/scripts/add_direct_target.rb
```

**Tell the user to back up the private key** (`generate_keys -x backup --account
'<App>'`) — losing it strands every direct user on their current version. Key
details: [references/sparkle.md](references/sparkle.md).

### 4. Add the Sparkle Swift code

Copy [assets/SparkleUpdater.swift](assets/SparkleUpdater.swift) into the app's
source folder (it's fully `#if DIRECT`-guarded, so the App Store target ignores
it). Then wire the updater + "Check for Updates…" menu into the app's `@main App`
struct following [assets/AppEntry-snippet.swift](assets/AppEntry-snippet.swift) —
add the `#if DIRECT` property and `.commands { … }` to the *existing* App struct;
don't replace it.

### 5. Build & verify BOTH targets

This is the proof the split is correct. Build the App Store target to an isolated
DerivedData in the session's scratch folder and confirm it embeds **no** Sparkle;
build the Direct target and confirm it **does**.

```bash
# App Store target — must stay Sparkle-free + sandboxed
xcodebuild -scheme '<AppStoreScheme>' -configuration Release \
  -derivedDataPath "<scratch>/mas_check" CODE_SIGNING_ALLOWED=NO build
find "<scratch>/mas_check"/Build/Products/Release/*.app -iname '*sparkle*'   # expect: nothing

# Direct target — must build with Sparkle embedded
xcodebuild -scheme '<App> (Direct)' -configuration Release \
  CODE_SIGNING_ALLOWED=NO build
```

Both must succeed. If the App Store build references Sparkle, the target split is
wrong — re-check that Sparkle is linked only to the Direct target.

### 6. Ship a release (DMG + appcast)

1. **Bump `CFBundleVersion`** (Sparkle compares it to decide "newer") + the
   marketing version. Archive the `<App> (Direct)` scheme, export **Developer ID**,
   then build + **notarize + staple** the DMG — this is the
   **notarize-and-distribute** skill. Leave the notarized DMG in `dist/`.
2. Stage + sign + upload with [scripts/stage_release.sh](scripts/stage_release.sh).
   It reads the app name + version from the DMG, builds the stable-latest +
   versioned-archive layout (see [references/sparkle.md](references/sparkle.md)),
   signs the appcast, and prints/runs an S3-compatible upload:
   ```bash
   DOWNLOAD_URL_PREFIX='https://downloads.example.com/myapp/releases/' \
   PREFIX='myapp/releases' BUCKET='<bucket>' ENDPOINT='https://<id>.r2.cloudflarestorage.com' \
   SPARKLE_KEYCHAIN_ACCOUNT='<App>' DO_UPLOAD=1 \
     bash ${CLAUDE_PLUGIN_ROOT}/skills/macos-direct-distribution/scripts/stage_release.sh
   ```
   The website download link (`…/<App>.dmg`) never changes; existing users get the
   update prompt automatically.

   **What the update window says.** With a hub, `store-metadata-writer` (shared-track)
   leaves this version's notes for the direct channel in
   `<slug>/store/direct/release-notes/<version>/<locale>.txt`. Pass that folder as
   `RELEASE_NOTES_DIR` (or one file as `RELEASE_NOTES_FILE`) and the appcast carries
   them, a `<description>` per language. Without it the window shows the version
   number alone. This skill does not write the notes. The embedding has not yet been
   through a real release: look at the update window once before relying on it.

   **If the app has ever been renamed, publish the old name too.** The staged
   layout is built from the DMG, so the stable-latest object is named after the
   app's CURRENT `productName` — and the object under the previous name is not
   part of the layout, which means nothing here refreshes it. It does not 404 and
   it does not error: it keeps serving, frozen at whatever release was current
   when the rename happened. One app was found a full version behind that way,
   under a caller's own line claiming both names carried the same bits. Sparkle
   pulls such a copy forward on its next check, so it self-heals for anyone who
   opens the app — but a fresh download has no reason to be a version old, and a
   page or a bookmark that predates the rename still points there. Copy the same
   staged DMG to `<PREFIX>/<old-name>.dmg` in the same run, from the caller, and
   keep doing it for as long as the old URL is reachable. Note that the PATH
   prefix must not be renamed at all — Sparkle reads the feed URL out of the
   Info.plist shipped with each install, so changing it orphans every existing
   copy.

#### The version on the website, when there is one

Run this once the appcast is up; `stage_release.sh` also prints it after an upload. It compares the version each download link
of the site shows with the one that is live, and changes nothing:

```bash
if [ -n "${SITE:-}" ] && grep -q '"versions"' "$SITE/package.json" 2>/dev/null
then npm --prefix "$SITE" run --silent versions -- --check
else echo "no site to update"; fi
```

- **no site to update**, or **up to date**: say so; nothing more to do. An app that is
  not on the site is not in the check at all.
- **the site is behind**: show the lines, and ask whether to update the site. On a yes
  the site's own publish command does it, run in a session that stands in `$SITE`; from
  the app's repo, hand the owner the line to run. Publishing sends whatever else waits
  there, so it is never run on this skill's own decision.

### 7. Selling it: a licence key (if the direct build is paid)

The App Store build is paid through StoreKit; the direct build cannot be. If it is
sold, it is unlocked with a licence key, and all of it compiles into the Direct target
only: Guideline 3.1.1 names licence keys explicitly. **Which skill does it depends on
who issues the keys:**

- **The owner runs a licence server of their own** (a License Worker installation:
  `$LICENSE_SERVER` is set, or the hub has a `licensing.json`) and sells through
  Paddle: stop here and use **`direct-licensing`**. It is the whole flow, from the
  Paddle product to the generated configuration and LicenseWorkerKit in the app. Where
  it and anything below disagree, it wins; do not write a provider client by hand
  beside it.
- **No licence server, no hub:** the generic path, in
  [references/licensing.md](references/licensing.md): a hosted provider's own public
  licence API called from the app, the five things a provider must offer (with a
  comparison of providers), the two re-validation policies, Swift for the app's side,
  and the test checklist. Read its opening note on choosing a provider first.

### 8. Document it

Add a "Distribution builds" section to the project's README (or hub docs) covering
both channels and the release flow. Use the template in
[references/readme-template.md](references/readme-template.md) — fill in the app's
names, URLs, and target names. Keeping this current is what lets the next release
(or the next person) run step 6 without rediscovering everything.

## Report

Given in the conversation when the run ends, in the user's language. A setup run and a
release run (step 6) change different things, so say which one it was.

- **Read** — the project's targets and schemes, the App Store target the Direct one was
  cloned from, and for a release the DMG in `dist/` with the name and version read from it.
- **Changed** — in the app's repo: the `<App> Direct` target and `<App> (Direct)` scheme,
  the Sparkle package, `SUFeedURL` and `SUPublicEDKey`, `SparkleUpdater.swift`, the edit
  to the `@main App`, the README section. On the machine: the EdDSA private key in the
  login Keychain, and under which account name. Off the machine: only what
  `stage_release.sh` uploaded with `DO_UPLOAD=1` (bucket, prefix, the DMG objects and
  `appcast.xml`); without it the upload command was printed and nothing left.
- **Verified** — step 5: the `find … -iname '*sparkle*'` on the App Store Release build
  printed nothing, and the Direct scheme built in Release.
- **Open** — the private key not yet backed up; a placeholder public key still in the
  Info.plist; an old-name DMG to republish after a rename; the notarized DMG
  (`notarize-and-distribute`) and the licence key (step 7) where they are still ahead.

## Scripts & assets

- [scripts/add_direct_target.rb](scripts/add_direct_target.rb) — creates the Direct
  target + scheme, links Sparkle, sets sandbox/flags/Info.plist. Idempotent.
- [scripts/stage_release.sh](scripts/stage_release.sh) — stages the stable-latest +
  versioned-archive layout, signs the appcast, prints/runs the S3-compatible upload.
- [scripts/make_appcast.sh](scripts/make_appcast.sh) — signs the release DMG(s) and
  writes `appcast.xml` (called by `stage_release.sh`).
- [assets/SparkleUpdater.swift](assets/SparkleUpdater.swift) — the updater + menu
  command (`#if DIRECT`).
- [assets/AppEntry-snippet.swift](assets/AppEntry-snippet.swift) — how to wire it
  into the `@main App`.

## References

- [references/xcode-target.md](references/xcode-target.md) — why a target (not a
  config), what the script sets, verifying the App Store build stays clean, and
  the non-synced-folder fallback.
- [references/sparkle.md](references/sparkle.md) — EdDSA keys, Info.plist, the
  appcast, `sign_update` vs `generate_appcast`, hosting, sandbox & signing notes.
- [references/licensing.md](references/licensing.md) — the generic path for an app with
  no licence server of its own (otherwise `direct-licensing`): checkout, activation, the
  provider contract and a comparison of providers, the two re-validation policies, the
  strict product check, keeping it out of the App Store build, Swift for three hosted
  providers behind one protocol, tests.

## Boundaries
This skill creates the **target** and the **update mechanism** and documents them.
It does **not** build/sign/notarize the DMG (that's **notarize-and-distribute**) and
does not choose or set a price — the price lives on the merchant's checkout page, and
where else it is written is **price-sync**'s job. Payment and the licence-key unlock of
a paid direct build are **direct-licensing**'s whenever the owner has a licence server
of their own; this skill keeps only the generic reference
([references/licensing.md](references/licensing.md)) for an app that has none, because
it rides the same `DIRECT` flag and target split. StoreKit IAP for the App Store build
is **app-store-deliver**'s.
