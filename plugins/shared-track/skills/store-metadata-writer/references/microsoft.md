# Microsoft Store — what the listing accepts and shows

One of three store rule files; their shared structure and how to maintain them is in
[stores.md](stores.md). The submission itself — Partner Center's pages, the listing CSV,
the package — is `microsoft-store-ship`'s (windows-track), whose `partner-center.md`
reference holds the mechanics. This file says what each field is for.

## 1. Fields

Paths are under `<slug>/store/microsoft/<locale>/` in the hub.

| Field | File | Limit | Required | Read by search |
|---|---|---|---|---|
| Product name | reserved in Partner Center | the reserved name | yes | not stated by Microsoft |
| Short title | — (optional field) | 50 characters | no | no |
| Short description | `short_description.txt` | 1,000 characters; only the first 270 show in some views | no, but see below | not stated |
| Description | `description.txt` | 10,000 characters, plain text; no HTML, code or URLs | yes | yes, as Microsoft describes it |
| Product features | `features.txt`, one per line | up to 20, of 200 characters each | no | not stated |
| Keywords | `keywords.txt`, one per line | 7 terms (policy); 40 characters each and 21 words in all (not read on the page) | no | yes |
| What's new in this version | `release_notes.txt` | 1,500 characters; empty on a first submission | no | no |
| Screenshot caption | `captions.txt`, one per line, in the screenshots' order | 200 characters each | no | not stated |
| Add-on: product name | `addons/<product-id>/name.txt` | 100 characters | yes, for each add-on | not stated |
| Add-on: description | `addons/<product-id>/description.txt` | 200 characters | yes, for each add-on | not stated |

The limits were read on Microsoft's page for packaged (MSIX) apps, except the keyword
lengths: the seven-term cap is in the Store policy, while 40 characters and 21 words came
from a search summary and from this factory's own Partner Center notes. The form in
Partner Center is the authority.

**When the short description is empty, the store uses the first paragraph of the
description, up to 500 characters, in its place.** So either write a short description
with different text — Microsoft recommends that, so the page does not repeat itself — or
make the description's first paragraph able to stand there alone.

The name is reserved in Partner Center and decided by `app-identity`. It is never written
here.

## 2. What a visitor sees first

The icon, the name, the rating and the screenshots, then the top of the description. The
short description is shown in some places and cut at 270 characters there (documented),
and the product features are set by the store as a bulleted list of their own.

So the one thing from the brief is carried by the first 270 characters of the short
description and by the first sentence of the description, and the feature list does the
work that a list inside the description does in the other two stores.

## 3. How to write each field

- **Short description** — the first 270 characters are a complete statement of what the
  app does; anything after them is extra, and usually there is nothing after them.
- **Description, first sentence** — what the app does and what sets it apart, complete
  alone.
- **Description, the rest** — who it is for, how it is used, what it needs, what it does
  not do. The room is 10,000 characters, and a page is not better for using it: write
  what a person deciding needs, and stop.
- **Product features** — one capability per line, as a whole phrase a visitor can read
  without the description: "Plays files from a media server on the home network", not
  "Media server". Do not repeat the same list inside the description.
- **Keywords** — seven terms a person would type to find this app. Each is about the app;
  none is a price word or another product's name.
- **The name** carries no marketing or descriptive text and no added keywords (policy
  10.1.1). A "Name: what it does" title, common on the App Store, is not for this store.
- **What's new** — what changed for the user in this version; empty on a first
  submission.
- **Differences from the other stores** — a feature the Store build leaves out (an
  updater, a licence window, a second distribution) is not described here. Write from
  what this build does.

**Screenshot captions.** Microsoft asks that nothing be added to a screenshot itself —
no logo, no marketing message — so what a framed screenshot says in the other two stores
is said here in the caption field. One line per screenshot, in the order
`microsoft-store-media` recorded in its `shots.md`: the action the picture shows and
its result, as a whole sentence. No price, and nothing the picture does not show.

