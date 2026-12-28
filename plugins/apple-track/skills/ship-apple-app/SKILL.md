---
name: ship-apple-app
description: >-
  Verify an Apple app is submission-ready and ship it — the FINAL App Store / Mac App
  Store step: confirm the content is already in place (signing, compliance, metadata,
  screenshots, app record), then archive, upload, complete the App Store Connect website
  steps, and submit. Use this when the user wants to release, publish, submit or upload
  an iOS or Mac build ("תעלה לאפסטור", "תשלח לבדיקה"), asks "how do I upload or submit to the App
  Store", or is at the end of the process and wants the verify → upload → submit
  checklist. This skill does NOT produce the listing copy, screenshots, compliance
  fixes, or signing — those are owned by their focused skills (store-metadata-writer, app-store-metadata,
  appstore-media, app-store-review-compliance, apple-credentials,
  code-signing-provisioning). It VERIFIES their output is present and valid, then
  builds, uploads, and submits (including the website-only steps fastlane can't do).
---

# Ship an Apple App — verify & submit

> **Conversational language:** talk to the user — questions, summaries, reports — in **the language the user writes in** — unless a `conversational language` is set in the hub `DATA.md` (`$APP_HUB/DATA.md`), which overrides it. This sets the *conversation* language only — content/deliverables follow the app's target locales.

This is the **final** step of the App Store / Mac App Store path. By the time you run
it, the content should already exist: signing set up, compliance passed, listing
metadata + screenshots produced, the app record created. **This skill does not
re-produce any of that** — it **verifies** each piece is ready, then **archives →
uploads → finishes on the App Store Connect website → submits**.

If a verification check fails, **hand off to the skill that owns that piece** to
produce it, then come back and re-verify. This skill owns only the ship itself
(build, upload, the website-only steps, submit).

## Prerequisites

- **Tools:** Xcode (`xcodebuild` archive/export, `xcrun altool`); `fastlane`
  (`gem install fastlane`) only if you archive with `gym` / `build_app`.
- **Credentials:** an App Store Connect API key, from the track's resolver
  (`shared/credentials.py`). It takes the first of: `ASC_KEY_ID` / `ASC_ISSUER_ID` /
  `ASC_KEY_PATH` in the environment; `appstoreconnect` in `$KEYS_ROOT/credentials.json`,
  which names the `.p8` by path (the key files sit under
  `$KEYS_ROOT/store-api/appstoreconnect/<name>/`); the hub's `DATA.md`, reported as
  legacy. It returns the Key ID, the Issuer ID and the path, never the key. `altool`
  reads the key from a fixed folder instead (see Upload). Certificates and profiles via
  `apple-credentials` / `code-signing-provisioning`.
- **Which key or certificate:** if `$KEYS_ROOT/APPLE.md` exists, look there first —
  the owner's map of the team, each certificate and its expiry, and which App Store
  Connect key under `$KEYS_ROOT/store-api/appstoreconnect/<name>/` serves what (no secrets).
  `apple-credentials` reads it, reconciles it with the keychain, and keeps it current.
- **Profile policy and key backup:** which builds get a manual profile (only a Tauri
  Mac App Store build), the automatic App Store export on iOS and macOS, where capabilities are
  declared (Capacitor in Xcode, Tauri in `project.yml`) and how to verify them —
  `apple-credentials`' [`profiles-and-backup.md`](../apple-credentials/references/profiles-and-backup.md); this installation's
  specifics in `$KEYS_ROOT/APPLE.md`.
- **Hub (`$APP_HUB`):** optional — hub flow verifies the listing in
  `$APP_HUB/<slug>/store/apple/` and media in `$APP_HUB/<slug>/media/apple/`;
  standalone verifies the repo's own `fastlane/`.
- **Other tracks:** `store-metadata-writer` and `app-identity` (shared-track) — the
  hand-off targets when the listing or identity check fails.

## How to use
1. Detect where the user is: brand-new app or an update? App record already in App
   Store Connect? An update skips the one-time setup checks.
2. Run the **pre-flight verification** below. For anything missing or invalid, hand
   off to the owning skill, then re-verify — don't produce it here.
3. **Build → upload → finish-on-website → submit**, confirming before every
   outward-facing step.

## Pre-flight verification — confirm each is READY (don't produce here)

| Area | Verify it's ready | Owned/produced by |
|------|-------------------|-------------------|
| **App record + bundle ID** | the bundle ID is registered (portal) and the app record exists in App Store Connect | one-time portal/ASC setup |
| **App name & identity** | the on-device display name is set, and the listing **name**/**subtitle** are decided and consistent with it (the README identity block matches the build settings) | `app-identity` (decides the names early + owns the README source of truth) |
| **Signing** | Apple Distribution cert present, and for a Mac App Store build the installer certificate (a Tauri build also needs its manual profile); MAS build is sandboxed + Hardened Runtime | `apple-credentials` (certs/credentials) · `code-signing-provisioning` (config/errors) |
| **Compliance** | no blockers — run the build-time checklist | `app-store-review-compliance` |
| **Listing metadata + IAP** | every locale present and within Apple's limits (run the validator); IAP localizations + reviewer screenshot present | `store-metadata-writer` writes it and `app-store-metadata` stores and validates it (SoT in the hub `$APP_HUB/<slug>/store/apple/`); **`app-store-deliver`** syncs it into `fastlane/` and uploads it (listing + screenshots + IAP) at send. Verify in the hub |
| **Screenshots** | exact sizes for every required device class, all locales — for the studio apps the source media lives in the hub at `$APP_HUB/<slug>/media/apple/`. **iPhone Duo is a required class from April 2027** for a build on the iOS 27.1 SDK or later — check the SDK the archive uses | `appstore-media` (capture) · `apple-app-store-screenshots` (conform) |
| **Creative assets** (optional) | header / search results in `<App>/<locale>/creative/`, `verify_assets.py` passes; on a live version they need their own approval first | `appstore-media` (produce) · `app-store-deliver` step 2b (send) |
| **In-app localization** | UI fully localized if shipping multi-locale | `apple-localization` |
| **Design** (optional) | no high-impact accessibility/HIG issues | `apple-hig-design-review` |

**Verify, don't re-produce.** If an item is missing or invalid, hand off to the
owning skill above, then return here.

## Build & archive  [local]
- Bump version/build number (build must be higher than any previously uploaded).
- Archive the App Store target (Xcode: Product → Archive, or `fastlane gym`/`build_app`).
- **Keep the marketing version and the ASC version record's `versionString` in
  step.** They are set in two different places and drift silently, and ASC gives no
  useful error when they disagree — the build simply never appears as selectable.
  Read the record before archiving and match it, or update the record
  (`versionString`) to the build. Seen on a real 1.0.0 submission.

  **A trailing `.0` is the exception, and it is worth knowing which.** A record
  reading `2.0` took a `2.0.0` build and reached `READY_FOR_SALE`; the next release
  did the same, `2.1` against `2.1.0`, on both platforms of the record. So a
  two-part store version over a three-part build is a normal, working combination
  and not a drift to go fixing. The evidence is bounded, though: those builds were
  attached over the API (`relationships/build`), which is what this skill does
  headless anyway — it does not prove the ASC website's build picker lists them.
  If you are guiding someone through the picker and the build is absent, an
  unmatched `.0` is the first thing to test.

### Headless archive → export → upload (no Xcode UI)
Product → Archive and the Organizer are unavailable in an agent session; this is the
whole path. Both steps below are per-platform — a universal app runs each twice.

```bash
xcodebuild -project App.xcodeproj -scheme <Scheme> -configuration Release \
  -destination 'generic/platform=macOS'   \  # or 'generic/platform=iOS'
  -archivePath build/App-mac.xcarchive archive
xcodebuild -exportArchive -archivePath build/App-mac.xcarchive \
  -exportPath build/export-mac -exportOptionsPlist build/ExportOptions-mac.plist
```

The export options that actually matter:
- `method` = `app-store-connect`, and `teamID`.
- **`signingStyle: automatic`, on iOS and on macOS,** and add `-allowProvisioningUpdates`
  with the App Store Connect key
  (`-authenticationKeyPath/-authenticationKeyID/-authenticationKeyIssuerID`) to the
  `-exportArchive` command. Headless `xcodebuild` sees no Xcode account, so without the
  key the export fails with *No Accounts*. No store profile is made by hand. The plist
  and the command are in `apple-credentials`'
  [`profiles-and-backup.md`](../apple-credentials/references/profiles-and-backup.md).
- **macOS wraps the app in a `.pkg`,** signed by a different certificate than the app
  inside it: the installer certificate (`3rd Party Mac Developer Installer`) has to be
  in the keychain beside Apple Distribution.
- **A Tauri Mac App Store build is the one manual case** — its profile is embedded in
  the bundle before signing, so it does not go through this export. The policy is in
  the same `profiles-and-backup.md`; `code-signing-provisioning` creates the profile.
- *Decided 2026-12-27, not yet confirmed by a real Mac App Store export; if the export
  fails, record what the error was.*

Export produces `App.ipa` (iOS) or `App.pkg` (macOS).

## Upload  [local]
- **Validate before uploading** — it catches what would otherwise come back as a
  rejection email minutes later, and costs one command:
  ```bash
  xcrun altool --validate-app -f build/export-ios/App.ipa -t ios \
    --apiKey <KEY_ID> --apiIssuer <ISSUER_ID>          # -t macos for the .pkg
  ```
  altool reads the key only from `~/.appstoreconnect/private_keys/AuthKey_<KEY_ID>.p8`
  and will not take a `--file` path — copy it there from wherever the resolver reports
  it (`python3 ${CLAUDE_PLUGIN_ROOT}/shared/credentials.py`).
- Upload with the same command shape, `--upload-app`. Processing takes minutes — wait
  for the build to reach `VALID` before selecting it.
- **Attach the build to the version record.** Uploading does not select it, and a
  version left with no build cannot be submitted. In an agent session attach it over
  the API: `select_build(build_id:)` on the edit version (Spaceship), which sets the
  version's `relationships/build`. Only when the user is doing the website steps by
  hand anyway do they pick it in the version page's Build section instead.
- **A new version record starts with an EMPTY promotional text.** Creating it
  (`POST appStoreVersions`) copies the previous version's description, keywords and
  URLs into each localization, but not `promotionalText` — so the listing looks
  complete everywhere except the one field at the top of the product page. Seen on
  a real update (2026-11-08): a version made by a script that set only
  `whatsNew` went into review with no promotional text in all five locales. So after
  creating a version, never fill single fields by hand: deliver the whole listing
  through `app-store-deliver`, whose `pull_and_diff.rb` reports the gap as a diff.
- Upload the verified metadata/screenshots/**IAP** — and the header, search results
  and Duo assets, which go through the Asset Library rather than `deliver` — by **triggering the
  `app-store-deliver` skill** (the single send-surface) — don't deliver from here
  yourself. In the **hub flow** it syncs the hub tree → `fastlane/` at send time
  (not during authoring), uploads listing + screenshots + IAP via the official ASC
  API, and authenticates with the `.p8` the track's resolver finds. Authoring the metadata
  into the hub is a separate, earlier task (`store-metadata-writer` → the metadata
  workers) — it doesn't sync or upload.
- **`app-store-deliver` verifies completeness and gates the upload.** If its
  `sync_from_hub.sh` reports missing data and exits non-zero, **stop — nothing is
  delivered.** It names the missing locale + field; hand off to `store-metadata-writer`
  to fill the hub, then re-trigger `app-store-deliver`.

## Finish on the App Store Connect website  [website — fastlane can't]
Guide the user through each, with exact navigation:
- The **build**, only if it was not attached over the API in Upload.
- **Age rating** questionnaire · **Pricing & availability** · **App Privacy** nutrition
  label (must match the privacy manifest / real behavior) · **Export compliance** ·
  content rights; any IAPs created & submitted with the version.
- Walkthrough: [references/appstoreconnect-walkthrough.md](references/appstoreconnect-walkthrough.md#3-finish-and-submit).

## Submit
- **Gate: `pull_and_diff.rb` must exit 0 on the version being submitted**, run right
  before submitting — not at some earlier step. Once the version is
  `WAITING_FOR_REVIEW` its metadata is frozen (promotional text excepted), so a field
  found empty afterwards ships empty or costs a pull from the queue.
  On an UPDATE as much as a first release, this gate is also where the **Support URL,
  Marketing URL and Privacy URL** are proven current: it compares them store-vs-hub
  (a new version copies the old ones) and fetches each — 200, no off-host redirect,
  the `#contact` section present, the app's current name on the page. After a rename
  this is what catches a listing still pointing at the old product's page. A
  `URL BAD` line blocks the submission until the hub or the page is fixed.
- **Submit for Review** (never auto-submit without the user's explicit go-ahead).
- Choose manual vs automatic release.
- If rejected: read the resolution-center message, map it to a guideline (the
  `app-store-review-compliance` skill helps), fix, and reply/resubmit.

### The version on the website, when there is one

Review decides when a version is live, so this runs **after the store shows it**, not
after the submission. Until then, write in the state file that the site waits for it. It compares the version each download link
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

## Report

Given in the conversation when the run stops, in the user's language: after Submit, or
at the gate that stopped it.

- **Read** — the pre-flight table row by row (ready, or handed to which skill); the ASC
  record's `versionString` against the build's version; the API key used, by Key ID.
- **Changed** — on the machine: the version and build number, the archive and the
  exported `.ipa` or `.pkg` per platform, the `.p8` copied to
  `~/.appstoreconnect/private_keys/`. What left it: each build uploaded with `altool`
  and its processing state; the build attached to the version; the listing sent by
  `app-store-deliver`, or stopped at its gate; whether the version was submitted, on
  whose go-ahead, with manual or automatic release. An archive not uploaded is said so.
- **Verified** — `altool --validate-app` per platform, and `pull_and_diff.rb` exiting 0
  right before submitting, the three URLs included.
- **Open** — website steps the user has not confirmed (age rating, pricing, App
  Privacy, export compliance); a build still processing; a `URL BAD` line or an empty
  field; a rejection, and the guideline it maps to.

## Boundaries
- You cannot operate the App Store Connect website or the developer portal for the
  user — for every website step, give the exact menu path and what to enter, then wait
  for them to confirm.
- Uploading and submitting are outward-facing and often irreversible — always confirm
  before an upload/submit command or before telling the user to press Submit.

## Reference files
- [references/appstoreconnect-walkthrough.md](references/appstoreconnect-walkthrough.md)
  — navigation-level steps for the portal + App Store Connect website parts.

## Related skills
The pre-flight table names the skill that owns each piece. Two more:
- `aso-keywords` — keyword optimization, applied upstream, into the metadata.
- `notarize-and-distribute` — the parallel path for direct (non-App-Store) Mac
  distribution (Developer ID DMG), instead of upload/submit here.
