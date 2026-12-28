---
name: app-store-deliver
description: >-
  Send an App Store listing to App Store Connect: sync the text and media into the app
  repo, verify against what is already live, then upload metadata, screenshots, App
  Preview videos, review information and in-app purchase content over the ASC API — and,
  through the App Asset Library, the product page header, the search results asset and
  iPhone Duo screenshots, which fastlane cannot send. Use
  when the user wants the listing pushed, says "upload the metadata", "send the
  listing", "deliver to App Store Connect" ("תעלה את הליסטינג"), or after listing text
  or media changed. It pulls the live listing and refuses to overwrite work it cannot
  reproduce. It does NOT author the copy (store-metadata-writer / app-store-metadata),
  does NOT capture media (appstore-media), and does NOT build or upload the binary
  (ship-apple-app).
---

# App Store Deliver — the single send-surface (ASC API)

> **Conversational language:** talk to the user — questions, summaries, reports — in **the language the user writes in** — unless a `conversational language` is set in the hub `DATA.md` (`$APP_HUB/DATA.md`), which overrides it. This sets the *conversation* language only — content/deliverables follow the app's target locales.

This skill is the **one place** that uploads to App Store Connect. Everything it
sends is **already authored** — in the hub source of truth (`<slug>/store/apple/…`
+ `media/apple/`) by `store-metadata-writer` and its workers, or, for an app with no
hub, in the repo's own `fastlane/` (see *Two modes* below). This skill does not
write copy, it **syncs it down, verifies it, and delivers it** via the official
App Store Connect API. Listing fields, screenshots, release notes, and **in-app
purchases** all go up from here, together and consistently.

This is the **SEND phase**, cleanly separated from authoring:

```
authoring (→ hub):  appstore-media · aso-keywords → store-metadata-writer → app-store-metadata
                    write <slug>/store/apple/ + media/apple/   [no upload]
                              │
SEND (this skill):  app-store-deliver
                    sync_from_hub → verify (blocks if incomplete) → ASC API upload:
                    metadata + screenshots + IAP (localizations + price + review screenshot)
```

## Prerequisites

- **Tools:** `fastlane` (`gem install fastlane`) for `deliver`; `ruby` with the
  `spaceship` gem (ships with fastlane) for the helper scripts; `rsync` (system).
- **Credentials:** an App Store Connect API key, from the track's resolver
  (`shared/credentials.rb` — see *Auth* below). Never Apple-ID/session auth.
- **Which key or certificate:** if `$KEYS_ROOT/APPLE.md` exists, look there first —
  the owner's map of the team, each certificate and its expiry, and which App Store
  Connect key under `$KEYS_ROOT/store-api/appstoreconnect/<name>/` serves what (no secrets).
  `apple-credentials` reads it, reconciles it with the keychain, and keeps it current.
- **Hub (`$APP_HUB`):** optional — every script here works with one and without one
  (see *Two modes* below).
- **Other tracks:** `writing-style` (writing-track) runs as the parity gate inside the sync;
  `store-metadata-writer` (shared-track) is where a missing field gets fixed.

## Two ways it runs
- **On its own** — a **metadata-only / IAP-only push**: fix a description, swap a
  screenshot, update keywords, or update a Pro product — no new binary. This is the
  common case.
- **From `ship-apple-app`** — during a full release, ship triggers this skill for
  the metadata/screenshots/IAP upload portion, then handles binary + submit itself.
  This skill is **not** merged into ship — ship orchestrates, this transports.

## Two modes: with a hub, and without one

**With a hub** (a studio with more than one app): the listing text and media are authored
once in `$APP_HUB/<slug>/`, and the sync mirrors them into this repo's `fastlane/` before
the upload. The hub is the source of truth and the repo's copy is disposable.

