---
name: store-metadata-writer
description: >-
  Write an app's store listing text the way a copywriter does, for every store it is
  released in — App Store, Google Play, Microsoft Store — from its profile: a brief the
  owner approves, then each field written to that store's own rules, into the one
  place the delivery skills read. Use when the user wants listing copy written or
  refreshed for a release, says "write the store text", "update the listing", "prepare
  the metadata" ("תכתוב את הטקסט לחנות", "עדכן את הליסטינג"), or when a profile changed
  and the stores have not caught up. **It needs a hub** (`$APP_HUB`) and a profile in
  it: prefer it when there is one, because it keeps the stores consistent and hands
  each the files it owns; for a single app with no hub, go to app-store-metadata or
  play-store-metadata directly, which author in the repo's own fastlane tree. It does
  NOT upload anything (app-store-deliver / play-store-deliver / microsoft-store-ship do), does NOT decide the
  app's name (app-identity), and does NOT write the website.
---

# Store Listings — Profile → App Store, Google Play, Microsoft Store

> **Conversational language:** talk to the user — questions, summaries, reports — in **the language the user writes in** — unless a `conversational language` is set in the hub `DATA.md` (`$APP_HUB/DATA.md`), which overrides it. This sets the *conversation* language only — content/deliverables follow the app's target locales.

One profile, one brief, and a listing for each store the app is released in. This skill
decides **what is said** about the app once — the brief — and then writes each store's
fields to that store's own rules, so the listings agree in what they promise and differ
only where the stores do. It does not invent copy, and it does not touch a website.

## The stores

What each store accepts, shows first, reads for search and rejects is in one file per
store. They are the only place those rules are written; read the file of each store the
app is released in before writing a field for it.

| Store | Rule file | Who writes the files and checks the limits | Who sends it |
|---|---|---|---|
| App Store | [references/apple.md](references/apple.md) | `app-store-metadata`, `aso-keywords` | `app-store-deliver` |
| Google Play | [references/play.md](references/play.md) | `play-store-metadata` | `play-store-deliver` |
| Microsoft Store | [references/microsoft.md](references/microsoft.md) | this skill | `microsoft-store-ship` |

The three files share one structure, and [references/stores.md](references/stores.md)
says what it is, how sure each line in them is, and how to change a rule, add a store or
remove one.

This file is the method. What running it taught — the runs behind each rule — is in
[LESSONS.md](LESSONS.md).

## Prerequisites

- **Tools:** none beyond Claude Code — `writing-style`'s `measure_copy.py` (Python 3, standard library) for Step 6b, and `curl` for the privacy-URL check. The per-store validators and `sync_from_hub.sh` belong to the skills they ship with.
- **Credentials:** none used here — `DATA.md` names the App Store Connect key (Issuer ID, Key ID, `.p8` path) for the deliver step; this skill only reads that it is recorded.
- **Hub (`$APP_HUB`):** required — reads `DATA.md` and `<slug>/profile.md`, consumes `<slug>/media/apple/`, and writes the brief (`<slug>/store/brief.md`) and every listing field under `<slug>/store/apple/…`, `<slug>/store/play/…` and `<slug>/store/microsoft/…`.
- **Other tracks:** `app-store-metadata`, `aso-keywords`, `appstore-media`, `apple-app-store-screenshots` (apple-track); `play-store-metadata`, `play-store-media` (android-track); `microsoft-store-media`, `microsoft-store-ship` (windows-track). The deliver skills (`app-store-deliver`, `play-store-deliver`) and `ship-apple-app` / `play-store-ship` run later, from the hub this skill filled. `writing-style`, `copy-review` and `translate-copy` (writing-track). `app-profile` and `app-identity` are this track's.