**An add-on** (what the other stores call an in-app purchase) has a listing of its own,
per language: a name and a description, shown where the customer is offered it. The name
says what is bought in the app's own words for it (*Pro*, *Lifetime licence*); the
description says what it unlocks, in one sentence, and whether it is paid once or
renews. An optional 300 × 300 PNG icon is `microsoft-store-media`'s.

## 4. Search

- **Keywords in the description count.** Microsoft's own guidance for the description
  says to use keywords naturally to improve discoverability in Store search results. This
  is the one store of the three that says its search reads the long text.
- **Keyword field** (policy 10.1.3): at most seven unique terms or phrases, relevant to
  the product, no pricing terms, no other product's title unless we publish it too.
- **The metadata as a whole** — title, description, screenshots, search terms, category —
  must reflect the product's source, functionality and features accurately (10.1).

Microsoft does not publish how the fields are weighed against each other.

## 5. What gets a listing rejected

From Microsoft Store Policies, version 7.20 (effective 2026-10-22), read on the page.

- **Metadata that does not describe the product accurately**: its functions, features,
  user experience and **any important limitation**, required input devices included
  (10.1.1). A limit the listing leaves out is a finding here, not a style choice.
- **Misleading customers** about features, functionality, or the relation to another
  product (10.1.1).
- **A name that is not unique, or that holds marketing or descriptive text or added
  keywords** (10.1.1).
- **A name, images or other metadata the same as another product's**, unless we publish
  that product (10.1.1).
- **Keywords** beyond seven, irrelevant, holding a pricing term, or holding another
  product's title (10.1.3).
- **Metadata that is not distinct and informative** (10.1.4).
- **Content we have no right to use** in the product or its metadata (11.2).

Not a policy but Microsoft's guidance for the description: explain clearly any free
trial, subscription, in-app purchase or add-on that affects what the app does; and put no
HTML, code or URL in the description — links go in their own fields.

No rule was found that forbids naming other platforms in the description. That is not a
licence to promote them: say where else the app runs only when it helps this reader.

## 6. This store only

- **A feature list is a field**, shown as bullets by the store.
- **Keywords are whole terms, counted by words** (21 in all), not a string of bytes.
- **The listing is filled through a CSV** (export, fill, import) or by hand per language;
  `microsoft-store-ship` does it.
- **Two texts no customer reads**: why the app needs `runFullTrust`, and how the testers
  should test it. They are written for certification and belong to `microsoft-store-ship`.
- **System requirements** are a field of their own (11 items of 200 characters), so they
  need not be spent in the description.
- **Locale folders follow Partner Center's language codes** (`en-US`, `he`, `pt-BR`…).
  A listing is recommended for each language the package supports, and may also be added
  for a language the package does not.

## 7. Not established

- How search weighs one field against another.
- Whether the short description appears in search results.
- Any figure for how wording changes installs in this store.

## 8. Sources, and when they were read

**Opened and read on 2026-12-27:**

- Add and edit Store listing info for MSIX app —
  learn.microsoft.com/en-us/windows/apps/publish/publish-your-app/msix/add-and-edit-store-listing-info
- Microsoft Store Policies, version 7.20, published 2026-09-15, effective 2026-10-22 —
  learn.microsoft.com/en-us/windows/apps/publish/store-policies (sections 10.1, 10.8.1,
  11.2).

- [App screenshots, images, and trailers for MSIX apps](https://learn.microsoft.com/en-us/windows/apps/publish/publish-your-app/msix/screenshots-and-images) — the caption limit; read 2026-12-27.
- [Create add-on store listings](https://learn.microsoft.com/en-us/windows/apps/publish/publish-your-app/add-on/create-app-store-listing) — the add-on's name and description limits; read 2026-12-27.

**Not read on the page:** the keyword lengths (40 characters, 21 words in all).
