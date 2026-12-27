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
| Keywords | `metadata/<locale>/keywords.txt` | 100 **bytes**, comma-separated, no spaces after commas | no | yes |
| Promotional text | `metadata/<locale>/promotional_text.txt` | 170 characters | no | no |
| Description | `metadata/<locale>/description.txt` | 4,000 characters, plain text | yes | no |
| What's New | `release-notes/<version>/<locale>.txt` | 4,000 characters | from the second version | no |
| In-app purchase name | `iap/<product-id>/<locale>/display_name.txt` | 2–30 characters | per purchase | yes, when promoted |
| In-app purchase description | `iap/<product-id>/<locale>/description.txt` | 45 characters | per purchase | no |

All documented. Two notes:

- **Keywords are counted in bytes.** A Hebrew, Arabic or Cyrillic letter is two bytes and
  a Chinese or Japanese character three, so a non-Latin locale holds roughly half or a
  third as many letters.
- **Apple's pages disagree on the in-app purchase limits**: the App Store Connect
  reference says 30 and 45, the product-page guide says 35 and 55. Write to 30 and 45;
  the counter in App Store Connect is the authority.

The name and the subtitle are decided by `app-identity` and read from the app's README.
They are never written here.

## 2. What a visitor sees first

- **In a search result:** the icon, the name, the subtitle, and the first screenshots
  (documented: name, icon and subtitle are what search shows).
- **On the page, before "more":** the promotional text when there is one, then the first
  lines of the description. How many lines depends on the device; write the first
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

- Search reads the name, the subtitle and the keyword field. The app is also found by its
  name and the developer's name, so neither is repeated in the keywords.
- Apple asks that keywords not be added to the description to improve search results.
- A custom product page may carry its own keywords, taken from the app's keyword field.

Choosing the terms is `aso-keywords`'s work. It sends terms; the wording of every visible
field is written here, and a term that cannot be said truthfully and naturally is left
out and named in the report.

## 5. What gets a listing rejected

- **A price, anywhere in the metadata.** "Free", "50% off" and a number all count
  (guideline 2.3.7, as quoted to developers in rejections). The description may say
  "one-time purchase, not a subscription" without a figure.
- **Another platform's name, icon or imagery** — Android, Google Play, Windows, another
  store — in the description, promotional text, What's New, previews or screenshots
  (guideline 2.3.10).
- **Another app's or company's name** in the keywords, or a trademark that is not ours.
- **Claims that cannot be shown** — "the best", "#1", "the fastest" — and a name padded
  with descriptions that are not the name.
- **Screenshots and previews must suit a 4+ rating**, whatever the app's own rating.

The exact wording of 2.3.7 was not retrieved when this file was written; read the live
guideline before quoting it in a reply to App Review.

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

Read 2026-12-27, from search results; the pages themselves were not opened, so check a
limit against App Store Connect before relying on it.

- App Store Connect Help: app information, platform version information, in-app purchase
  information — developer.apple.com/help/app-store-connect/reference/
- Creating your product page — developer.apple.com/app-store/product-page/
- Product Page Optimization — developer.apple.com/app-store/product-page-optimization/
- App Review Guidelines, section 2.3 — developer.apple.com/app-store/review/guidelines/
- Observed: twelve listings of established independent apps, United States store,
  2026-12-27 — a newer app names its category after its name, and no word of the name is
  repeated in the subtitle.