**Prerequisite — the profile (run `app-profile` first).** What the app is and does
lives in `$APP_HUB/<slug>/profile.md`. Its **Derived copy** section already holds
the store's limit-bound strings (one-liner, promo line); the name, the subtitle and
Google Play's short description are not there — they are in the app repo's
`README.md` identity block. Site strings (card sentence, hero, meta) are not there
either, and are not this skill's: `page-copy` owns them in `<slug>/site/page.md`. Before writing any listing field, check the profile exists:
- If it exists, read it — lift the Derived copy, don't re-invent store copy.
- If it does not exist, **run `app-profile` first**, then return. (`app-profile`
  is itself built from the app repo's `README.md`, which the `app-identity` skill
  writes — so the full chain is `app-identity` → `app-profile` → this skill. If the
  name/README isn't settled yet, that's where to start.)

**Two directories are in play — do not confuse them:**
- **The hub** (`$APP_HUB`) — the **source of truth, and where the
  metadata itself lives.** You READ the profile + `DATA.md` here and you WRITE the
  per-locale store metadata here, under `<slug>/store/`.
- **The app's native project** — you do **not** author metadata here. Its
  `fastlane/metadata` is a generated artifact, synced down at deliver time and
  git-ignored. The one listing artifact that stays in the app repo is its
  `README.md` — the identity block and feature list, owned by `app-identity`.

## The hub store layout (the metadata source of truth)

All listing fields, every locale, in fastlane format, live in the hub:

```
$APP_HUB/
  DATA.md                                  # studio-wide data (URLs, contact, copyright, App Store Connect .p8) — see below
  <slug>/
    profile.md                             # narrative source of truth
    store/
      apple/
        metadata/<locale>/                 # name, subtitle, description, keywords, promotional_text, *_url
        metadata/                          # root: copyright.txt (from DATA.md), primary_category.txt, …
        metadata/review_information/       # contact_* (from DATA.md), demo creds, notes
        release-notes/<version>/<locale>.txt   # "What's New", versioned
      play/
        metadata/<locale>/                 # title, short_description, full_description
        changelogs/<versionCode>/<locale>.txt   # changelog, grouped by build
      microsoft/
        <locale>/                          # description, short_description, features, keywords, release_notes, captions
        <locale>/addons/<product-id>/      # name, description of an add-on
      direct/
        release-notes/<version>/<locale>.txt   # what the update window of a direct download shows
    media/apple/ · media/play/             # screenshots / graphics (existing)
```

## `DATA.md` — studio-wide data (read it; don't re-author)

The hub-root `DATA.md` holds the values shared by every app — pull from it rather
than asking or inventing:
- **Contact** (review information): name, `email_address`, `phone number`.
- **Copyright** (e.g. `2026 <Studio Name>`) → Apple `copyright.txt`.
- **Default URLs**: marketing / support / privacy (with `{app-slug}` substituted).
- **Support mail** (`### support mail`): the one support address and the per-app support-URL table. The support URL is the **app's own page + `#contact`** from that table — not the generic default — and the App Store review email and the Play contact email are the rule's address. No row for the app: leave the URL open and ask for the row; no such section: the Contact email, with a warning.
- **App Store Connect API key**: Issuer ID, Key ID, and the **`.p8` path** — used by
  the deliver/upload step. (Play key: when present.)
- **`conversational language`**: the language every skill talks to the user in
  (questions, summaries, reports).

## Data flow — the hub is the SoT; fastlane syncs down at deliver

