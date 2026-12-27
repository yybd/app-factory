# App Store — what the listing accepts and shows

One of three store rule files; their shared structure and how to maintain them is in
[stores.md](stores.md). Files and validation are `app-store-metadata`'s; the keyword
field's contents are `aso-keywords`'s. This file says what each field is for.

## 1. Fields

Paths are under `<slug>/store/apple/` in the hub.

| Field | File | Limit | Required | Read by search |
|---|---|---|---|---|
| Name | `metadata/<locale>/name.txt` | 2–30 characters | yes | yes |
| Subtitle | `metadata/<locale>/subtitle.txt` | 30 characters | no | yes |
| Keywords | `metadata/<locale>/keywords.txt` | 100 characters as the form counts them (the page says bytes); each keyword longer than two characters | yes | yes |
| Promotional text | `metadata/<locale>/promotional_text.txt` | 170 characters | no | no |
| Description | `metadata/<locale>/description.txt` | 4,000 characters, plain text, no HTML | yes | not by the store's search; by web search engines |
| What's New | `release-notes/<version>/<locale>.txt` | 4,000 characters | from the second version | no |
| In-app purchase name | `iap/<product-id>/<locale>/display_name.txt` | 2–30 characters | per purchase | yes, when promoted |
| In-app purchase description | `iap/<product-id>/<locale>/description.txt` | 45 characters | per purchase | no |

All documented. Two notes:

- **Keywords: Apple's page says 100 bytes; App Store Connect counts 100 characters.**
  Observed: a Hebrew field of 84 characters (155 bytes) was accepted, and live fields in
  Japanese, Russian, Chinese and Arabic hold 94 to 99 characters at 158 to 231 bytes. So
  a non-Latin locale has the same room as English. This is the case the maintenance rule
  is for: the store's form is the authority, not its page.
- **In-app purchase limits are 30 and 45** on the App Store Connect reference page, read
  directly. Another Apple page was reported to give 35 and 55; it was not opened. Write to
  30 and 45.
- **The description is what web search engines show** for the app's page (Apple says so),
  so its first sentence is also the line a person sees in Google.

The name and the subtitle are decided by `app-identity` and read from the app's README.
They are never written here.

## 2. What a visitor sees first

- **In a search result:** the icon, the name, the subtitle, and the first screenshots
  (documented: name, icon and subtitle are what search shows).
- **On the page, before "more":** the promotional text when there is one — Apple places
  it above the description — then the first lines of the description. How many lines depends on the device; write the first
  sentence so that it is enough alone.

So the one thing from the brief is carried by the subtitle and by the first sentence of
the description, and the promotional text is the place for what is new or timely.

## 3. How to write each field

- **Subtitle** — what the app is or does, in words that are not already in the name.
  Each word is read by search once; a word in both fields is spent twice.
- **Promotional text** — one or two plain sentences: what the app does and for whom, or
  what this version brought. It can change without a new version, so it is where a dated
  message goes, and where nothing permanent should live.
- **Description, first sentence** — what the app does and what sets it apart, complete
  without the lines after it. No mood scene, no run of fragments, no negation.
- **Description, the rest** — written for a person who tapped "more" and is now deciding.
  Search does not read it, so no term is placed here for search's sake. Short paragraphs
  under plain headings that name their content; a list where the content is a list.
- **What's New** — what changed for the user, the most useful change first. Not "bug
  fixes and improvements", and no class or API names.
- **In-app purchase name** — what the buyer gets, in the app's own term for it. The
  description says what it unlocks, in 45 characters: it is written for the field, never
  copied from the `.storekit` file.

## 4. Search

Documented by Apple, and nothing beyond it is a rule:

- The app is searchable by its name and the company's name, so neither is repeated in the
  keyword field; names of other apps or companies are not allowed there. (Read on the
  page.)
- Search also reads the subtitle. (From a search result of Apple's product-page guide;
  not opened.)
- Apple asks that keywords not be added to the description to improve search results.
- A custom product page may carry its own keywords, taken from the app's keyword field.

Choosing the terms is `aso-keywords`'s work. It sends terms; the wording of every visible
field is written here, and a term that cannot be said truthfully and naturally is left
out and named in the report.

