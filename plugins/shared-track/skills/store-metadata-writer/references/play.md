# Google Play — what the listing accepts and shows

One of three store rule files; their shared structure and how to maintain them is in
[stores.md](stores.md). Files and validation are `play-store-metadata`'s. This file says
what each field is for.

## 1. Fields

Paths are under `<slug>/store/play/` in the hub.

| Field | File | Limit | Required | Read by search |
|---|---|---|---|---|
| Title | `metadata/<locale>/title.txt` | 30 characters | yes | not stated by Google |
| Short description | `metadata/<locale>/short_description.txt` | 80 characters | yes | not stated; it is shown in search results |
| Full description | `metadata/<locale>/full_description.txt` | 4,000 characters | yes | not stated by Google |
| Release notes | `changelogs/<versionCode>/<locale>.txt` | 500 characters | no | no |
| In-app product name | `iap/…` | 55 characters | per product | no |
| In-app product description | `iap/…` | 200 characters | per product | no |

The title, short description and full description limits were read on Google's pages.
The release-notes and in-app product limits were not (see section 8).

The title and the short description are decided by `app-identity` and read from the app's
README. They are never written here.

## 2. What a visitor sees first

On the listing page: the icon, the title, the developer's name, the rating, the
screenshots, and the **short description**. The full description opens only when the
visitor asks for it. Google says the short description appears in places like search
results, and that users may read only the first few sentences of a description.

So the one thing from the brief is carried by the short description, in 80 characters,
and the full description is read by someone who chose to read more.

## 3. How to write each field

- **Short description** — one sentence: what the app does, in the reader's words. It is
  the only text most visitors read. Google asks that it not be repeated in the full
  description, so the full description opens with a different sentence.
- **Full description, first sentence** — the same promise with its distinction, complete
  alone.
- **Full description, the rest** — natural prose and plain lists, under headings that
  name their content. There is no hidden keyword field in this store, so the terms a
  person would search for appear where a sentence truly needs them, each said once or
  twice in the course of describing the app. A sentence written to hold a term is cut.
- **Release notes** — 500 characters. Written first, as the short version; Apple's longer
  notes are expanded from it, never the other way round.
- **In-app product** — the name is what shows in the purchase sheet; keep it near 25
  characters though 55 are allowed. The description says what the purchase unlocks.

## 4. Search

Google does not publish how search uses each field. What it documents:

- The title and the description must describe what the app does, accurately.
- Descriptions are natural prose. Lists of search terms, repeated terms and irrelevant
  terms are not allowed in the title, the short description or the full description, and
  can lead to suspension.
- Play Console can build a custom store listing for people who arrive from a given
  search term (up to 50 listings).

So the rule here is the documented one: say what the app does in the words its users
use. A density target is not a rule (see section 7).

## 5. What gets a listing rejected

From the Metadata policy and Google's "Best practices for your store listing", both read
on the page.

- **In the title, the icon and the developer name** (policy): emoji, emoticons, repeated
  special characters; ALL CAPS unless it is the brand's name; anything that indicates
  store performance or ranking, a price or a promotion, or a relation to a Google Play
  programme. The title is 30 characters at most.
- **In the short description** (best practices): no promotional offer — "free" and
  "discount" are the examples given — and no claim about store performance ("#1",
  "Best").
- **Anywhere in the listing, images included** (best practices): text that indicates
  performance or ranking ("App of the year", "#1", "Popular", award icons), and a price
  or promotion ("10% off", "free for a limited time only").
- **Lists of keywords, and repeated keywords**, in a description. Google asks for
  everyday language.
- **A comparison with another app or game**, and any misleading or irrelevant reference
  to another app, product or person (best practices). The site may compare; this listing
  may not.
- **A testimonial with no attribution** in the description (policy).
- **A description that is misleading, non-descriptive, irrelevant or excessive** (policy).

## 6. This store only

- **No hidden keyword field.** Every term a search could match is in text a person reads.
- **The whole listing can be changed without a new build.**
- **Store listing experiments test text too** — the short and full description — unlike
  the App Store. For a small app the traffic rarely decides anything: a change must be
  large to be seen, so make one clear change at a time and say so in the report.
- **The Data safety form** is filled on the website; it is not listing text, and what it
  declares must match the privacy page.
- **Hebrew is `iw-IL`** here (the App Store uses `he`).
- **Release notes are grouped by build**: one folder per `versionCode`.

## 7. Not established

- That the full description is read by search, and in what weight against the title.
  Tool vendors say so; Google does not.
- Any figure for "keyword density" (1%, 2.5%, "under 3%").
- Any figure for how much a caption or a short description changes installs.

## 8. Sources, and when they were read

**Opened and read on 2026-12-27:**

- Metadata policy — support.google.com/googleplay/android-developer/answer/9898842
- Best practices for your store listing —
  support.google.com/googleplay/android-developer/answer/13393723

**Not read on a Google page:**

- Release notes, 500 characters; in-app product name 55 and description 200. These are
  the values the factory's Play skills already validate against; the counter in Play
  Console is the authority.
- Custom store listings — support.google.com/googleplay/android-developer/answer/9867158
  (from a search result).
