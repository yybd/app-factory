---
name: aso-keywords
description: >-
  App Store Optimization for APPLE search, done the way an ASO analyst does it: research
  real search terms per storefront with data (App Store autocomplete, the store's own
  results, rating counts; Apple Ads popularity with a key), score them for
  relevance, popularity and difficulty, pack the name, subtitle and 100-character keywords
  field per locale, record the change as an experiment, and review the ranks four weeks
  later. Use when the user wants better App Store search ranking,
  keyword research, to audit or rewrite the keywords field, to choose between name,
  subtitle and keywords, to track ranks, or to review a past keyword change ("מילות
  מפתח", "דירוג בחיפוש", "ASO", "למה לא מוצאים את האפליקציה"). Works fully with no Apple
  Ads account. It owns the keyword strategy and the 100-character field; app-store-metadata
  owns the files, and store-metadata-writer writes the visible copy from the terms this
  skill names. Not for Google Play, which has no keywords field — store-metadata-writer
  writes its visible copy.
---

# ASO Keywords — the analyst

> **Conversational language:** talk to the user — questions, summaries, reports — in **the language the user writes in** — unless a `conversational language` is set in the hub `DATA.md` (`$APP_HUB/DATA.md`), which overrides it. This sets the *conversation* language only — content/deliverables follow the app's target locales.

Most App Store installs start with a search. The store indexes the **name**, the
**subtitle** and the hidden **keywords field** of each locale (plus the category and the
developer name) and ranks on text relevance and on how users behave. This skill does what
a professional does with that: finds the terms people actually type, judges which of
them fit the app, measures how hard each is to win, packs the fields so no byte is
wasted, and — four weeks after the version ships — checks what happened and learns.

**It never invents a number.** Every popularity, difficulty and rank in a study carries
its source next to it, and a term with no signal is said to have none.

## Prerequisites

- **Tools:** Python 3 (stdlib only) and the `openssl` binary (macOS has it) — the scripts
  under `scripts/` need nothing installed.
- **Network:** Apple's public endpoints — the App Store autocomplete, the store's own
  search page, the iTunes Search and lookup APIs. No account.
- **Credentials:** **none required.** Two optional enrichments, each detected:
  - an **Apple Ads API key** at `$KEYS_ROOT/store-api/appleads/api_key.json` (client id, team id,
    key id, `private_key` file beside it) → Apple's own popularity for head terms;
  - an **App Store Connect key** that can read analytics (the apple-track resolver, or
    `--key-json`) → the app's search impressions and page views, for reviews.
- **Which key or certificate:** if `$KEYS_ROOT/APPLE.md` exists, look there first —
  the owner's map of the team, each certificate and its expiry, and which App Store
  Connect key under `$KEYS_ROOT/store-api/appstoreconnect/<name>/` serves what (no secrets).
  `apple-credentials` reads it, reconciles it with the keychain, and keeps it current.
- **Hub (`$APP_HUB`):** optional. With one, a study lives in `$APP_HUB/<slug>/aso/` and
  the listing in `$APP_HUB/<slug>/store/apple/metadata/`; without one, in the app repo's
  `aso/` and `fastlane/metadata/`.
- **Other tracks:** `app-profile` and `app-identity` (shared-track) for what the app is;
  `store-metadata-writer` (shared-track) writes the visible copy from the terms this
  skill hands it;
  `play-store-metadata` (android-track) for Google Play.

## What the numbers are, and where each comes from

| number | with no Apple Ads account | with an Apple Ads key |
|---|---|---|
| **relevance** 1–10 | **you judge it**, against the profile, one-line reason each | same |
| **popularity** 1–10 | the **autocomplete proxy**: how short a prefix makes the store suggest the term, and how high (`hints.py measure`) | Apple's `searchPopularity1to100` ÷ 10 for the **head terms Apple lists** (floor ≈54, measured 2026-10-23); every other term keeps the proxy, **capped under that floor** — Apple's list is the proof it is smaller |
| **difficulty** 1–10 | the store's own results: median rating count of the top ten, and how many carry the term in their name (`serp.py`) | same |
| **chance** 1–10 | our rating count against theirs, and our current rank | same |
| **rank** | the store's search page (top ~12), then the iTunes Search API to 200 (marked `itunes-search` — close, not identical) | same |
| **feedback** | rank snapshots per term; App Store **search** impressions and page views per app from the Analytics Reports API, with a key that can read it | same, and an Ads search-terms report if a campaign ever runs |

**Mac apps:** the Mac App Store's autocomplete is not reachable without a token, so a Mac
app's popularity proxy is **iOS autocomplete** — what iPhone users type — and is labelled
so. Its ranks and difficulty come from the Mac store's own results (`--platform mac`).

**Apple Ads is an enrichment, not a tier.** Even with a key it covers head terms only;
a small app's long tail is scored by the proxy for everyone. When it was used, say so in
the report: *"popularity: Apple Ads for 6 terms (week of …), autocomplete for the rest."*

## Workflow

`S` below is the study file, `<aso>/keywords.json`; `D` is
`${CLAUDE_PLUGIN_ROOT}/skills/aso-keywords/scripts`; `M` is the metadata root.

### 0. Audit what is there (two minutes, always)

```bash
python3 $D/allocate.py --check --metadata M --cc us
```

Lengths (the keyword field in **characters** — see below), spaces around commas, words
repeated across name/subtitle/keywords, singular+plural pairs, stop and category words.

### 1. Brief

Read the profile (`$APP_HUB/<slug>/profile.md`, or the repo `README.md`), the current
metadata per locale and the category. Write down the **jobs** the app does in the
words a user would type, **per language** — Hebrew in Hebrew, not translated. No profile
→ `app-profile` first. Decide the storefronts (the app's main markets) and the platform
(`iphone` or `mac`).

### 2. Universe — 150–400 candidates per storefront

```bash
python3 $D/hints.py S expand --cc us --seed "markdown editor" --seed "writing app" --alphabet
python3 $D/serp.py --cc us --platform mac --term "markdown editor"      # read competitors
python3 $D/apple_ads.py popularity S --cc us --add-matching             # only if a key exists
```

Seeds come from the brief. `--alphabet` adds "seed a … seed z" (א … ת for Hebrew) — the
long tail. Read the top results' **titles and subtitles** for words you missed, and add
them as candidates by hand (`"sources": ["competitor"]`). Suggestions that are another
app's name are flagged `looks_like_app_name`.

### 3. Judge relevance — the gate

For every candidate write `relevance` (1–10) and a one-line `reason` into the study.
**Below 6 is discarded** however popular. Mark competitor brands and trademarks
`"trademark": true` (Guideline 2.3.7). The owner's "never X" goes into `rejected` with
the reason. This is the step a script cannot do, and the one that matters most: a
popular term the app does not satisfy ranks, gets tapped, and is not downloaded — which
teaches the store the app is a poor answer.

### 4. Measure and score

```bash
python3 $D/hints.py S measure --cc us           # popularity proxy for the relevant terms
python3 $D/serp.py S --cc us --platform mac --bundle-id com.example.app
python3 $D/score.py S --cc us
```

Priority = relevance × popularity ÷ difficulty, banded **stretch** (1–2 popular terms
our chance is low on), **core** (≈20), **long tail** (≈15, relevant and rare — where a
small app wins first). The weights are in `calibration.json`.

### 5. Allocate the fields

```bash
python3 $D/allocate.py S --cc il --metadata M --set he:subtitle="…" --exclude "<developer>"
```

The **name and subtitle** are `app-identity`'s: this step tries candidates with `--set`
and proposes the one that covers most — brand + the strongest core term in the name
(readable, not stuffed; a name must first say what the app does, `app-identity`'s first
rule, so a stronger term that says less goes elsewhere), the next core terms as a benefit
in the subtitle — and
`app-identity` decides it with the owner and records it in the README. The script packs each keyword field the storefront indexes
with the words the scored terms still need, then reports what fitted, what did not, and
which strong terms no name/subtitle carries. Iterate with `--set` until the subtitle
reads well and the important terms are covered.

Rules it enforces, and you keep when writing:
- a word the locale's name or subtitle has is never repeated in its keyword field;
- a **phrase** ranks only when **all** its words are in **one locale** — combinations do
  not cross locales;
- one form per stem (note/notes, תזכורת/תזכורות);
- no stop words, "app", category or developer words — Apple indexes those already;
- **each storefront indexes several locales** (US: en-US + es-MX, zh-Hans … ; Israel: he +
  en-GB; UK and Germany share en-GB). A locale the listing lacks is another free keyword
  field — the script lists them.

**The limit is 100 characters, in Hebrew too.** Apple's reference says "bytes", but App
Store Connect counts characters: a Hebrew field of 84 characters (155 bytes) was accepted,
approved and is live (verified 2026-10-23, LESSONS.md). A Hebrew field packed to 50
letters wastes half of it.

### 6. Hand over the terms the visible copy should carry

**This skill drafts no visible copy.** It gives `store-metadata-writer` a list: for each
visible field, per locale, the terms it should carry and why.

| Field | What to hand over |
|---|---|
| Promotional text | the core terms a buyer should see first. It does not affect ranking and can change at any time, so the reason is conversion, never rank |
| The description's first sentence | the one or two core terms that say what the app is, in the words the study found people type |
| Screenshot captions | one core term per caption, matched to the screen that shows it |

Beside each term: its band and scores from the study, and the reason it belongs in that
field — the name and subtitle do not carry it, it is the phrase searchers use for this
job, it is what the screen shows. `store-metadata-writer` writes the sentences of the text fields and decides their
wording; the caption terms it passes on, in its brief, to `appstore-media`, which writes
the captions; a term that cannot be said truthfully
or naturally is left out there, and that is its call.

The keyword field decided in step 5 goes to `app-store-metadata`; a proposed name or
subtitle goes to `app-identity`, which decides it with the owner and records it in the
README
— **this skill writes no metadata file**, and the owner approves every field before it is
written.

### 7. Record the experiment — before the version ships

```bash
python3 $D/track.py <aso> --force                       # the baseline
python3 $D/review.py record <aso> --cc il --locale he --field keywords --version 1.3 \
        --before "<old>" --after "<new>" --targets "a,b,c" --hypothesis "…"
```

**One change per field per cycle**, or no result can be attributed.

### 8. Track and review

`track.py <aso>` takes a weekly rank snapshot (the hub's stats collector can run it).
`review.py due <aso>` lists experiments past their 28 days; `review.py review <aso>
--apply` gives each target term a verdict — **keep** (top 10, or up into the top 30),
**watch**, **replace** (not in the top 100 after a cycle), or a **conversion** note
(seen more in search, page not visited more: screenshots or a custom product page, not
keywords) — and writes them into the study, where the next `score.py` reads them.

**Feedback has two levels.** An outcome about one app is **data** — it stays in that
app's study and experiments. An outcome that would change how every app is scored (the
proxy over-rates two-letter Hebrew prefixes; a band size is wrong) is a **lesson** —
a dated line in [LESSONS.md](LESSONS.md), and if it moves a number, a change to
`calibration.json` with the same date. The owner's corrections ("that word is wrong for
us") go into the app's `rejected`; if it generalises, a LESSONS line too.

### Analytics: one owner step

The search-impressions half of the feedback exists only after the app's analytics report
is requested, and accumulates from that day on:

```bash
python3 $D/asc_analytics.py status  --app-id <id> [--key-json …]
python3 $D/asc_analytics.py request --app-id <id> [--key-json …]   # ask the owner first
```

`request` is a write to the owner's App Store Connect account (the first one needs an
Admin key). Ask before running it; until then the reviews run on ranks alone and say so.

## Report

Said in the conversation, in the user's language, at the end of a study and after each review;
the same entry is appended to `<slug>/content-log.md` in the hub, or `CONTENT-LOG.md` at
the repo root when there is no hub.

- **Read** — the profile or README with its commit; the current name, subtitle and keyword
  field per locale; the storefronts and platform; and where popularity came from ("Apple Ads
  for 6 terms, autocomplete for the rest" — iOS autocomplete, for a Mac app).
- **Wrote** — `<aso>/keywords.json`, the rank snapshot and the experiment record; a
  `LESSONS.md` line or a `calibration.json` change, if there was one. No metadata file,
  and no visible copy.
- **Decided** — the name, subtitle and keyword field proposed per locale, with character
  counts; the terms handed to `store-metadata-writer` for each visible field (promotional
  text, the description's first sentence, screenshot captions), with the reason for each —
  terms, not sentences; each term dropped and why (relevance under 6, a trademark, the owner's "never",
  repeats the name, did not fit); the one change per field this cycle and its hypothesis.
- **Sources** — each kept term ← its row in the study: the relevance reason, and popularity,
  difficulty and rank with the source of each. A term with no signal is listed as such.
- **Open** — fields the owner has not approved; strong terms no name or subtitle carries; an
  indexed locale the listing lacks; the analytics request not made; the day the review is due.

## Boundaries

- **It owns the keyword strategy and the 100-character field, not the files.**
  `app-store-metadata` writes what this skill decides.
- **It drafts no visible copy** — no promotional text, no description sentence, no
  caption. It names the terms each of those should carry and why;
  `store-metadata-writer` writes them, from the profile.
- **It does not rename the app.** The name is `app-identity`'s; this skill optimises
  within it and says when the name is what holds ranking back.
- **Google Play and the Microsoft Store are out of scope**, and not by omission: Play has
  no keywords field, and the Microsoft Store's seven terms are whole phrases with no
  byte budget to pack. Both are written by `store-metadata-writer`, which may use this
  skill's research as its list of the words people type.
- **It does not buy data.** If the free stack falls short for a market, say which paid
  source would fill it (the guide lists them) and let the owner decide.
- **It changes nothing on an account without asking** — the one write it can make is the
  analytics request, and that waits for the owner.

## Reference files

- [references/aso-guide.md](references/aso-guide.md) — how App Store search indexes and
  ranks, which rules are Apple's and which are practitioners', cross-localization, and
  the data sources with what each was measured to give.
- [LESSONS.md](LESSONS.md) — what running the method taught; dated.
- [calibration.json](calibration.json) — every weight and threshold the scripts use.
- [scripts/hints.py](scripts/hints.py) · [scripts/serp.py](scripts/serp.py) ·
  [scripts/apple_ads.py](scripts/apple_ads.py) · [scripts/score.py](scripts/score.py) ·
  [scripts/allocate.py](scripts/allocate.py) · [scripts/track.py](scripts/track.py) ·
  [scripts/review.py](scripts/review.py) · [scripts/asc_analytics.py](scripts/asc_analytics.py)
  — each prints its usage with `--help`.
