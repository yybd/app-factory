---
name: play-store-metadata
description: >-
  Author and validate a Google Play listing's text: title, short and full description,
  release notes per versionCode, and check that the graphics the listing requires are
  there. Use when the user wants the Play listing written, refreshed or checked, says
  "write the Play listing", "update the Play description", "check the listing limits"
  ("תכתוב את הליסטינג לפליי"), or when a submission was blocked for a missing feature
  graphic or an over-limit field. It knows both layouts — a repo's fastlane tree and a studio hub —
  and validates against Google's limits before anything is sent — so it is the direct
  route for a single app with no hub, while store-metadata-writer is the one to prefer
  when a hub holds the profile and both stores have to stay consistent. It does NOT
  upload (play-store-deliver does), and does NOT build or ship the AAB (play-store-ship).
---

# Google Play Store Metadata (fastlane supply)

> **Conversational language:** talk to the user — questions, summaries, reports — in **the language the user writes in** — unless a `conversational language` is set in the hub `DATA.md` (`$APP_HUB/DATA.md`), which overrides it. This sets the *conversation* language only — content/deliverables follow the app's target locales.

Getting a Play listing published means every localized field is present, within
Google's character limits, and consistent across languages — and that the things
that can't be set programmatically (the Data safety form, the content-rating
questionnaire, pricing) get done on the Play Console website. This skill **authors
and validates** that metadata; the actual `supply` upload is the
**`play-store-deliver`** skill.

Guide the user — don't just generate files. Listing copy is a product/marketing
decision; ask for the positioning and translate intent faithfully rather than
inventing claims. Confirm before installing tools.

> This is the Android counterpart of the **`app-store-metadata`** skill (Apple).
> In the **studio flow**, cross-store coordination belongs to
> `store-metadata-writer` (Hub): it lifts one copy block from the app's profile
> (`$APP_HUB/<slug>/profile.md`), keeps Apple and Play consistent, and
> drives this skill for the Play file mechanics — so when a profile exists, take
> the copy from there, don't independently re-author or translate it here.
> Standalone (no profile): if the app **also ships on Apple**, lift the shared copy
> (Play title ≈ App name, full description from the feature list) from the repo's
> `README.md` — the `app-identity` skill's source of truth — to keep Play consistent
> with the App Store. **The short description is not derived from the subtitle: it is
> the `Play short description` line of the README's identity block**, decided by
> `app-identity` and kept only there — in the studio flow too, where
> `store-metadata-writer` reads it from the same line. A README without it goes back
> to `app-identity`. For an Android-only project (no
> README), write the copy with the user. Either way, adapt per store (Play has no
> keywords field — see step 7).

## Prerequisites

- **Tools:** `python3` (stdlib only) for the scaffold/validate scripts. `fastlane` is
  detected, not required here; installing it (`bundle install` / `brew`) needs an ask.
- **Credentials:** none — authoring and validating are local; the service account is
  `play-store-deliver`'s concern.
- **Hub (`$APP_HUB`):** optional — studio flow authors at `$APP_HUB/<slug>/store/play`;
  standalone authors in the repo's `fastlane/metadata/android/`.
- **Other tracks:** `store-metadata-writer` (shared-track) drives it in the studio flow;
  `app-identity` (shared-track) owns the title, the short description and the shared copy in `README.md`;
  **writing-track is required** to write or translate a field: `writing-style` is how every
  field is written, and `translate-copy` writes the other languages.

## Where the canonical metadata lives (hub vs repo)