**Without one** (standalone): `fastlane/` IS the source of truth, you author there, and the
sync copies nothing. Pass `--standalone`, or simply have no `$APP_HUB` — an unreachable hub
selects this mode on its own and says so. The Ruby helpers read the same two modes through
`ASC.tree` and take `--repo DIR`; their standalone paths are `fastlane/metadata/<locale>/`,
`fastlane/metadata/review_information/`, `fastlane/review/*.{mp4,mov,pdf}`,
`fastlane/iap/<product-id>/<locale>/` and `fastlane/screenshots/<locale>/`.

**The checks run either way**, and that is the half that matters: the sync stops on a
missing locale or an empty required field, and the live diff (step 1a) runs before every
upload. Only the copying is conditional.

## Auth — the track's resolver
Use the **App Store Connect API key** (token-based, official). `shared/credentials.rb`
finds the `.p8` path + Issuer ID + Key ID, asking in one order: the environment
(`$ASC_KEY_ID` / `$ASC_ISSUER_ID` / `$ASC_KEY_PATH`), then
`$KEYS_ROOT/credentials.json`, then a studio hub's `DATA.md` for an installation that
predates the JSON. Don't ask the user for them; don't use Apple-ID/session auth.

## Workflow

### 1. Sync from the hub, and verify
Pull the authored content down and confirm it's complete before any upload:
```bash
${CLAUDE_PLUGIN_ROOT}/skills/app-store-deliver/scripts/sync_from_hub.sh <slug> <version> <app-repo> \
    [--locales en-US,he,…] [--screenshot-fallback en-US] [--platform ios|osx]
```
It mirrors `<slug>/store/apple/metadata/` → `fastlane/metadata/`, drops the
version's release notes into each locale's `release_notes.txt`, flattens the
canonical media tree (`media/apple/<App>/<locale>/{screenshots,app-preview}/`,
owned by `appstore-media`) into `fastlane/screenshots/<locale>/` — the flat layout
`deliver` requires, stills and the App Preview video together — and **verifies
every required field is present per locale**. If
anything is missing it **reports the exact locale + field, points to
`store-metadata-writer` to fill the hub, and exits non-zero — do NOT upload.**
Re-run after the hub is filled. Without a hub it copies nothing and runs the same
verification on the repo's own `fastlane/`.

**A universal app** (one record, an iOS and a macOS version) syncs and delivers **once
per platform**: `--platform ios|osx` overlays that platform's `<field>.<platform>.txt`
and keeps only its stills, by pixel size. **A locale with text and no media** is warned
about; `--screenshot-fallback <loc>` reuses another locale's set. Both are in
[references/staging.md](references/staging.md).

**It also runs the copy gate.** Completeness is not correctness: a locale can have
every required field and still ship a translation that lost a claim, gained one, or
was never translated — and in a language nobody here reads, that comparison is the
only thing that would notice. After the field check the sync runs
`writing-style`'s `measure_copy.py --parity-only --fail-on-parity` over the synced
metadata and **exits non-zero** on a mismatch, naming the locale and the field.
Fix it in the hub and re-sync, or — when the difference is deliberate — re-run with
`--skip-copy-check`. Do not pass that flag to get past a finding you haven't read.

### With a hub, `fastlane/` is a build directory

**The repo's `fastlane/` is not the source of truth and must never be treated as one.**
It is the staged, flattened, platform-filtered view `deliver` requires, rebuilt from the
hub with `rsync -a --delete` on every run — so do not edit it, author into it or commit
it.

- **Content in the repo that the hub does not have is un-back-ported work, not
  garbage.** The sync stops and names a file the hub cannot reproduce; it goes back
  through `store-metadata-writer` (or `appstore-media`) first. `--discard-repo-extras`
  deletes it anyway — use it when you have read what it names, not to get past the stop.
- **`fastlane/metadata/android/` belongs to `play-store-deliver`** and is left alone.
- **After a clean run the sync reports whether git still tracks `fastlane/`** and prints
  the fix. Offer it; never apply it silently, and never in standalone mode, where
  `fastlane/` is the source and stays in git.

