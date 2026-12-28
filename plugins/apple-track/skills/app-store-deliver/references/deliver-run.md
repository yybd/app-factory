# Running `deliver` — the three ways a run lies

Read with step 2 of the skill. A `deliver` run can fail and exit 0, hide its failure
under its own banner, and crash on a check that does not apply.

## A UTF-8 locale, always

**Run it under a UTF-8 locale — the same prefix as the guard above, and for the
same reason.** With `LANG`/`LC_ALL` unset, which is the normal state of a
non-interactive shell, Ruby opens the metadata files as US-ASCII and `deliver`
dies on the first byte that is not ASCII: `invalid byte sequence in US-ASCII`,
raised from `updating_localized_app_info?`. A single `⌘` in the release notes was
enough on one release; Hebrew or an em dash in any field is a certainty. Two
things make this worse than an ordinary failure:

- it happens **before** the upload, so nothing is half-delivered and the listing
  looks untouched — and
- **fastlane exits 0 anyway.** A caller that checks the exit code concludes the
  listing was delivered. Only reading the output shows the stack trace.

```bash
LANG=en_US.UTF-8 LC_ALL=en_US.UTF-8 RUBYOPT=-EUTF-8 fastlane deliver …
```

**Never pipe that output through `tail`.** `deliver` ends with fastlane's own
"a new version is available" banner, so the last lines of a *failed* run look
exactly like the last lines of a clean one — the crash, and the per-field
`Loading …` trace that proves the upload happened, are both above the cut.
Redirect to a log and grep it, then confirm against ASC.

## No `verify_only` on a metadata-only push

> **No `verify_only` for a metadata-only push** — it crashes when there's no binary
> (`Digest::MD5.hexdigest(nil)`). Instead validate field lengths yourself (name ≤30,
> subtitle ≤30, keywords ≤100, promo ≤170, description/notes ≤4000) and run the real
> upload (it correctly skips the binary).

## Gotchas (hard-won, verified against fastlane 2.234)

- **A universal app must deliver its screenshots per platform.** One bundle id on
  macOS + iOS means one media folder holding `mac_*`, `iphone_*` and `ipad_*` side by
  side, while `deliver` uploads one platform per run from one flat folder — so the
  unfiltered set offers Mac stills to the iOS listing, where they are not a valid
  size. `sync_from_hub.sh --platform ios|osx` now keeps only that platform's stills,
  discriminating by **pixel size** (the Mac App Store accepts exactly 1280×800,
  1440×900, 2560×1600 and 2880×1800; everything else is iOS) rather than by filename,
  which no skill guarantees. It reports what it held back. Run the sync + deliver once
  per platform.
- **The asset-delivery poll returns transient `500`s.** After a reserve→upload→commit
  the commit lands and the *poll* blows up, which reads as a failed upload and is not
  one — seen on an IAP screenshot that was in fact `COMPLETE`. The upload scripts now
  retry the poll instead of aborting; check the resource's `assetDeliveryState` before
  believing any upload error raised after the bytes went up.
- **Screenshot upload is flaky** — the ASC API can return `500` on deliver's
  post-upload verification, which triggers retries that leave **duplicate
  screenshots** in a set. Always verify the set after a media push and run
  `${CLAUDE_PLUGIN_ROOT}/skills/app-store-deliver/scripts/dedup_screenshots.rb`
  (keeps one of each fileName, reorders).
- **The Asset Library names stores, not platforms.** Its placement groups say
  `IPHONE_APP_STORE` / `IPAD_APP_STORE` / `ANY`, never `IOS`; and a range spec (search
  results) has to be matched on aspect ratio as well as size, or a 21:9 header is
  planned onto search results. Both handled in the script, both found on its first
  run against a live library.
- **deliver never removes locales** — a locale present in ASC but absent from the hub
  (e.g. a stale one from a rename) **persists** and would ship its old copy. To drop
  it, delete the `appStoreVersionLocalization` (and the `appInfoLocalization` for the
  name/subtitle) via the API. Mirroring the hub does not clean it up.
- **The app NAME/subtitle live on the editable `appInfo`** (not the version). A live
  version keeps showing its approved name; check the `PREPARE_FOR_SUBMISSION` appInfo,
  not `appInfos.first`.
- **IAP single resource is `v2/inAppPurchases/{id}`**; sub-resources only resolve via
  the resource's `relationships.*.links.related` URLs. See the IAP reference.
- **An approved IAP's localizations are read-only** — edit the `PREPARE_FOR_SUBMISSION`
  draft of the same locale (a separate record id), never the `APPROVED` one. A list of
  localizations keyed by locale silently keeps one of the two. See the IAP reference.
