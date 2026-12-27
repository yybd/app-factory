# The store rule files — what they are, and how to keep them

One writer decides **what is said** about an app: the brief, the terms, the claims. A
store decides **where it goes and how much of it fits**. That second half is three files,
one per store, and nothing else in the factory repeats what they hold.

| File | Store | Listing tree in the hub |
|---|---|---|
| [apple.md](apple.md) | App Store (iOS, iPadOS, macOS) | `<slug>/store/apple/` |
| [play.md](play.md) | Google Play | `<slug>/store/play/` |
| [microsoft.md](microsoft.md) | Microsoft Store | `<slug>/store/microsoft/` |

The writer reads only the files of the stores the app is released in.

## Every file has the same eight sections, in this order

A reader who knows one file knows where to look in the others.

1. **Fields** — every text field: its file in the hub, its limit, whether it is required,
   and whether the store's search reads it.
2. **What a visitor sees first** — what shows in a search result and before "more".
   This decides which field carries the one thing.
3. **How to write each field** — the field's job, in one or two lines each.
4. **Search** — what the store documents about how text is found, and only that.
5. **What gets a listing rejected** — the store's own rules for listing text.
6. **This store only** — what has no counterpart in the other two.
7. **Not established** — claims that circulate without a primary source. They are listed
   so nobody turns one into a rule; a writer does not act on them.
8. **Sources, and when they were read.**

## How sure each line is

Every rule carries one of three marks, and the mark decides how it is used:

- **documented** — the store's own page says it. It is a rule.
- **observed** — seen in real listings on the date given. It is a pattern to weigh, not
  a rule.
- **not established** — said by tool vendors or repeated without a source. It goes in
  section 7 and is never written as a rule, however often it is repeated.

A number on conversion ("captions lift installs by 20%") is *not established* until the
experiment itself has been opened and read.

## How to maintain them

- **A store changed a limit or a rule:** edit that store's file, in the section it
  belongs to, and update the date in section 8. The store's own form or page is the
  authority; when two of the store's pages disagree, write the stricter value and say
  that they disagree.
- **A listing was rejected:** add the rule to section 5 of that store's file, with the
  guideline number and the date. A rejection that was about one app's wording only goes
  in `LESSONS.md` instead.
- **A claim was verified:** move it out of section 7 into the section it belongs to, with
  its source.
- **A new store:** add a file with the same eight sections, a row in the table above, a
  row in the writer's "Stores" table, and its tree under `<slug>/store/` in
  `places.json`. A store nobody has released to yet gets no file.
- **Removing a store:** delete its file, its two rows and its paths in `places.json`.
  Listings already in the hub stay where they are.
- **What does not go here:** how a sentence is built (`writing-style` and its
  `human-voice.md` reference), how each kind of product sounds (`voice-families.md`
  reference), the choice of search terms (`aso-keywords`), the upload (`app-store-deliver`,
  `play-store-deliver`, `microsoft-store-ship`). These files say what a store accepts and
  shows; the others decide the words.
- A change takes effect in a session after the factory is committed and deployed.

## The three stores side by side

For orientation only. The files are the authority; when this table and a file disagree,
the file is right and this table is fixed.

| | App Store | Google Play | Microsoft Store |
|---|---|---|---|
| Name | 30 | 30 | the reserved name, with no descriptive text |
| One line under the name | subtitle 30 | short description 80 | short description, first 270 shown |
| Hidden search field | keywords, 100 characters | none | keywords: 7 terms, 21 words |
| Long text | 4,000 | 4,000 | 10,000 |
| Feature list as its own field | no | no | up to 20, 200 each |
| Editable without a new version | promotional text 170 | the whole listing | the whole listing, through a submission |
| Release notes | 4,000 | 500 | 1,500 |
| Does search read the long text | not the store's; web search engines do | not stated by Google | yes: "use keywords naturally" |
| Comparing with another app | not in the subtitle | not anywhere in the listing | not another product's name or title |
| Price in listing text | not in name, subtitle, screenshots, previews | not in the title; no promotions anywhere | not in keywords |