The reasons, the diagram and the three failures behind the untracking rule:
[references/staging.md](references/staging.md).

### 1a. MANDATORY — pull the live listing and diff it before uploading
**Never deliver without running this, in either mode.** What you hold locally is the
source of truth only if nobody edited the listing on the App Store Connect website
since the last deliver — and they do. A blind deliver silently reverts those edits.
```bash
LANG=en_US.UTF-8 LC_ALL=en_US.UTF-8 RUBYOPT=-EUTF-8 \
  ${CLAUDE_PLUGIN_ROOT}/skills/app-store-deliver/scripts/pull_and_diff.rb <slug> <bundle-id> <version> \
      [--platform IOS|MAC_OS] [--hub DIR | --repo DIR]
```
It compares the store against the hub when there is one, and against the app repo's
own `fastlane/` when there is not — it says which, in its first line. The hub is found
by `$APP_HUB`; the repo by `--repo`, `$APP_REPO`, or a `fastlane/` in the working
directory.

**Pass the version that is LIVE, not the one being prepared.** The guard reads a
version record off ASC, and a new release has none until the `deliver` below
creates it — asking for it fails outright with `version <x> not found`, which
reads like the guard is inapplicable and invites skipping it. It is not
inapplicable: the question this step asks is whether anyone edited the listing on
the website since the last deliver, and the record those edits landed on is the
live one. Diff that, then deliver the new version.
Exit 0 = the hub matches the store, proceed. Exit 2 = fields differ; it prints
store-vs-hub for each. Exit 3 = the version is in review and its metadata is frozen
(below) — whatever the diff says, do not deliver. Classification:
- `hub adds` — the store field is empty. Safe: delivering only adds content.
- `CONFLICT` — both sides have content and they disagree. **Stop**: the store is often
  ahead. Back-port what the owner wants to keep into the hub before delivering.
- `ORPHAN` — an asset on the store that the hub does not have. **A deliver deletes it
  from the live listing.** Back-port it, or accept the deletion deliberately.
- `STALE` — same asset, different byte size. Apple re-encodes every PNG, so this is
  usually false: decide by `sourceFileChecksum` or by pixels, never by size.
- `URL BAD` — a support, marketing or privacy URL failed the live check. Fix the hub or
  the page, then run again.

What each class means in full, and how to rule out a false `STALE`:
[references/live-diff.md](references/live-diff.md).

It also prints the version's `appStoreState`. If it is `WAITING_FOR_REVIEW`,
`IN_REVIEW` or `PENDING_APPLE_RELEASE`, **metadata is frozen** — uploading means
pulling the submission out of review and losing its queue position. Never do that
without explicit confirmation; say so plainly and let the user decide.

### 2. Deliver the listing metadata + screenshots (official ASC API)
Upload with `deliver` authenticated by the **API key** (official ASC API under the
hood). For a **Mac app, `platform: "osx"` is required** (default is ios):
```ruby
deliver(
  api_key: app_store_connect_api_key(key_id: "…", issuer_id: "…", key_filepath: "…"),  # AppleCredentials.asc_key
  platform: "osx",                       # REQUIRED for Mac apps
  app_identifier: "<bundle id>",
  force: true,                           # skip the HTML preview
  skip_binary_upload: true,              # metadata-only push
  overwrite_screenshots: true,
  overwrite_preview_videos: true,
  run_precheck_before_submit: false,     # not submitting here
  submit_for_review: false,
  precheck_include_in_app_purchases: false
)
```
**Run it under a UTF-8 locale, send the output to a log, and confirm against ASC.**
Without `LANG`/`LC_ALL`, `deliver` dies on the first non-ASCII byte **before** the upload
**and exits 0**; and its last lines are a version banner that looks the same after a
crash, so never pipe it through `tail`.

```bash
LANG=en_US.UTF-8 LC_ALL=en_US.UTF-8 RUBYOPT=-EUTF-8 fastlane deliver … > deliver.log 2>&1
```

