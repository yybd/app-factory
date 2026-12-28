*English · [עברית](hub.he.md)*

# The hub contract

**What the hub is.** One repository holding the *data* of every app you ship — its
profile, its store listings in every language, its media, its prices. Not code, and not a
website: the things the shipping skills read from and write to.

**Why it exists as a separate repo.** The same facts are needed in several places at once
— an app's description belongs in the App Store, in Google Play, and on its web page — and
each of those lives in a different repo with a different release rhythm. Keeping the facts
in any one of them makes the other two copies. Keeping them in the hub makes all three
derived.

**Why this document exists.** **Most of the skills can read `$APP_HUB`, and all but the few named under
*Without a hub* below work without it.** A hub is what makes several apps share one source of truth; with one app
it is overhead, and the skills detect its absence rather than assuming it.

For those who want one, the structure they rely on existed only as a convention among
them — dozens of references to `DATA.md` and not one page saying what it must contain.
This is that page.

> `python3 factory/init_hub.py --create` builds the skeleton described here.
> `python3 factory/init_hub.py` reports what is present and what is missing.

---

## The shape

```
<hub>/
├── DATA.md                    studio-wide facts every app shares
├── PRODUCT.md                 which app is in which voice family; a card of your own
├── prices.json                every app's price, in one file          [price-sync]
├── scripts/
│   └── verify_prices.py       asks the stores whether they still agree  [optional]
└── <slug>/                    one directory per app
    ├── profile.md             THE source of truth for all copy
    ├── profile.<lang>.md      a read-only translation for the owner   [app-profile]
    ├── README.md              where the release STANDS, per route — blockers, gaps,
    │                          open decisions. Volatile, and written by `release-app`.
    ├── store/
    │   ├── brief.md                         what the listings lead with — approved by the owner
    │   ├── review.<lang>.md                 a reading copy for the owner; never sent
    │   ├── apple/
    │   │   ├── metadata/<locale>/           name, subtitle, description, keywords…
    │   │   ├── metadata/review_information/ contact details, demo credentials
    │   │   ├── release-notes/<version>/<locale>.txt   "What's New", per version
    │   │   └── iap/<product-id>/            per-locale display name, description, price
    │   ├── play/
    │   │   ├── metadata/<locale>/           title, short and full description
    │   │   ├── changelogs/<versionCode>/<locale>.txt
    │   │   └── iap/<product-id>/
    │   ├── microsoft/<locale>/              description, short description, features,
    │   │                                    keywords, release notes, captions — one .txt
    │   │                                    each; addons/<product-id>/ for an add-on
    │   └── direct/release-notes/<version>/<locale>.txt   the update window of a direct download
    ├── media/
    │   ├── apple/<App>/<locale>/{screenshots,app-preview,iap,raw}/
    │   ├── play/<locale>/images/phoneScreenshots/   (+ icon-512.png)
    │   ├── microsoft/<locale>/desktop/              (+ tile-300.png, shots.md)
    │   └── social/                          share images, 1280×640      [announce]
    └── campaigns/<campaign>/  the posts that announced it, and what went live [announce]

<hub>/<area>/                  projects that are not apps — a tool, a library  [optional]
├── <project>/                 the same campaigns/ and media/social/, nothing else required
└── campaigns/<campaign>/      a campaign about more than one project
```

**`<slug>` is the app's name in the hub**, and the same slug is used by the site (in a
privacy-policy path) and by the registry (`hub_slug`). One name across three places is
what lets a skill move between them without being told.

---

## `DATA.md` — the studio's shared facts

Read by **35 references across the skills**, more than any other file here. It holds what
every app shares, so that no skill has to ask you or invent it.