- **studio (hub) flow — the source of truth is the hub:**
  `$APP_HUB/<slug>/store/play/metadata/<locale>/…`, with release notes grouped by
  build at `<slug>/store/play/changelogs/<versionCode>/<locale>.txt` — one version,
  every language, side by side, which is how they are written and reviewed. (A flat
  `changelogs/<versionCode>.txt` is also read, and means "the same text in every
  locale".) Graphics sit apart, under `<slug>/media/play/<locale>/images/`, because
  `play-store-media` produces them at a different time. Scaffold, write, and
  validate **there**. Default URLs
  come from a studio hub's `DATA.md` when there is one.
- **Standalone flow (no hub)** — author directly in the app repo's
  `fastlane/metadata/android/<locale>/…`.

## Workflow

### 1. Check fastlane (supply)
Detect whether fastlane is set up:
- `fastlane/` directory with a `Fastfile` and/or `metadata/android/`,
- `fastlane` in the `Gemfile`, or `which fastlane` / `bundle exec fastlane`.

`supply` is the Android counterpart of Apple's `deliver`. Scaffolding and validating
need neither fastlane nor credentials, so a missing fastlane does not stop this skill —
say that `play-store-deliver` will need it, and install it only with the user's yes
(it changes the environment; prefer Bundler so the version is pinned). The steps are in
[references/metadata-spec.md](references/metadata-spec.md#fastlane-supply-setup).

### 2. Understand the listing shape
- **One app or several** — product flavors / `applicationId`s each map to their own
  `supply` package name and metadata path (detect this; don't assume one app).
- **Release track** — production / beta / alpha / internal. Changelogs attach per
  `versionCode`; the track is chosen at upload.
- **versionCode** — read it from `app/build.gradle` or `app/build.gradle.kts`; it
  names the release notes. **The two layouts transpose
  here**: the hub groups by build (`changelogs/42/en-US.txt`), `supply` groups by
  locale (`en-US/changelogs/42.txt`). `sync_from_hub.sh` maps one to the other; the
  scaffold and validate scripts read whichever they are pointed at.

### 2a. Ask which languages — ALWAYS ask, never assume
Language choice is the user's decision and shapes everything downstream (how many
files, how much copy to write/translate, screenshot locales). So:

1. First detect what already exists — list the locale folders currently under the
   metadata root (the hub's `store/play/metadata/`, or `fastlane/metadata/android/`) so
   the user sees the starting point.
2. Then ASK explicitly: **single language or multiple?** (don't default to
   multi — one locale is a legitimate, common choice), and **which specific
   languages?**
3. Map each chosen language to its **Play locale code** (`en-US`, `de-DE`,
   `es-419`, `ja-JP`, …). The full list and the **Hebrew gotcha — Play uses
   `iw-IL`, the legacy code, not `he`** — are in
   [references/metadata-spec.md](references/metadata-spec.md#locale-codes).

Use the AskUserQuestion tool when available — it's exactly the branching decision
(single vs multi, and which set) the user should drive. Only scaffold once the
language set is confirmed.

### 3. Ask: text only, or graphics too
This changes the work substantially, so ask up front:
- **Text only** — fastest; title, short/full description, changelog.
- **Graphics too** — the feature graphic (mandatory to publish), the store icon and the
  screenshots are also due. This skill does not make them; it sends the user to the
  skills that do and validates the result (step 5).

### 4. Create / update the metadata files

**Before writing a field, read the `writing-style` skill** (writing-track; invoke it by name),
Parts A and C, and run its pass over the fields before step 6 validates them.
Scaffold the per-locale structure (non-destructive — won't overwrite existing
content):
```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/play-store-metadata/scripts/scaffold_metadata.py <project-root> --locales en-US,de-DE,iw-IL
```
In the studio flow, scaffold and validate against the **hub** store path
`$APP_HUB/<slug>/store/play` (the source of truth); standalone, against
the repo's `fastlane/` as above.

Then fill the fields. The title and the short description come from the README's
identity block in both flows (`App Store name`, `Play short description`). In the
studio flow the rest of the wording comes from the
profile (via `store-metadata-writer`); standalone, take the shared copy from the
app's `README.md` (the `app-identity` skill's source of truth) when it also ships on
Apple — else write the base language with the user. **The other languages go through
`translate-copy`** (writing-track): hand it each field with its key, what the field is, its
character limit and the locales; it writes each from the meaning against the app's glossary
and returns it, and this skill validates and writes the files. The translated string, not
the source, must fit — a field it could not fit comes back marked, and the cut is decided
here, never by truncating. **`writing-track` is required for this:** when `translate-copy` is not available in the session, stop and say so — the track is enabled for this repo (`factory-setup`) and the step is run again; no locale is translated without it. Field list, limits, and which files are per-locale vs shared are in
[references/metadata-spec.md](references/metadata-spec.md#text-fields--limits).

### 5. Graphics — **`play-store-media` owns them**
This skill does not produce Play graphics. The feature graphic (**1024×500**,
mandatory for the listing to go live) and the screenshots are captured, sized and
written into the media tree by **`play-store-media`**; the **512×512** store icon is
written there by `android-icon-generator` (`--play-icon`). Trigger them, then come back
and validate: the validator checks that each is present and a file of the right name.
The sizes and the full asset list are in
[references/metadata-spec.md](references/metadata-spec.md#graphics).

### 5b. In-app products / subscriptions — author into the hub
If the app sells Play in-app products, **this skill authors their metadata** (the
deliver skill only syncs + uploads). Write each into the hub at
`<slug>/store/play/iap/<product-id>/` (`<locale>/name.txt` + `<locale>/description.txt`,
`price.txt` with the base price, e.g. `6.99 USD`, and `product.txt` with the type).
Include a `<locale>/` for the app's **default listing language** — Play refuses a
product without it, and it is not necessarily en-US. Lift the copy from the
profile/README — don't invent. Play **one-time products / subscriptions** are delivered by **`play-store-deliver`** via the
Play Developer API (AndroidPublisher v3), not `supply` — author them here, it uploads them.

### 6. Validate against Google's requirements
Always validate before handing off — over-limit fields, a missing feature graphic,
or fewer than two screenshots are the common Play listing rejections:
```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/play-store-metadata/scripts/validate_metadata.py <project-root>
```
It checks character limits, required fields per locale, changelog limits, and
graphic presence, and prints a report. Fix every error it flags.

It also reports the **contact details**, which `supply` never sets and Play requires
before an app is published: the contact email is the support address in the hub's
`DATA.md` (`### support mail`), and the contact website is the app's support URL from
that section's table (its page + `#contact`). No address is an error; no row for the
app is a warning — add the row, do not use the studio home. No such section: the
Contact email, with a warning. They are not files in the listing tree — they are read
from `DATA.md` when `play-store-deliver` sets them, so there is nothing to drift.

### 7. ASO — Play has no keywords field
Unlike the App Store (a hidden 100-character keywords field), Google Play has no
keyword field: every term a search could match is in text a person reads. **Google does
not publish how search weighs the title, the short description and the full
description**, so there is no density to aim for and no position that is known to count.
What Google does say, and what this skill holds to:
- the title and the descriptions describe what the app does, accurately, in everyday
  language, not a list of keywords;
- the short description appears in search results, and users may read only the first
  sentences of the full description — so the terms a user would type belong in those,
  where a sentence truly needs them;
- repeated keywords, a comparison with another app, "free", "#1" and "best" are refused.

**The full rules are in one place**: `store-metadata-writer`'s `play.md` reference
(shared-track), read on Google's own pages and dated. A rule learned here is added
there. Detail in
[references/metadata-spec.md](references/metadata-spec.md#aso-on-google-play-there-is-no-keywords-field).

### 8. Hand off to `play-store-deliver` (this skill does not upload)
Authoring ends at validation. **Uploading is a separate skill** — once the hub
content is written and the validator is clean, hand off to **`play-store-deliver`**,
the single Play send-surface: it syncs the hub tree down into
`fastlane/metadata/android/`, re-verifies completeness (blocking on any missing
field), and uploads via `fastlane supply` (Google Play Developer API, service-account
key from the track's resolver — `shared/credentials.py`). Tell the user that's the next step; don't run `supply`
from here.

The Play-Console-only leftovers (Data safety form, content rating (IARC), pricing &
countries, app-content declarations, creating the app entry) are listed in
[references/metadata-spec.md](references/metadata-spec.md#done-on-the-play-console-website)
and are completed during `play-store-deliver`.

## Report

Given when the validator has run on what was written, in the conversation and in the user's
language. The same entry is appended to `<slug>/content-log.md` in the hub, or
`CONTENT-LOG.md` at the root of the app's repo when there is no hub.

- **Read** — `profile.md` and its commit in the studio flow, the repo's `README.md`
  standalone; the locale folders that already existed; the versionCode as read from
  `app/build.gradle`; the `### support mail` section of `DATA.md`; `validate_metadata.py`'s
  report.
- **Wrote** — per locale: title, short description, full description, the changelog for that
  versionCode, any `iap/<product-id>/` files — under `$APP_HUB/<slug>/store/play/` or the
  repo's `fastlane/metadata/android/` — each with its length against the limit. Nothing was
  uploaded.
- **Decided** — the languages (the user's answer), text only or with graphics, the search term
  placed in the title, how the title was fitted to 30 characters, what a translation gave up
  to stay within a limit, existing human-written copy left as it was.
- **Sources** — for each sentence of the short and full description: the profile line (or
  README section) it comes from. For a translated field: the base-language field. For a
  release note: the change in that versionCode it describes.
- **Open** — validator errors left, a feature graphic or screenshots still owed by
  `play-store-media`, no support address in `DATA.md`, the Console-only forms; nothing
  reaches Play until `play-store-deliver` runs.

## Boundaries

- **It authors and validates; it does not upload.** `play-store-deliver` sends the
  listing, and `play-store-ship` builds and uploads the AAB.
- **It does not decide the app's title.** That is `app-identity`'s, settled once for
  both stores; this skill fits it to Play's 30-character limit and says so if it
  cannot.
- The Apple counterpart is `app-store-metadata`. The two stores share the decisions
  and share almost no field shapes.

## What's safe to do vs ask first
**Safe:** scaffolding the folder structure, drafting/cleaning field text within
limits, validating, fixing over-limit strings (with the user's wording).
**Ask first:** installing fastlane/gems, overwriting existing human-written copy.

## Reference files
- [references/metadata-spec.md](references/metadata-spec.md) — fields, limits,
  locale codes (incl. the `iw-IL` Hebrew gotcha), graphic specs, ASO guidance,
  fastlane supply setup, and the website-only steps.
- [scripts/scaffold_metadata.py](scripts/scaffold_metadata.py) — create the
  per-locale file tree (non-destructive).
- [scripts/validate_metadata.py](scripts/validate_metadata.py) — validate against
  Google's limits and required fields.

## Related skills
- `play-store-deliver` — uploads what this authors and validates.
- `play-store-media` · `android-icon-generator` — the graphics and the store icon.
- `play-store-compliance` — the listing rules that get an app removed.
- `store-metadata-writer` (shared-track) — the cross-store authoring that drives this skill.
- `translate-copy` · `writing-style` (writing-track) — the other languages, and the craft.
- `app-store-metadata` — the Apple counterpart.