The metadata is produced and kept in the hub. fastlane never authors it; the
per-store **deliver/supply skill syncs the hub tree down into the app repo's
`fastlane/` and then uploads — every time it runs**, and the **user** runs that
outward-facing step (why: see
[LESSONS.md](LESSONS.md#the-listing-moved-to-the-hub-so-the-app-repos-copy-could-not-drift)).

```
 the hub  (SOURCE OF TRUTH — written + kept here)       app repo (generated at deliver)
 ──────────────────────────────────────────────        ───────────────────────────────
 <slug>/profile.md ─READ→ store-metadata-writer (you)
                              │ write per-locale fields
                              ▼
 <slug>/store/apple/metadata/<locale>/…  ──sync──▶  fastlane/metadata/…           ─deliver→ App Store
 <slug>/store/play/metadata/<locale>/…   ──sync──▶  fastlane/metadata/android/…   ─supply→  Play
 <slug>/store/apple/release-notes/<ver>/ ──sync──▶  fastlane/metadata/<locale>/release_notes.txt
        ▲ DATA.md (contact, copyright, URLs, .p8 path)
```

**The sync and the upload are not part of this step.** This skill and the workers it
drives only fill the hub; the deliver skills sync and upload, later, when a person asks
for it. The profile's `Project:` field names the local app repo the
sync later targets.

> **This skill is the fix when a deliver-time sync reports "missing data".**
> `sync_from_hub.sh` verifies the hub is complete before upload; on failure it names
> the locale + field and points back **here**. Fill those fields in the hub
> (`<slug>/store/…`), then re-run the sync.

**Two hard rules, before anything else:**

1. **Never fabricate.** Every field traces to the profile or an explicit answer
   from the owner. The long description is *assembled* from profile sections, not
   invented. A claim you can't ground is an Open question, not a guess.
2. **The voice is the card's, the sentences are `human-voice.md`'s.** The brief names
   the app's voice family and the owner approves it; the card (in `writing-style`'s
   `voice-families.md` reference) says how this kind of product sounds and what it
   never says, and `human-voice.md` says how a sentence is built. No list of words is
   kept here. Section and feature lines name the content, never exhort.

---

## Step 1 — Inputs

Ask the user (use `AskUserQuestion` if not given):

- **Slug** — which profile to read (`$APP_HUB/<slug>/`). Metadata is
  **written under `<slug>/store/`** in the hub, not in the app repo.
- **App's native project path** — the **sync target at deliver time** (not where
  metadata is authored) and the source of technical facts (the `versionCode` /
  build number, the bundle / application id).
- **`DATA.md` (hub root)** — read it for **contact** (name/email/phone), **copyright**,
  **default URLs**, and the **App Store Connect `.p8` path** + Issuer/Key ID. Don't
  ask the user for these or invent them.
- **Which stores** — App Store, Google Play, Microsoft Store: the ones the app is
  released in, or about to be.
- **Which locales, per store** — **English is the primary/default** (the studio default).
  Store listings *may* be multi-locale even though a studio website may be English-only;
  translating approved copy is fine, inventing is not. Map each language to its
  store locale code — and mind the **Hebrew gotcha**: App Store uses `he`, Google
  Play uses `iw-IL`.
