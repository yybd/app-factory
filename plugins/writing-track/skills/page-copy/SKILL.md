---
name: page-copy
description: >-
  Write the words of an app's web page — what it does, who it is for and which problem it
  removes, how it works, each feature with the screenshot that proves it, its limits, its
  price and platforms, real questions, and the meta strings — as one file in the hub
  (`<slug>/site/page.md`) that the site builds from. Use when the user wants an app's page
  written or rewritten, says a product page does not tell a visitor what the app does, asks
  for landing-page or product-page copy, or after an app update changes what the page
  should say: "תכתוב את דף האפליקציה", "הדף לא מסביר מה האפליקציה עושה", "טקסט לדף מוצר",
  "עדכן את הדף אחרי הגרסה". It writes the source language only and builds nothing: it does
  not translate (`translate-copy`, through the site's translator), does not write store
  listings (`store-metadata-writer`), articles (`article-writer`) or the profile
  (`app-profile`), and never edits a site's HTML or dictionaries.
---

# Page copy — the words of an app's page, written once, in the hub

A store listing has about 170 visible characters and spends them saying what the app is.
A page has no such budget, and that room has one use: to let a visitor who has never heard
of the app say, after one screen, **what it does, whether it is for them, what it runs on,
what it costs, and what it will not do.** A page that cannot be read that way is a page
that looks finished and sells nothing.

This skill writes those words into one file. A site reads the file and builds; it does not
write a second version. **The card sentence, the hero claim and the meta strings have no
other source**: the profile's Derived copy does not hold them, and `copy-audit` compares
the site with this file.

## Prerequisites

- **Tools:** none beyond Claude Code. `writing-style`'s `measure_copy.py` (this track;
  Python 3, standard library) for the pass at the end.
- **Credentials:** none.
- **Hub (`$APP_HUB`):** optional — with one, the page is `<slug>/site/page.md`, written
  from `<slug>/profile.md`, `prices.json` at the hub root and `<slug>/media/`. Without
  one it is a `page.md` kept in the app's own repo, under its docs, written from the
  `README.md`.
- **Other tracks:** `app-profile` (shared-track) writes the profile this page is derived
  from, `app-identity` (shared-track) the README that holds the name; `page-builder`
  (web-track) and a site's own skills build from the file.

## What it reads, and in what order

1. **`profile.md`** — the only source of claims. A sentence on the page that the profile
   does not support is not written; the profile is fixed first (`app-profile`) and the page
   follows.
2. **The app's `README.md`** — for the name and subtitle (its identity block; the profile
   does not carry them), and for the mechanism: the page may name how a thing works
   where the profile only says that it does.
3. **`prices.json`** — to know what is sold and where. The page **points at** a price by
   key; it never copies a number.
4. **`media/`** — what screenshots and clips exist. A feature with nothing to show is
   listed in the report, not illustrated with a picture of something else.
5. **`writing-style`** (this track), Parts A and C — before the first sentence.
6. **The existing `site/page.md`**, when there is one. An update changes the sections the
   change touches and leaves the rest byte for byte.

## The file

`references/page-template.md` is the shape. Eight sections, always in this order, each
under a fixed heading that a site maps to its own slots:

| # | Heading | What it holds |
|---|---|---|
| 1 | `## What it is` | One sentence: what the app does and what it runs on. Then two labelled bullets, `Hero claim` and `Card sentence` — the catalog card's one sentence sits here |
| 2 | `## Who it is for` | What the reader does today without the app, in their words — the keystrokes, not the benefit. One heading that states the problem, one short paragraph |
| 3 | `## How it works` | Three steps, from the first action to the result |
| 4 | `## Features` | For each: what it does, what the user gets, and the media file that proves it |
| 5 | `## Limits` | What the app does not do, and what happens when it cannot do the thing |
| 6 | `## Price and platforms` | Where it is sold, what each route includes, by key into `prices.json`; the OS versions it runs on |
| 7 | `## Questions` | Only questions that were really asked, or that the code raises. An empty section is correct |
| 8 | `## Meta` | Title, description, and the strings a link preview shows — owned here, like the hero and the card |

The file opens with the stamp from `docs/contracts/content.md`.

## Workflow

### 1. Say what will change, before writing
On a new page: the eight sections. On an update: which sections the change touches and
why, and which stay. Wait for a yes when a section the owner approved before is about to
be rewritten.

### 2. Write section 1 last
Sections 2–6 are written first, from the profile. The one sentence of section 1 is then
the shortest true summary of them — written first, it becomes a slogan the rest has to
live up to.

### 3. Rules that hold in every section
- **Name the mechanism.** "Syncs when a file changes, using the system's file events" —
  not "smart sync".
- **A heading names its content**, never the visitor's action. No "See it in action",
  "Get started", "Why choose".
- **Section 5 is not optional.** The sentence that says what happens when the app fails is
  the one that separates a product from a promise. An app with no stated limit has an
  unfinished profile.
- **Per platform.** A feature that exists on one platform says so in the feature, not in
  a footnote.
- **No number copied in**: not a price, not a count of anything the code can change.

### 4. The pass, then the review
1. `writing-style`, Part B, on the whole file.
2. `copy-review` (this track) — facts against the code and the cold read, always. It
   recommends another model's read for a new page or a large rewrite, and waits for the
   owner.
3. Fix what the review returned, here. `copy-review` rewrites nothing.

### 5. Hand over
Stamp the file, report, and stop. Translation is the site's translator calling
`translate-copy`; building is the site's.

## Report

Given when the file is written, in the conversation, in the owner's language; the same
entry is appended to `<slug>/content-log.md` (`CONTENT-LOG.md` at the repo root when
there is no hub).

- **Read:** `profile.md`, `README.md`, `prices.json` — each with its commit — and the list
  of media files found.
- **Wrote:** `site/page.md`, naming each section written or changed, and each left as it
  was.
- **Decided:** which problem section 2 opens with and why that one; which features made
  section 4 and which were left out; what section 5 states as the limit.
- **Sources:** for the sentence of section 1, each step of section 3 and each feature —
  the profile line it comes from, and the code behind that line when it is a fact.
- **Open:** features with no media to show; questions the profile could not answer;
  a claim the profile makes that the code no longer supports.

## Boundaries

- **It writes one file.** Never a site's HTML, a dictionary, a store field or the profile.
- **It does not invent.** A claim missing from the profile goes to `app-profile`, not onto
  the page.
- **It does not translate**, and does not write a second-language file.
- **It does not send its own text to another model.** `copy-review` does, when the owner
  says so.
- A page for something that is not an app — a company page, a reference page, an article —
  is not this skill.
