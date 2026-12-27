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
| Short description | `short_description.txt` | 1,000 characters; only the first 270 show in some views | no | not stated |
| Description | `description.txt` | 10,000 characters, plain text | yes | not stated |
| Product features | `features.txt`, one per line | up to 20, of 200 characters each | no | not stated |
| Keywords | `keywords.txt`, one per line | 7 terms, 40 characters each, 21 words in all | no | yes |
| What's new in this version | `release_notes.txt` | 1,500 characters; empty on a first submission | no | no |

Limits are documented on Microsoft's page for packaged (MSIX) apps. The page for
unpackaged (MSI/EXE) apps gives 30 characters for a keyword; the form in Partner Center is
the authority.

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
- **What's new** — what changed for the user in this version; empty on a first
  submission.
- **Differences from the other stores** — a feature the Store build leaves out (an
  updater, a licence window, a second distribution) is not described here. Write from
  what this build does.

## 4. Search

Documented in Microsoft Store Policies, section 10.1:

- The product and its metadata, keywords included, must reflect what the product is and
  does.
- Keywords: at most seven unique terms, each relevant to the product; no pricing terms;
  no other product's title unless we publish that product too.

Microsoft does not publish how search weighs the name, the description or the features.

## 5. What gets a listing rejected

- **Metadata that misleads** about what the product does, its limits, or its relation to
  another product (10.1.1).
- **Another product's name or images** in the listing, unless we publish it (10.1.1).
- **Keywords** that are irrelevant, more than seven, pricing terms, or another product's
  title (10.1.3).
- **A dependency that is not stated**: when the app needs other software or an account to
  be useful, the description says so at its start.
- **A purchase that is not disclosed**: what is paid, and what happens when a trial ends,
  is stated where the visitor reads it.

The last two come from a second-hand reading of policies 10.1 and 10.8 and were not
checked against the policy text; read it before relying on them.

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
- **Locale folders follow Partner Center's language codes** for the package's languages
  (`en-US`, `he`, `pt-BR`…); the listing has a column only for a language the package
  declares.

## 7. Not established

- How search weighs any field other than the keywords.
- Whether the short description appears in search results.
- Any figure for how wording changes installs in this store.

## 8. Sources, and when they were read

Read 2026-12-27, from search results; the pages themselves were not opened, so check a
limit against the Partner Center form before relying on it.

- Add and edit Store listing info for MSIX app —
  learn.microsoft.com/en-us/windows/apps/publish/publish-your-app/msix/add-and-edit-store-listing-info
- Microsoft Store Policies, section 10.1 —
  learn.microsoft.com/en-us/windows/apps/publish/store-policies
- Change history for the Store policies —
  learn.microsoft.com/en-us/windows/apps/publish/store-policies-change-history