**Push text and media in two passes** — more robust against the screenshot upload
flakiness (see [references/deliver-run.md](references/deliver-run.md)): first `skip_screenshots: true` (text lands cleanly), then
`skip_metadata: true` (media). After the media pass, verify on ASC and **dedup**
with `${CLAUDE_PLUGIN_ROOT}/skills/app-store-deliver/scripts/dedup_screenshots.rb`.

**No `verify_only` on a metadata-only push** — it crashes with no binary. Validate the
field lengths yourself and run the real upload. The reasons for all three, and the
gotchas behind them: [references/deliver-run.md](references/deliver-run.md).

**App Preview video:** `deliver` does **not** upload it (it processes only stills).
Upload it separately with `${CLAUDE_PLUGIN_ROOT}/skills/app-store-deliver/scripts/upload_app_preview.rb`
(`DESKTOP` preview type
for Mac) — the sync already places the video in `fastlane/screenshots/<locale>/`.

### 2b. Creative assets and iPhone Duo — the App Asset Library
Three things `deliver` cannot send: the **product page header**, the **search results**
asset, and **iPhone Duo** screenshots (fastlane has no Asset Library support and no Duo
display type; the sync holds Duo stills back by pixel size — one staged for `deliver`
fails the run — and never stages `creative/`). They go up through the App Asset Library —
upload once, then *place* the asset on a localization:
```bash
LANG=en_US.UTF-8 LC_ALL=en_US.UTF-8 RUBYOPT=-EUTF-8 \
  ruby ${CLAUDE_PLUGIN_ROOT}/skills/app-store-deliver/scripts/upload_library_assets.rb \
      <bundle-id> <locale> <App>/<locale>/creative/* <App>/<locale>/screenshots-duo-*/* --dry-run
```
Run it **once per locale** — placements are per localization — and **dry-run first**:
it reads the library, Apple's reference data and the localization's current
placements, and prints, per file, which placement type × group it would land in and
that group's limit. Read the plan before dropping `--dry-run`.

- **The kind is read from the folder** (`creative/` → creative asset, anything else →
  screenshot) and cannot be changed after upload.
- **Each slot holds one asset per localization.** `--replace` deletes what is there:
  look first — it may be a website edit, the same rule as step 1a.
- **On a version that is already live**, a placement needs an approved asset: `--submit`
  first, then the same command again after approval.

`--submit` sends work to App Review: confirm it with the user like any submit. The
model, the endpoints, every flag and the two-step flow are in
[references/asset-library-api.md](references/asset-library-api.md).

### 3. Deliver the App Review content (contact, notes, and the ATTACHMENT)
What App Review reads before it opens the app. `deliver` pushes the contact and
notes fields, but it **cannot upload the attachment** — there is no Spaceship model
for it — so a demo video recorded for a reviewer has no route to ASC without:
```bash
ruby ${CLAUDE_PLUGIN_ROOT}/skills/app-store-deliver/scripts/upload_review_content.rb \
    <bundle-id> <version> --slug <slug> --platform MAC_OS   # --dry-run first
```
It reads the contact/demo/notes fields from
`<slug>/store/apple/metadata/review_information/` and attaches the first
`<slug>/media/apple/review/*.{mp4,mov,pdf}` (or `--attachment PATH`), then polls
delivery to `COMPLETE`. `--force` replaces an attachment already there;
`--no-attachment` pushes text only. It refuses to write while the version is
`WAITING_FOR_REVIEW` / `IN_REVIEW` / `PENDING_APPLE_RELEASE`.

An attachment earns its place when the reviewer cannot reach a feature, or when a setup
flow is unusual enough to invite a rejection:
[references/review-attachment.md](references/review-attachment.md).