- **Release notes** — "What's new" is per release and is **not** in the profile.
  Ask for this release's notes (or record a TODO); don't invent them. Store them in
  the hub **by version**: `<slug>/store/apple/release-notes/<version>/<locale>.txt`
  and Play `<slug>/store/play/changelogs/<versionCode>/<locale>.txt` — grouped by
  build, one folder per versionCode, which is the folder `play-store-ship` hands to
  `publish_aab.py --notes-dir`. A flat `<versionCode>.txt` is not that shape. The
  Microsoft Store's are `<slug>/store/microsoft/<locale>/release_notes.txt`. **An app
  that is also a direct download gets a fourth copy**:
  `<slug>/store/direct/release-notes/<version>/<locale>.txt`, which the direct-
  distribution skills — Mac, Windows and Linux — put in the update window. It is the same notes without what is
  true only of a store build, and it may name what a store listing may not (the direct
  version's own features). The README's newest version-history entry (`app-identity`)
  is the raw material for all of them.
  **A universal app can need different notes per platform** — the Mac release
  talks about the menu bar, the iOS one about the keyboard. Write the shared text
  as `<locale>.txt` and the variant beside it as `<locale>.<platform>.txt`
  (`he.osx.txt`), the same convention as the `<field>.<platform>.txt` overrides.
  The deliver sync applies the variant only when given `--platform`; without it,
  the shared text ships. **Never author release notes in the app repo's `fastlane/`**
  — that tree is rebuilt from here on every send (why: see
  [LESSONS.md](LESSONS.md#release-notes-written-in-the-app-repos-fastlane-vanish-without-a-report)).
  **Don't assume the release is the app's first.** Check the app's existing store
  status first — if an earlier version is already live, write **update-style** notes
  ("what changed"), never launch copy (why: see
  [LESSONS.md](LESSONS.md#the-release-is-not-the-apps-first)).

## Step 1b — The brief, and stop for the owner's yes

A listing is written from a brief, like a page. Write it into
`<slug>/store/brief.md` in the hub and show it; nothing is written into a field before
the owner approves it. When the app's page already has an approved brief
(`<slug>/site/page.md`, `## Brief`), start from it — the one thing and the terms are the
same product — and change only what a store changes.

- **Reader.** Who is searching the store for this, and what they typed.
- **The one thing.** The single sentence a visitor must take away: one idea, what the
  user does and what they get, with an example of a real task. Two ideas joined by "and"
  are two things; choose. Read it alone, as someone who has never seen the app, before
  it is shown. It goes in the field
  each store shows first: the subtitle and the description's first sentence on the App
  Store, the short description on Google Play, the first 270 characters of the short
  description on the Microsoft Store.
- **Voice.** The app's voice family and its card, from `writing-style`'s
  `voice-families.md` reference, as read from the profile; a profile with no family is
  asked about here.
- **Terms.** The few nouns the listing uses for the app's own things, and for other
  companies' products, as the reader calls them. The same terms as the app's interface
  and its page.
- **What leads, and what is listed.** The three or four capabilities that get a
  paragraph, in the order of use, and the ones that get a line.
- **Per store.** What differs in this store's build or rules: a feature the build leaves
  out, a platform that may not be named, a purchase that is sold differently.
- **Left out.** What the app does and the listing does not say, and why.
- **Media needed.** A screenshot or caption a field depends on that does not exist yet,
  as a request for the skill that captures media.

## Step 2 — Build the store-neutral copy block (from the profile)

**Before writing any string, read `writing-style`** (writing-track), Parts A and C, and
its `human-voice.md` reference — what makes copy read as written by someone who knows the
product, and the patterns to look for. Step 6b runs its pass over the result.

Read the profile's **Derived copy** and body, and assemble the canonical strings
ONCE — store-neutral — so every store stays in sync. Map each to its profile source:

| Canonical string | From the profile |
|------------------|------------------|
| App name / store title | the app repo's `README.md` **identity block** (`App Store name`) — NOT the profile, which deliberately does not carry it |
| Subtitle | the same README identity block (`Subtitle`) |
| Short value line (the description's opening is written from it) | Derived **one-liner** |
| Promo line | Derived **promo line** |
| Long description | *assembled here* from **What it is** + **Key features** + **Advantages / differentiators**, in house voice |
| Play short description | the same README identity block (`Play short description`, ≤80) — NOT the profile |
| Keyword set (primary + secondaries) | the app's own vocabulary in **Key features** / **Positioning** — real terms, not invented |
| Terms each visible field should carry | from `aso-keywords`, when a study was run: per locale, the terms for the promotional text, the description's first sentence and the screenshot captions, each with its reason. It sends terms, never sentences — the wording is written here, and a term that cannot be said truthfully and naturally is left out and named in the report |
| Privacy URL | from `DATA.md` — **it must resolve**, wherever it is hosted |
| Support URL | the app's row in `DATA.md`'s `### support mail` table (its page + `#contact`) — the generic default only when the section is absent |
| Marketing URL | the app's own page — its row in `### support mail` without `#contact`, per locale, each checked to answer 200 with no redirect. Never the studio home: `app-store-metadata` fails validation on it |
| Review email (Apple) · contact email + website (Play) | the support address in `### support mail`; Play's contact website = the support URL |

> **The Privacy URL must exist before you submit — a dead privacy URL fails App
> Review.** If the studio has a website repo (`$SITE`), that repo's own skill produces
> the page; otherwise host it anywhere that resolves. Confirm the page is live before
> the URL goes into the listing, with a browser User-Agent — a 403 is **not** proof of
> absence: `curl -A '<browser UA>' -I <url>`, and confirm the page title, not just a
> soft 200 (why: see [LESSONS.md](LESSONS.md#a-403-on-the-privacy-url-is-not-proof-of-absence)).

If the profile is missing a string you need (e.g. the promo line),
**have `app-profile` add it first** — it owns that file and its translation — then
lift it. If the README's identity block lacks the Play short description, **have
`app-identity` decide and record it** — never write one here.

## Step 3 — Map to each store's fields (the heart)

Fit the canonical block to each store. Don't just truncate one store's string to
fit the other — write each field to use its own room, and to do the job that store's
rule file gives it (section 3 of each file). The table is the map: which field of each
store carries which part of the block.

| Canonical | App Store | Google Play | Microsoft Store |
|-----------|-----------|-------------|-----------------|
| App name | name | title | the reserved name |
| The line under the name | subtitle | short description | short description, the part that shows |
| Promo line | promotional text | folds into the top of the full description | folds into the short description |
| Long description | description | full description | description |
| Feature list | lines inside the description | lines inside the description | `features`, a field of its own |
| Keywords | the hidden keyword field | none — said in the text where a sentence needs them | seven whole terms |
| Release notes | What's New | `changelogs/<versionCode>/<locale>.txt` | `release_notes.txt` |
| In-app purchase | display name and description | managed product name and description | add-on name and description |
| Screenshot caption | on the image — `appstore-media` | on the image — `play-store-media` | a field, one per screenshot |
| Privacy | privacy URL field | Data safety form (on the website) | privacy URL, on the Properties page |

**No limit is written in this table.** Each field's limit is in section 1 of its store's
rule file, and only there: a number kept in two places is a number that drifts.

Divergences to handle deliberately:
- **Keywords.** Apple has a hidden 100-character field, Microsoft seven whole terms, Play
  none. The same intent goes into Play's visible text — hand it to
  `play-store-metadata`'s ASO step — and only where a sentence truly needs the term.
- **Who reads the long text.** The App Store's search does not, though web search engines
  show it; Google does not say; Microsoft says keywords used naturally in the description
  help its search. In all three the rule is the same — the words a user would type, where
  a sentence truly needs them — and in none is a sentence written to hold a term.
- **A comparison with another app** is not allowed on Google Play and not in Apple's
  subtitle, and Microsoft bars another product's name. A "compared with" passage belongs
  to the app's page on the site, not to a listing.
- **The first paragraph of the description must stand alone** in all three: Apple shows
  it before "more" and web search shows it, Google says users may read only the first
  sentences, and Microsoft uses it as the short description when that field is empty.
- **The feature list.** On the Microsoft Store it is a field of its own and is not
  repeated inside the description; on the other two it is lines inside the description.
- **What a build leaves out.** A store's build may lack a feature the others have (an
  updater, a second way to buy, a file format). Each listing describes its own build;
  the brief's "Per store" line is where this is decided.
- **Subtitle vs short description.** Same message, different room, and both
  decided by `app-identity`: lift each from the README as it stands. Never fill one
  from the other.
- **Release notes.** Play's room is the smallest: write that one, and expand it for
  Apple.
- **The first two lines of the description say what the app does and for whom.** They
  are what shows before "more"; never spend them on a mood scene, a run of fragments or a
  negation. The promotional text is one or two plain sentences: what it does, and who or
  where it works.
- **Description headings name their content** — `HOW BACKUP WORKS`, `WHAT THE PURCHASE ADDS`,
  `PRIVACY` — never hype (`DISCOVER…`, `WHY X?`) or a clever line.
- **Release notes say what changed for the user**, in plain words, with no class or API
  names.
- **Never hardcode a price** in description / promotional text / release notes —
  storefront prices vary and a written number goes stale (why: see
  [LESSONS.md](LESSONS.md#a-written-price-goes-stale)). The price lives only in the
  IAP/pricing config; in free text say "one-time purchase, not a subscription" without
  the number.

## Step 4 — Hand off the mechanics to the per-store skills

Pass the mapped copy to the skills that own the file layout + validation. Don't
re-implement scaffolding or validation here — those skills own it, and each writes
into the **hub store tree** (`<slug>/store/…`), not the app repo:

- **App Store** → `app-store-metadata` (scaffold `<slug>/store/apple/metadata/<locale>/`,
  write the fields, validate Apple's limits) **+** `aso-keywords` (the 100-char
  keywords field). **If the app has a Pro/IAP tier**, `app-store-metadata` also authors
  the IAP listing into `<slug>/store/apple/iap/<product-id>/` in this canonical layout
  (the one `app-store-deliver` reads field-for-field — don't improvise paths; on the
  45-char description see
  [LESSONS.md](LESSONS.md#the-storekit-description-is-almost-always-longer-than-45)):
  ```
  <slug>/store/apple/iap/<product-id>/
    product.txt                  # product_id, reference_name, type, cleared_for_sale
    price.txt                    # price point / tier, cleared-for-sale
    <locale>/display_name.txt    # ≤30
    <locale>/description.txt     # ≤45  ← rewrite the .storekit description to fit; don't copy it
    review/notes.txt
    review/screenshot.png        # REQUIRED reviewer screenshot
  ```
  The **reviewer screenshot** is captured by `appstore-media` to the pinned path
  `media/apple/<App>/<locale>/iap/review_screenshot.png`; `app-store-metadata` copies it
  from there into `review/screenshot.png` (it knows the product-id). `app-store-deliver`
  reads it from `review/screenshot.png`, and an IAP can't be submitted without it.
- **Google Play** → `play-store-metadata` (scaffold
  `<slug>/store/play/metadata/<locale>/`, write the fields, validate, fold the
  keyword set into the description text; author Play in-app products into
  `<slug>/store/play/iap/` when present).
- **Microsoft Store** → written here, since no skill owns these files: one folder per
  language under `<slug>/store/microsoft/<locale>/` with `description.txt`,
  `short_description.txt`, `features.txt` (one per line), `keywords.txt` (one per line),
  `release_notes.txt`, `captions.txt` (one per screenshot, in the order of
  `microsoft-store-media`'s `shots.md`) and, for each add-on, `addons/<product-id>/`
  with `name.txt` and `description.txt`, each checked against the limits in
  [references/microsoft.md](references/microsoft.md). The language folders are the
  package's languages, in Partner Center's codes. `microsoft-store-ship` (windows-track)
  turns them into the listing CSV and fills the submission; the two texts for the
  certification testers are its own.

## Step 5 — Screenshots (per-store sizes)

The Apple App Store-format media lives in `$APP_HUB/<slug>/media/apple/`,
in the **canonical media tree** owned and defined by `appstore-media` (`<App>/<locale>/{screenshots,app-preview,iap,raw}/`,
with scriptwriter docs at the apple root) — consume leaf paths from it, don't redefine it.
**This skill consumes it — it does not capture.** The capture runs in the **app's repo**
(`appstore-media` drives an XCUITest demo flow; `apple-app-store-screenshots` conforms a
single image), and `appstore-media` writes its output **directly** into `media/apple/` here in the hub. If that
folder is empty, produce the media in the app repo first (via `ship-apple-app` phase 5,
or directly), then return.
- **App Store** → device sizes, sourced from `media/apple/`.
- **Google Play** → the feature graphic **1024×500** (mandatory) + phone/tablet are
  **non-Apple formats**; they live in a sibling `$APP_HUB/<slug>/media/play/`
  folder, produced by `play-store-media`; `play-store-metadata` checks they are there.
- **Microsoft Store** → desktop screenshots per language, the 300×300 tile and the
  optional hero art, in `$APP_HUB/<slug>/media/microsoft/`, produced by
  `microsoft-store-media` (windows-track). Its `shots.md` is what the captions are
  written from.

A *Media needed* request in the brief goes to the media skill of that store.

## Step 6 — Cross-store consistency pass

Before handing back, verify the listings agree where they should:
- same app name, same value-line *meaning*, same privacy URL, same screenshot
  story, aligned version + release notes;
- intentional differences (subtitle vs short-description wording, keyword
  placement, a feature one build leaves out) are fine — **different value propositions
  are a bug**; reconcile to the brief.
- every field passes section 5 of its store's rule file: no price or "free" in Apple's
  name, subtitle or screenshots, no other mobile platform or store named there, no rank claim, promotion or comparison with another app on Play, no
  pricing term or other product's title in Microsoft's keywords.

Run each store skill's validator and fix every error before reporting done.

## Step 6b — Edit before you ship it (`writing-style`) — REQUIRED

Draft copy is not finished copy. Run **`writing-style`** over the fields you just
wrote, before Step 7:

```bash
python3 "$(find "${CLAUDE_PLUGIN_ROOT}/.." "${CLAUDE_PLUGIN_ROOT}/../.." -maxdepth 6 -path '*writing-track*/skills/writing-style/scripts/measure_copy.py' 2>/dev/null | head -1)" <slug>/store/
```

It catches what writing a listing reliably produces and re-reading it reliably misses
(why: see
[LESSONS.md](LESSONS.md#what-a-listing-draft-reliably-produces-and-re-reading-reliably-misses)).
`human-voice.md` and the voice card hold the rules; the skill is the pass that applies them. Do it **before**
delivering, not after: tightening changes lengths, so re-run the store validator
afterwards.

## Step 6c — Review (`copy-review`) — REQUIRED

Then run **`copy-review`** (writing-track), kind *store listing*, over the source-language
fields: every claim against the code, per platform, and the cold read. A promise the store
makes and the app does not keep is the finding this step exists for. For a new listing or a
large rewrite it recommends another model's read, and waits for the user; release notes and
a one-field fix are never sent. Fix here what it returns — it rewrites nothing — and re-run
the store validator if a length moved.

## Step 6d — Show the listing, and get it approved

When the fields are written and checked, the owner sees them as a visitor will, before
anything is sent. A correction made here is made again in every language already
written. **Ask which language to show**: the source, or a review copy in
the owner's own language (the conversational language in `DATA.md`). A review copy is a
faithful reading aid, written through `translate-copy` to `<slug>/store/review.<lang>.md`; it is never a listing
and is never sent.

Show, per store, in the order a visitor meets them: the name and the line under it, what
shows before "more", then the rest — each field with its count against its limit. Then
wait. A listing the owner has not seen is not finished.

## Step 6e — Other languages, after the yes

No language is written before the owner has approved the source in Step 6d: a sentence
corrected there would otherwise be corrected again in every language.

**Other languages** are written by the store's own skill (`app-store-metadata`,
`play-store-metadata`), which hands the fields to `translate-copy` (writing-track) with each
field's character limit and validates what comes back. **For the Microsoft Store this
skill is the caller**: it hands `translate-copy` the five files with the limits in
`references/microsoft.md` — the short description's limit and the 270 characters of it that show, 200 a feature
line — and checks what comes back. Keywords are not translated word for word in any
store: they are the terms a person types in that language. Apple's are researched per
language by `aso-keywords`; the Microsoft Store's seven are written here, per language,
from the words the translated description uses, and are not handed to `translate-copy`.

**A translation runs longer than its source.** On a description written near the limit,
most European languages come out over it (measured on a 3,800-character English
description: eight of twelve languages passed 4,000). So before the fields are handed
over, say in the handoff **which sentences may go, in order**, and which may not — the
first paragraph, a stated limit of the app and the headings never do. A language that
had to cut is named in the report with what it cut, and a store with more room (the
Microsoft Store's description) keeps the full text.

**A sentence the source did not change keeps its translation.** When a listing is
rewritten, hand `translate-copy` the diff of the source beside the existing translation:
unchanged sentences move to their new place as they are, and only new or changed ones
are written again.

## Step 6f — Every correction is asked one more question

When the owner corrects a sentence, fix it, re-run the pass on it, and ask: **is this one
sentence, or a rule?** A correction that would apply to the next listing is written down
where it belongs, in the same turn:

- how a sentence is built → `writing-style`'s `human-voice.md` reference;
- how this kind of product sounds → its voice card;
- what a store accepts, shows or rejects → that store's rule file;
- a term → the glossary (`translate-copy`);
- this process → this file, or `LESSONS.md` with the run behind it.

A line for a skill or its references is changed only in a checkout of `app-factory`, the
repo these plugins come from (`$APP_FACTORY` when set), by its
`docs/maintenance/4-changing-a-skill.md`. No checkout: put the rule in the report. Never
edit the installed copy; an update replaces it.

Say which file was changed, that the rule waits in the report, or that the correction was
about this listing only.

## Step 7 — What stays on the store websites (one checklist)

fastlane can't do these. Give the user a single consolidated list:
- **App Store Connect:** age rating, pricing & availability, the App Privacy
  "nutrition label", export compliance, creating the app record.
- **Play Console:** the Data safety form, content rating (IARC), pricing &
  countries, app-content declarations, creating the app entry.
- **Partner Center:** reserving the name, price and markets, properties (category,
  privacy policy), the age-rating questionnaire, the package, and the two texts for the
  certification testers — all `microsoft-store-ship`'s.

## Step 8 — Hand off

Tell the user:
- **where the metadata lives** — the hub's `<slug>/store/…` (the source of truth);
  the app repo's `fastlane/metadata/…` is only a synced copy created at deliver time;
- **what was lifted vs composed** — the name, subtitle and Play short description
  came from the README, the other limit-bound strings from the profile; the long
  description and release notes were assembled/collected here;
- **Open questions / missing strings** — and that the fix is to update the profile
  first (`app-profile`), then re-derive.

Do not upload or publish — uploading is owned by the **deliver skills**
(`app-store-deliver` / `play-store-deliver`) and to `microsoft-store-ship`, is outward-facing, and is the user's
call. Your job ends when the hub (`<slug>/store/`) is complete and validated.

## Report

Given when the hub's `<slug>/store/` is complete and validated (Step 8), in the
conversation, in the user's language.

- **Read** — `<slug>/profile.md` and `DATA.md` at the hub's commit, the README identity
  block (name, subtitle, Play short description) at the app repo's commit, the version and build number from the project, the media
  folder.
- **Wrote** — the brief; each field under `store/apple/`, `store/play/` and
  `store/microsoft/`, per locale; the release notes, for which version and versionCode.
- **Approved** — the brief, and the listing as shown, in which language; or that it is
  still waiting to be seen.
- **Decided** — what was lifted and what was composed here; where Apple's keywords went in
  Play's text; update notes or launch notes.
- **Sources** — each listing sentence: the profile section and line it comes from; name,
  subtitle and Play short description: the README; URLs, contact and copyright: `DATA.md`; release notes: the
  owner.
- **Open** — a string the profile or the README lacked, a privacy URL that did not resolve, release
  notes still TODO, the store-website checklist (Step 7); nothing is sent until a deliver
  skill runs;
  a rule waiting to be added to the factory.

The same entry is appended to `<slug>/content-log.md` in the hub, beside the `store/` tree
it describes.

## Boundaries

- **It writes the hub's copy; it does not send it.** `app-store-deliver`,
  `play-store-deliver` and `microsoft-store-ship` send, and gate on what this skill
  produced.
- **A store's rules are in its rule file, and only there.** A limit or a rejection
  learned in a run is added to that file, not to this one.
- **It does not decide the name** (`app-identity`), capture media (`appstore-media`,
  `play-store-media`), or touch the website.
- **It does not re-implement the per-store skills.** Scaffolding and validation belong
  to `app-store-metadata` and `play-store-metadata`, which check against the limits in
  the rule files; this skill
  keeps the stores saying the same thing.