## 5. What gets a listing rejected

From the App Review Guidelines, section 2.3, read on the page itself (last updated
2026-10-16). The guideline number is given so a reply to App Review can cite it.

- **A price in the name, the subtitle, the screenshots or the previews** (2.3.7). These
  four are named; the description is not. Separately, no metadata may be packed with
  pricing information to game search (2.3.7), and promoting a false price is grounds for
  removal (2.3.1). In rejections Apple has treated "free" as a price reference.
  **House rule (owner's decision, 2026-12-27): nothing about how the app is sold goes
  on a screenshot or a preview** — no figure, and no "one-time purchase", "no
  subscription" or "free" either. Apple's text bars pricing there without saying where
  a phrase with no figure falls, and we do not test it.
  The description may therefore say how the app is sold, and it is the place that does. This skill still writes no
  figure there, for a different reason: storefront prices differ and a number goes stale.
- **The subtitle** may not refer to other apps or make a claim that cannot be verified
  (2.3.7) — so no "the best", "#1", "the fastest".
- **Trademarked terms, popular app names and irrelevant phrases** packed into any
  metadata (2.3.7). Apple may change keywords it finds inappropriate.
- **Names, icons or imagery of other mobile platforms, or of alternative app
  marketplaces**, in the app or its metadata, unless there is approved interactive
  functionality (2.3.10). The rule says *mobile* platforms; a desktop system is not named
  by it. The same guideline asks that metadata be about the app itself, with nothing
  irrelevant.
- **A paid item shown without saying it is paid**: when the app has in-app purchases, the
  description, screenshots and previews must make clear which featured items need one
  (2.3.2).
- **What's New that does not say what changed**: significant changes must be listed; a
  generic line is accepted only for bug fixes, security updates and performance
  improvements (2.3.12).
- **Screenshots that do not show the app in use** — title art, a login page or a splash
  screen alone (2.3.3). Text and image overlays are allowed.
- **Icons, screenshots and previews that do not suit a 4+ rating**, whatever the app's
  own rating; and "For Kids" or "For Children" outside the Kids Category (2.3.8).
- **A real person's data in a screenshot**: show fictional account information (2.3.9).
- **Metadata that does not reflect the app's core experience**, or is not kept up to date
  with new versions (2.3, opening).

## 6. This store only

- **Promotional text** is the only field that changes without review of a new version.
- **Custom product pages** (up to 70) and **in-app events** exist; a small app uses one
  when it has a real second audience or a real dated event, and not otherwise.
- **Product Page Optimization tests the icon, screenshots and previews only.** No text
  field can be tested, so a claim that one wording "converts better" has no test behind
  it here.
- **One listing serves iPhone, iPad and Mac** in a universal purchase. A sentence true on
  one platform only is written as a `<field>.<platform>.txt` override, not as a caveat.
- **Hebrew is `he`** here (Google Play uses `iw-IL`).

## 7. Not established

- That text inside screenshots is read by search.
- That putting English terms in another locale's keyword field (Spanish for Mexico, in
  the United States) is safe. It is reported to work, and it spends that locale's real
  search on it.
- Any figure for how much a caption, a subtitle or a first line changes installs.
- That What's New affects ranking.

## 8. Sources, and when they were read

**Opened and read on 2026-12-27:**

- App Store Connect Help → Reference → Platform version information (promotional text,
  description, keywords, What's New).
- App Store Connect Help → Reference → App and compliance information (name, subtitle).
- App Store Connect Help → Reference → In-App Purchase information (display name,
  description).
- App Review Guidelines, section 2.3 — developer.apple.com/app-store/review/guidelines/ —
  the page says it was last updated 2026-10-16.

**From search results only, not opened:**

- Creating your product page — developer.apple.com/app-store/product-page/ (that search
  reads the subtitle; that keywords should not be added to the description).
- Product Page Optimization — developer.apple.com/app-store/product-page-optimization/

**Observed:** twelve listings of established independent apps, United States store,
2026-12-27 — a newer app names its category after its name, and no word of the name is
repeated in the subtitle.