### 4. Deliver the in-app purchases (Pro / IAP)
`deliver` does **not** manage IAPs, and there is **no ConnectAPI IAP model** —
`provision_iap.rb` (below) drives the raw ASC endpoints with the token client.
The IAP content is **authored by `app-store-metadata`** into the hub (this skill
only reads + uploads it). For each product under `<slug>/store/apple/iap/<product-id>/`:
create-or-find the product, set the per-locale **display name + description**, the
**review note**, the **price** / cleared-for-sale, and the **required reviewer
screenshot** — but **read the IAP's relationships first**: price and screenshot are
often already set in ASC, so skip what's done. Setting localization + review note +
price + screenshot flips state to `READY_TO_SUBMIT`; it ships **attached to the next
app-version submission** (don't submit it standalone). The full endpoint map, the
working recipe, and the hub layout are in
[references/iap-and-asc-api.md](references/iap-and-asc-api.md). Skip this step if the
app has no IAP (the README/profile `Pro:` line tells you).

**One script does the whole product:**
```bash
ruby ${CLAUDE_PLUGIN_ROOT}/skills/app-store-deliver/scripts/provision_iap.rb \
    <slug> <product-id> <bundle-id>            # --dry-run first
```
It runs the whole lifecycle in one idempotent pass and reports "already set" per step,
so it is safe to re-run after a partial failure. **An approved product's text changes
through a draft**: with no draft version open the script stops, and `--open-version`
opens one — outward-facing, so confirm it with the owner first. Flags, where the price
and the reference name come from, and the draft model:
[references/iap-and-asc-api.md](references/iap-and-asc-api.md).

### 5. Hand off the website-only leftovers
Tell the user what the API can't set: age-rating questionnaire, pricing &
availability display, the App Privacy nutrition label, export compliance, and
creating the app record if missing — then submit is `ship-apple-app`'s job.

## Gotchas

Eight of them, each found on a real release — duplicate screenshots after a flaky media
pass, a locale `deliver` never removes, where the app's name lives, an approved IAP's
read-only text — are in [references/deliver-run.md](references/deliver-run.md). The two
that change what you do on every run: **after a media pass, verify the set on ASC and
run `dedup_screenshots.rb`**; and **an error raised after the bytes went up is checked
against the resource's `assetDeliveryState` before it is believed.**

## Report

Said in the conversation, in the user's language, when the run ends — after the last upload,
or where the sync or the live diff stopped it.

- **Read** — the mode (hub, or the repo's own `fastlane/`: the first line `pull_and_diff.rb`
  prints), the hub commit that was staged, the version, platform and locales, and the live
  version's `appStoreState`.
- **Changed** — what reached App Store Connect, per pass: text fields and stills per locale,
  App Preview videos, Asset Library placements, App Review notes and attachment, and each
  `provision_iap.rb` step as written or "already set". Each is confirmed by reading it back
  from ASC, not by fastlane's exit code. `fastlane/` was restaged; the hub is unchanged.
- **Open** — every `CONFLICT`, `ORPHAN`, `STALE` or `URL BAD` left standing; a locale sent
  with fallback screenshots or none; each flag used to pass a stop (`--skip-copy-check`,
  `--discard-repo-extras`, `--replace`); a locale on ASC the hub lacks; assets awaiting
  approval after `--submit`; `fastlane/` still tracked in git. The website-only steps are
  the owner's; the submit is `ship-apple-app`'s.

## Boundaries
- **Outward-facing — confirm before every upload/submit.** Uploading is the user's
  call; show what will change and ask first.
- **Never author content here.** If a field is wrong or missing, fix it in the hub
  (`store-metadata-writer`) and re-sync — don't hand-edit a staged `fastlane/` or
  invent copy. In standalone mode the fix is `app-store-metadata`'s, in `fastlane/`.
- **Never skip 1a.** The live diff runs in both modes, because the website can be
  edited whichever way the text is authored.

## Reference files
- [scripts/pull_and_diff.rb](scripts/pull_and_diff.rb) — **mandatory pre-upload guard**:
  pulls the live ASC listing, reports `appStoreState`, and diffs every field against
  the local listing — the hub, or the repo's `fastlane/` (`hub adds` = safe, `CONFLICT`
  = stop and back-port). It also diffs the **media**, by file name and byte size:
  `STALE` = same name, different size — which Apple's re-encoding also produces, so
  confirm it by checksum or pixels as step 1a says; `ORPHAN` = an asset on the store
  the hub cannot reproduce (a renamed scene leaves its predecessor behind); `NOT SENT`
  = a still the hub holds that never reached this locale. It cannot see an asset that
  is stale in the hub *and* the store — that needs a look at the asset itself.
