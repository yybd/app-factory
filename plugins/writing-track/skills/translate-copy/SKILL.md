---
name: translate-copy
description: >-
  The one skill that decides what a sentence says in another language — for the strings
  inside an app, a store listing and a web page alike. It writes each sentence in the
  target language from its meaning, with the product's profile open, keeps one glossary per
  app so a button carries the same word in the app, the store and the page, and returns
  text that fits the limits its caller gave. Use when a surface's translator hands it
  strings, when the user wants a term fixed or changed in every place, wants a translation
  checked for meaning, or asks to build or repair an app's glossary: "מה המונח הנכון",
  "תתקן את התרגום בכל המקומות", "מילון מונחים לאפליקציה", "התרגום לא נשמע טבעי". It does not
  extract strings, know a file format or write to any surface — `apple-localization`,
  `android-localization`, `capacitor-localization`, `app-store-metadata`,
  `play-store-metadata`, `store-metadata-writer` and a site's translator own those and call it — and it
  never researches store keywords (`aso-keywords`).
---

# Translate copy — the meaning, once, for every surface

A translation fails in two different ways. It breaks the surface: a string too long for
its field, a plural form missing, a format argument dropped. Or it breaks the meaning: the
button says *Sync* in the app, *Synchronise* in the store and *Update* on the page, and
each sentence is correct. The first failure is caught by the skill that knows the surface.
The second is caught only if one place decides what the words are — this one.

## Prerequisites

- **Tools:** none beyond Claude Code.
- **Credentials:** none.
- **Hub (`$APP_HUB`):** optional — with one, the glossary is `<slug>/glossary.md` and the
  profile is `<slug>/profile.md`. Without one, the glossary is a
  `glossary.md` kept in the app's own repo, under its docs.
- **Other tracks:** every surface translator calls this skill — `apple-localization`
  (apple-track), `android-localization` (android-track), `capacitor-localization`
  (capacitor-track), `app-store-metadata` (apple-track), `play-store-metadata`
  (android-track), and a site's own translating skill. `app-profile` (shared-track)
  writes the profile it reads.

## What a caller hands over

A surface translator calls this skill with four things. A call missing one is sent back.

| | |
|---|---|
| **The strings** | each with its key, in the source language |
| **The context** | where each appears: a button, a field label, a headline, a paragraph — and what is beside it |
| **The limits** | per string: a character limit, a slot's shape (one line, two lines, a sentence that ends in a full stop), placeholders that must survive untouched |
| **The languages** | the target languages for this call |

For a store listing the limits come from the store's rule file, through the caller:
`app-store-metadata`, `play-store-metadata`, or `store-metadata-writer` for the Microsoft
Store.

It returns each string per language, and for each one that could not meet its limit
without losing meaning, the shortest faithful version and what was lost. **It never
truncates to fit**; the caller decides. A source string whose meaning cannot be told is
returned as a question, with a proposed source sentence and no translation.

**The caller does not answer that question itself.** It passes it to whoever writes the
source — `ui-strings`, `page-copy`, `store-metadata-writer` or the owner — and the string
waits; the others go on.

## Workflow

### 1. Read the product before the strings
`profile.md` first — what the app does and what it calls its own things. Then
`writing-style` (this track), Part C, including the section for the target language where
there is one. A translator who does not know the product translates the words.

### 2. The glossary comes first, and is seeded from the app
`references/glossary-template.md` is the shape. One table per language: the source term,
the term in that language, where it was taken from, and a note.

- **Seed it from the app's own string catalogs.** The word already on a shipped button is
  the term, unless the owner changes it. The store and the page follow the app, not the
  other way round.
- **Names:** the app's name, feature names the owner coined, and the names of other
  companies' products are recorded as *do not translate* or with their one approved form.
- **Another company's product is recorded under the word the reader uses for it**, with
  its official name beside it and where each is used: the name on an icon is not always
  what people call the thing. The owner decides which word, before the first string is
  written — `writing-style`'s `human-voice.md` reference, §5.
- **A new term is proposed, not slipped in.** A term the glossary lacks is added with
  `status: proposed` and listed in the report; the owner approves in the language they
  read.
- **Changing a term changes every surface.** The report lists each surface that now
  disagrees with the glossary; each surface's translator makes its own change.

### 3. Write from the meaning
For each string: say what it means in one plain sentence, then write that in the target
language as a person who uses such apps in that language would. The source's word order,
punctuation and sentence count are not constraints; the meaning, the glossary and the
caller's limits are.

- **A headline or a heading is not translated at all.** A caller that hands one over
  hands over what it has to say — the brief — and gets candidates written in the target
  language. A heading carried over from the source keeps the source's shape, and reads
  that way.
- **Placeholders, markup and keys pass through untouched**, in an order the target
  language reads naturally.
- **Plurals:** return every plural category the target language has, not the two the
  source has.
- **Direction:** a right-to-left language gets its punctuation and any Latin name checked
  in place; say so when a string mixes directions. Two Latin runs with only a comma
  between them join and swap places on screen: put each figure **after** its own name
  with words of the target language between the pairs (*ב-App Store $14.99, בהורדה
  ישירה ל-Mac $14.90*), and look at the built line, not the file.
- **A description of a picture is written from that language's picture.** The capture
  of a translated app holds other text and other figures; the alt text and the caption
  are written with it open, never translated from the source's.
- **Prices, numbers and units are never translated here.** They come from the caller.
- **A source sentence that does not say what it means is sent back, not carried over.**
  When "say what it means in one plain sentence" cannot be done without guessing,
  the string is returned as a question. A faithful translation of a vague line is a second
  vague line.
- **Nothing is added.** A claim that is not in the source is not in the translation.

### 4. The cold read
The translated text is read without the source beside it — by a fresh subagent that sees
only the target language — and must stand as a text written in that language. What it
trips on is rewritten here, once.

### 5. Review
`copy-review` (this track), with the kind set to *translation*. For a language new to
the app that the owner does not read, it recommends a back-translation by another model,
and waits for the owner.

## Report

Given to the caller and in the conversation, in the owner's language; the same entry is
appended to `<slug>/content-log.md` (`CONTENT-LOG.md` at the repo root when there is no
hub).

- **Read:** the profile and the glossary, each with its commit; the caller, the number of
  strings and the languages.
- **Wrote:** `glossary.md` — each term added or changed. The translated strings go back to
  the caller; this skill writes them nowhere.
- **Decided:** each new term and why that word; each string where the meaning was kept at
  the cost of the source's structure; each string that could not meet its limit.
- **Sources:** for each glossary term, the catalog key or shipped string it was taken
  from.
- **Open:** proposed terms awaiting the owner; surfaces that now disagree with the
  glossary; source strings returned as a question; languages where the cold read or the review did not run.

## Boundaries

- **It writes one file, the glossary.** Every translated string is written by the skill
  that called it, in that surface's format, after that skill's own validation.
- **It does not judge length or format beyond the limits it was handed.** A slot's shape
  is the surface's knowledge.
- **Store keywords are not translation.** Apple's are researched per language by
  `aso-keywords`; the Microsoft Store's are written per language by
  `store-metadata-writer`.
- **It does not translate legal text into a binding version.** A privacy page or terms
  are translated for reading, and the caller says which language governs.
- **It does not start a review by another model**; `copy-review` does, when the owner
  says so.