| Key | Who reads it | What breaks without it |
|---|---|---|
| **Contact** — name, email, phone | `app-store-metadata`, `store-metadata-writer` | the App Store review-information block cannot be filled; submission is rejected |
| **Copyright** — e.g. `2026 <Studio Name>` | `app-store-metadata` | `copyright.txt` is missing from the listing |
| **Default URLs** — marketing / support / privacy, with `{app-slug}` substituted | `app-profile`, `store-metadata-writer` | every app is asked for its URLs by hand, and they drift apart |
| **Support mail** — a `### support mail` section: the one support address, the subject formats (`<App> <version> — Support` from an app, `<App> — <topic> (web)` from a page, URL-encoded), and a per-app table of support URLs (the app's page + `#contact`) | `app-store-review-compliance`, `app-store-metadata`, `play-store-metadata`, `play-store-deliver`, `store-metadata-writer`, `app-profile`, `web-seo` | each surface picks its own address and none says which app a message is about; the App Store support URL falls back to the studio home, and the Play contact email is never set. Without the section the skills use the Contact email and warn |
| **App Store Connect API key** — issuer id, key id, and the **path** to the `.p8` | `app-store-deliver`, `ship-apple-app` | nothing can be uploaded to App Store Connect |
| **Play service account** — the path to its JSON | `play-store-deliver`, `play-store-ship` | nothing can be uploaded to Google Play |
| **`conversational language`** *(optional)* | every skill | nothing breaks — without it, skills answer in the language you write in |

> **The keys themselves are never here, and never in any repo.** `DATA.md` holds
> **identifiers and paths**; the secret files live under `$KEYS_ROOT`, which is not a git
> directory. See [`factory/init_keys.py`](../../factory/init_keys.py).

---

## `PRODUCT.md` — which voice each app speaks in

How a kind of product sounds is not written here. It is a card in the factory —
`writing-style`'s `voice-families.md` reference, five families — and how a sentence is
built is that skill's `human-voice.md`. `PRODUCT.md` holds what is yours: the table of
which app is in which family, examples in your own words, and a card for a kind of
product only you have. Each app's profile names its family in its header
(`- **Voice family:** <key>`); `app-profile` asks you before it writes one.

A site repo may carry its own `PRODUCT.md` that **inherits** from this one and overrides
only site-specific presentation. If you have no website, this file alone is enough.

**Without it** the skills still work — they simply have no shared voice to hold to, and
each piece of copy sounds like whoever wrote it.

---

## `<slug>/profile.md` — the source of truth for all copy

**The single most important file in the hub**, and the only one whose absence stops work
rather than degrading it: no store copy is written before the profile exists, and no skill
invents what is not in it.

Written by `app-profile`, which reads the app's source and interviews you. Read by the
three writers — `ui-strings`, `page-copy`, `store-metadata-writer` — and by
`translate-copy`, `copy-review`, `aso-keywords` and `appstore-media` (for screen order
and captions). A site's skill does not read it: it builds from `site/page.md`.

Its sections, as the template defines them: what the app is · positioning · platforms and
distribution · links · key features · advantages · market context · target users · voice
notes · a reusable "derived copy" block.

**Without it:** every copy skill stops and asks for it. That is deliberate — copy invented
per surface is how an app ends up described three different ways in three places.

---

## `prices.json` — one price, one file

Read and reconciled by `price-sync`, whose whole job is that a price lives in **eight
places** and they drift. This file is the hub's answer to the question "what should it be",
and `$APP_HUB/scripts/verify_prices.py` — if you have it — is the answer to "what is it actually",
asked live of the stores.

**Without it** `price-sync` has nothing to reconcile against, and the other seven places
are simply seven independent opinions.

---

## `campaigns/` — what was announced, and where it went live

Written by `announce`. **One folder per campaign**, named for what and when —
`launch-2026-10`, `v0.7.0`. In it, one draft per channel, named so the checker knows the
channel (`hn-title.txt`, `linkedin-he.md`, `crosspost-<slug>.md`…), and a `README.md` that
says what each file is, where it goes, and when.

**Each draft holds only what is pasted, and owns its state** in one line near its top —
`<!-- Status: draft -->`, `<!-- Status: scheduled 2026-10-22 08:30 -->`,
`<!-- Status: posted 2026-10-20 · <url> -->`, with the channel named in parentheses when
one file goes to several. It is an HTML comment because the channel must not see it; it is
in the file, not the README, because that is what a stats reader counts. A posted draft
that says nothing about being posted is the one that gets posted twice.

**The drafts are copies.** The text that is announced lives at its own canonical page —
the article, the release notes, the profile — and a campaign is regenerated from it when
it changes, never edited into a second version of it.

**`<area>` is the owner's grouping** for projects that are not apps — `3-oss` for open
source, say. A project there carries only what announcing it needs; it has no
`profile.md` and no `store/`, and no store skill looks for them.

---

## From decision 6 — written by the content skills

[Decision 6](../decisions/6-content-flow.md) adds these to `<slug>/`. `translate-copy`
writes the glossary, `privacy-scan` the privacy file, `page-copy` the page, a site's
translator the page's other languages, and every skill on the content path the log.
`media-plan.md` is still planned: no skill writes it.

```
<slug>/
├── glossary.md            one term per language — the app's strings, the stores, the site
├── privacy.md             the app's data practices, from a scan of its code
├── content-log.md         who wrote what, from what, and why
└── site/
    ├── page.md            the full words of the app's page
    ├── page.<lang>.md     the same page in each other language
    └── media-plan.md      which shot proves which claim
```

Articles and reference pages get a home beside the search records, outside any one app's
directory, because they are rarely about one app.

---

## What is required, and what is optional

**Nothing here is required to install the factory.** The mechanics — the registry, the
guards, `close.py`, the checks — know nothing about a hub.

**Four skills do not run without a hub**, and each stops and says so: `app-profile`,
which has nowhere else to write the profile; `store-metadata-writer`, which writes every
store's listing into it; `direct-licensing`, which reads its descriptor there; and `release-app`
on a route's first release, whose state is kept in `<slug>/README.md` and has no other place.

For the **store tracks**, the order in which things start to matter:

| | Needed for |
|---|---|
| `<slug>/profile.md` | any copy work at all — this is the floor |
| `DATA.md` contact + copyright | submitting to the App Store |
| `DATA.md` API key path | uploading to either store |
| `<slug>/store/…` | it is created by the skills; you do not author it by hand |
| `<slug>/media/…` | screenshots — created by `appstore-media` |
| `PRODUCT.md` | a consistent voice across apps |
| `prices.json` | reconciling a price across places |
| `<slug>/campaigns/…` | announcing — created by `announce`; the hub keeps what was posted, with its history |

---

## Two rules that come from measurement, not taste

**The hub is the source of truth; `fastlane/` is derived.** The app repo's `fastlane/`
directory is written **only** by the deliver skills' sync, at deliver time, with
`rsync --delete`. Anything written there by hand disappears on the next run. Text belongs
in the hub; `fastlane/` is how it reaches the store.

**And the store can be ahead of the hub.** Somebody edits a listing in the console, and
from that moment the hub is stale without anything saying so. Both deliver skills therefore
run a mandatory *pull and compare* before uploading: `in sync` continues, `hub adds` is
safe, and a **conflict stops** — you look at it, and back-port into the hub what you want to
keep. "The hub is the SoT" is not a licence to overwrite what somebody wrote somewhere else.