- [references/staging.md](references/staging.md) — per-platform overrides, the
  screenshot fallback, why a hub's `fastlane/` is a build directory, and untracking it.
- [references/live-diff.md](references/live-diff.md) — every class the live diff
  prints, and how to rule out a false `STALE`.
- [references/deliver-run.md](references/deliver-run.md) — the UTF-8 locale, the
  banner that hides a crash, `verify_only`, and the gotchas.
- [references/review-attachment.md](references/review-attachment.md) — when a demo
  video for the reviewer is worth recording.
- [references/iap-and-asc-api.md](references/iap-and-asc-api.md) — IAP upload via the
  raw ASC API (token client): the endpoint map, the per-locale localizations, review
  note, pricing + screenshot, the hub layout, a working recipe, and `provision_iap.rb`'s
  flags and draft model.
- [scripts/sync_from_hub.sh](scripts/sync_from_hub.sh) — mirror the hub store tree +
  version release notes, flatten the canonical media tree (stills + App Preview video)
  into `fastlane/screenshots/<locale>/`, and verify completeness.
- [scripts/asc_common.rb](scripts/asc_common.rb) — shared token auth (key from the
  track's resolver) + raw `get/post/patch/delete` client, and `ASC.tree`, which decides
  whether the listing comes from a hub or from the repo's own `fastlane/`.
- [scripts/upload_app_preview.rb](scripts/upload_app_preview.rb) — upload an App
  Preview video (deliver can't); `DESKTOP` for Mac, polls processing, sets poster frame.
- [scripts/upload_library_assets.rb](scripts/upload_library_assets.rb) — the App Asset
  Library: product page header, search results asset, iPhone Duo screenshots. Reads
  Apple's reference data at run time, reuses an asset already uploaded, places it per
  locale, and `--submit` sends assets to review without a version. `--dry-run` first.
- [references/asset-library-api.md](references/asset-library-api.md) — the Asset
  Library model, endpoints, the live-version two-step, and the gotchas.
- [scripts/dedup_screenshots.rb](scripts/dedup_screenshots.rb) — remove duplicate
  screenshots and fix ordering after a flaky deliver run (`--dry-run` to inspect).
- [scripts/upload_review_content.rb](scripts/upload_review_content.rb) — App Review
  Information: contact, demo account, notes, and the **attachment** (demo video/PDF)
  that `deliver` cannot upload.
- [scripts/provision_iap.rb](scripts/provision_iap.rb) — create-or-update an IAP end
  to end in every locale: create, localizations, review note, price, availability,
  reviewer screenshot. Idempotent — safe to re-run after a partial failure.
- [scripts/upload_iap_screenshot.rb](scripts/upload_iap_screenshot.rb) — the IAP's
  App Review screenshot on its own; `provision_iap.rb` calls it.

## Related skills
- `app-store-metadata` — **authors** the listing files into the hub (+ validates
  limits); this skill delivers them.
- `store-metadata-writer` — orchestrates the authoring (incl. IAP) into the hub.
- `aso-keywords` — the keyword field content (authored upstream).
- `ship-apple-app` — triggers this skill for the metadata/IAP upload during a full
  release; owns the binary + submit.
- `play-store-deliver` — the Google Play counterpart (`supply`).
