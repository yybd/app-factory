---
name: page-copy
description: >-
  Write the words of an app's web page the way a product copywriter does — a brief the
  owner approves, then each named slot of the page in its place: the hero, each feature
  with the screenshot that proves it, price and platforms, real questions, the meta
  strings — as one file in the hub (`<slug>/site/page.md`) that the site builds from. Use when the user wants an app's page
  written or rewritten, says a product page does not tell a visitor what the app does, asks
  for landing-page or product-page copy, or after an app update changes what the page
  should say: "תכתוב את דף האפליקציה", "הדף לא מסביר מה האפליקציה עושה", "טקסט לדף מוצר",
  "עדכן את הדף אחרי הגרסה". It writes the source language only and builds nothing: it does
  not translate (`translate-copy`, through the site's translator), does not write store
  listings (`store-metadata-writer`), articles (`article-writer`) or the profile
  (`app-profile`), and never edits a site's HTML or dictionaries.
---


# Page copy — the words of an app's page, written once, in the hub

A visitor who has never heard of the app should be able to say, after the first screen,
**what it does, whether it is for them, what it runs on and what it costs** — and after
the page, what it will not do. A page that cannot be read that way looks finished and
sells nothing.

This skill works the way a product copywriter does: it does not start with sentences. It
starts with a brief — who arrives, what they do today, the one thing the page must leave
them with, what can be shown — gets it approved, and only then fills the page's named
slots. **How a sentence is phrased is not decided here**: that is `writing-style`, and its
human-voice reference (`human-voice.md`) is the one home of the rules on what to show, how to show it
and what reads as machine-written. This skill owns the page: its slots, their order, what
each holds and how long it may be.

The words go into one file. A site reads it and builds; it does not write a second
version. **The hero, the card sentence and the meta strings have no other source.**

## Prerequisites

- **Tools:** none beyond Claude Code. `scripts/preview_page.py` renders the proof the
  owner approves, and `writing-style`'s `measure_copy.py` (this track) serves the pass
  at the end — both Python 3, standard library.
- **Credentials:** none.
- **Hub (`$APP_HUB`):** optional — with one, the page is `<slug>/site/page.md`, written
  from `<slug>/profile.md`, `prices.json` at the hub root and `<slug>/media/`. Without
  one it is a `page.md` kept in the app's own repo, under its docs, written from the
  `README.md`.
- **Other tracks:** `app-profile` (shared-track) writes the profile this page is derived
  from, `app-identity` (shared-track) the README that holds the name; `content-planner`
  (web-track) supplies search terms when the site has them; `page-builder` (web-track)
  and a site's own skills build from the file.

## What it reads, and in what order

1. **`writing-style`** (this track): Parts A and C, and its `human-voice.md` reference in
   full — before anything else.
2. **The voice card.** The profile names the app's voice family; the card is in
   `writing-style`'s `voice-families.md` reference (a project's own `PRODUCT.md` may
   replace or add one): who is reading, their words, the register, what counts as
   proof, how much of the maker is heard, what is never said. A profile that names no
   family, or one with no card, is asked about in the brief: the families are shown,
   the owner chooses, and the line is added to the profile.
3. **`profile.md`** — the only source of claims. A sentence the profile does not support
   is not written; the profile is fixed first (`app-profile`) and the page follows.
4. **The app itself** — the code, or the running app — for what the profile does not
   hold and the page needs: the name of each screen and control, what happens after a
   click, the numbers, the limits.
5. **The app's `README.md`** — the name and subtitle (its identity block).
6. **`prices.json`** — what is sold and where. The page **points at** a price by key; it
   never copies a number.
7. **`media/`** — which screenshots and clips exist.
8. **Search terms** — the site's SEO record in the hub, when there is one; otherwise the
   store keyword file; otherwise none, and the brief says so.
9. **Where the app is on sale today** — each store's public record for the app (the
   live version, its price, the minimum system, the devices) and the direct download,
   when there is one. A profile written before a release still says "coming soon"; the
   page states what a visitor will find when they click, and a difference from the
   profile is reported, not copied.
10. **The existing `site/page.md`**, when there is one. An update changes the slots the
   change touches and leaves the rest byte for byte.

## The file

`references/page-template.md` is the shape. The headings are keys a site maps to its own
slots: they are fixed, in this order, and never translated. Every slot has a name, so a
sentence is stored together with its place on the page.

| Section | Slots | Required |
|---|---|---|
| `## Brief` | reader, today, one thing, proof, doubt, action, search terms, full blocks, listed only, left out | yes — not published |
| `## Hero` | eyebrow?, hero headline, subhead, primary action, secondary action?, facts, shows, caption? | yes |
| `## Proof` | items a visitor can check | no |
| `## Features` | per block: heading, text, shows, caption?, limit?, platforms | yes — three by default, up to six |
| `## More features` | a plain list | no |
| `## Compared with` | a question and its answer | no |
| `## Also for` | for, heading, one block | no — a second story for a different reader |
| `## How it works` | three steps | no — only for an app with a process |
| `## Get it` | free and paid, when both exist; per route: action, price, requires, includes, refund, licence? | yes |
| `## Maker` | first person, two to four sentences | no |
| `## Questions` | what is still open after the page | no |
| `## Closing` | heading?, action, facts | yes |
| `## Meta` | title, description, card sentence, preview image | yes |

**Facts are written once**, in the front matter (`facts:`), and named in braces wherever
they appear — `{price}`, `{min-os}`, `{trial}`. The hero, the purchase block and the
closing therefore cannot disagree.

**An app sold on two routes at two prices names both wherever a price appears outside a
route's own block** — the hero's facts, the closing's, the description: *{price} on the
App Store, {price-direct} direct for Mac*. One figure with no route named reads as the
price of the page's every button.

**A simple free utility may use the short form:** Hero, one to three feature blocks,
Get it, Meta. The brief says so.

### How long a slot may be

Limits are in words, and hold in every language: a translation that overflows is
rewritten shorter, not squeezed. A limit is a ceiling, not a target.

| Slot | Limit |
|---|---|
| Eyebrow | 8 words — it names the reader and the platform (*For Apple Reminders users · Mac and iPhone*), and two approved pages needed seven and eight |
| Hero headline | 8 words |
| Subhead | 25 words, one sentence |
| An action | 5 words |
| Facts | 2–4 facts |
| Feature heading | 8 words |
| Feature text | 40 words, two sentences |
| Caption | 12 words |
| Limit | 25 words |
| Shows (the alt text) | 30 words |
| A step in How it works | 15 words |
| Compared with, an answer | 60 words |
| Maker | 80 words |
| A question's answer | 60 words |
| Closing heading | 6 words |
| Title | 60 characters |
| Description | 155 characters |
| Card sentence | 20 words |

## Workflow

### 1. Gather — one row per feature
For every feature the profile lists, fill a row before judging any of them:

| The task it serves | The screen and control, by name | What happens after the click | A number | Its limit | Media that shows it |
|---|---|---|---|---|---|

A cell is filled from the profile, the code or the app. **An empty cell is asked about or
looked up — never covered with a general phrase.** A feature whose row stays empty in
the first three cells cannot have a block: there is nothing to say about it that a
competitor could not say.

### 2. Write the brief, and stop for approval
Fill `## Brief`. These of its lines are the copywriter's real decisions:

- **One thing.** A single plain sentence, not a slogan. Everything in the hero serves
  it; a feature that does not support it is a candidate for the list or for leaving out.
- **The order of the blocks is the order of use.** The one thing leads in the hero; the
  blocks below it then follow what the reader will do, first step first — get the
  recording in, pick, send — even when the first step is not what sets the product
  apart. Ranking decides which features get a block; it does not decide their order.
- **A second story is named as one.** An app that also does something for a different
  reader — a check for narrators inside an app for people sending clips — gets `Also
  for`: one block, after the main story, under a heading that names that reader. It is
  not a fourth feature of the main story, and not in the hero.
- **Media needed.** Every block or slot with nothing to show, as a request: what the
  picture must show, on which platform, in which languages. The page is written without
  it, the proof shows the gap, and the list goes to the skill that captures media
  (`appstore-media`, apple-track) — a missing picture that is only reported is still
  missing on the next page.
- **Voice.** The family and its card, as read, with any line the profile changes — so
  the owner approves how the page will sound before it is written, and can say "this
  one is different" once instead of correcting it sentence by sentence.
- **Terms.** The few nouns the page turns on, and the word the reader uses for each, in
  every language the page ships in. Another company's product above all: the name on its
  icon is not always what people call it. These go to the app's glossary
  (`translate-copy`) once the owner approves them, so the page, the store and the app
  say the same word.
- **Full blocks, each with its reason.** Beside every feature proposed for a block, one
  clause saying how it serves the one thing. A feature that serves something else — a
  second thing the app also does — is still true, and has three honest places: a block
  whose heading says how it leads to the one thing, the list, or nowhere. **The fact is
  never bent to fit:** a block is not renamed into something the app does not do
  because that would suit the page better. Rank the rows by what decides a download for this reader, not by
  what took longest to build. Propose three; more only when a fourth changes a decision.
  The rest go to `Listed only` or `Left out`, each with its reason.

**Show the brief to the owner and wait.** The owner approves the one thing, the terms and
the list of full blocks, or changes them. Nothing below is written before that. On an update, the
brief names which slots the change touches and which stay.

### 3. Draft from the bottom of the funnel up
1. **Features.** Each block from its row: the heading names the task; the text says what
   the user does and what happens, with the control's real name; `Limit` appears only
   when the claim would mislead without it. A block with no media is reported, not
   illustrated with a picture of something else. **No picture appears twice on a page:**
   the block that makes the hero's claim shows another capture of it — another device,
   the next state — or no picture.
2. **Get it.** Every route, from `facts:` and `prices.json`. What a purchase covers, what
   happens when a trial ends, the refund term. A limit that belongs to no single feature
   — there is no Windows version — is said here, under `Requires`. A route with a
   licence key says under `Licence` how the key arrives, on how many devices it
   activates, and that a purchase on one route does not unlock the other.
3. **Compared with, How it works, Maker, Questions** — each only when the brief gives it
   a reason. `Questions` holds only what the page above left open.
   **An answer under `Compared with` makes one argument**, which a reader could repeat
   in a sentence: *theirs does X, ours does Y, so choose ours when Z*. An answer that
   concedes the other product's strengths and then lists attributes of ours — it is in
   a store, it has no account, it comes in another language — makes none, and the
   question is left out. That is what happens when the points that would have made
   the argument could not be checked: the block goes with them, and the brief records
   under `Left out` what has to be tested for it to return.
4. **Hero, last.** The subhead first: how it does it, and for whom. Then the headline —
   **write five, of different kinds**, and show the owner the best three with a
   recommendation:
   - the task: *Rename hundreds of files at once*
   - the category and the platform: *A batch renamer for Mac*
   - the outcome the reader wants: *Every filename right, before you commit*

   **In each language the page ships in, the headline, the subhead and every heading
   are written again from the brief** — five candidates, three shown — and not carried
   over from the source language. `translate-copy` is handed the brief and the terms for
   those slots, not the English line. Everything else on the page is translated from its
   meaning in the usual way.

   **The subhead, or the eyebrow, names the reader in words** — *for people who already
   use Apple Reminders*, *from a lecture, a lesson or a meeting*. A reader implied by
   the examples further down is a *cannot tell* in the cold read.

   The headline must name what the product does or what it is; together with the eyebrow
   and the subhead, the first screen names the category and the platform. A headline any
   competitor could use is not a candidate.
5. **Closing and Meta.** The closing repeats the hero's action and facts and adds
   nothing new. The title and description are written for a search result, the card
   sentence for a catalog.

### 4. Rules that hold in every slot
- **From the row, or not at all.** Each sentence traces to a cell in step 1.
- **A heading names its content**, never the visitor's action. No "See it in action",
  "Get started", "Why choose".
- **Uneven on purpose.** Blocks need not be the same length; the first one earns the
  most room.
- **Per platform.** A feature that exists on one platform says so in its block.
- **No number copied in** that the code or the price list can change — it is named from
  `facts:`.
- **Every heading a visitor reads is a slot in this file**, section headings included. A
  site that needs a heading the file does not hold asks for it here; it does not write
  one.
- **Nothing twice.** A claim made in a block is not made again in the list, the
  questions or the closing.
- **One name for one thing.** Another product, a screen or a purchase is called by the
  same name in every slot, in each language; a name the page uses and never explains
  (a purchase known by its internal name) is explained where it first appears, or not used.
- **`Shows` is written with the capture open**, once per language: what is on that
  screen, in that language's capture, with its own figures. A caption that quotes a
  number quotes the one in the picture.

### 5. Check for search, on what was written
Search terms shape nothing in steps 1–3; they are checked now, and a term is added only
where a sentence already says the thing.

- The title names the app and what it is, with the main term, inside its limit.
- The headline, or the eyebrow with it, carries the category term in the words a
  searcher uses.
- The description carries one hard fact and reads as a sentence.
- Feature headings say the task in searchable words, not in the product's private names.
- Every `Shows` line is a description of what is on the screen — it is the image's alt
  text.
- A term in the brief that found no place is reported under Open, not forced in.

### 6. The pass, then the review
1. `writing-style`, Part B, on the whole file, and the six passes of its
   `human-voice.md` reference, §6.
2. Count every slot against its limit.
3. `copy-review` (this track) — facts against the code and the cold read, always. It
   recommends another model's read for a new page or a large rewrite, and waits for the
   owner.
4. **A sentence changed after the pass goes through the pass again**, alone, before the
   owner sees it. A correction is where new mistakes come in: the sentence is rewritten
   with the fix in mind and nothing else, and the rule just applied elsewhere is broken
   in it.
5. Fix what the review returned, here. `copy-review` rewrites nothing.

### 7. Show the page, and get it approved
A page file is not approved by reading Markdown. When the passes are done:

1. **Ask which language to show it in** — the owner approves in the language they read
   best, which is often not the source language. When that language is one the page
   does not ship in, write a review copy of the whole file in it (through
   `translate-copy`, headings written afresh), kept beside the page file as
   `page.review.<lang>.md`, marked as a review copy in its stamp, and never built or
   shipped.
2. **Render it and open it in a browser:**
   ```bash
   python3 ${CLAUDE_PLUGIN_ROOT}/skills/page-copy/scripts/preview_page.py <page.md> --open
   ```
   The proof shows every slot in its place with its name and length beside it; a slot
   over its limit is red. It is for the words.
3. **Show the page as the site will show it.** The owner approves a page they have
   seen in the site's design, not a proof. Ask the site's own skill for a local build
   from this file and open it in the browser, in the language chosen in 1.
   - A site that already builds this page from the file: its local build.
   - A site whose page is not built from the file yet: a preview build, in a working
     copy apart from the site's main branch, from this file and the languages that have
     one. It is marked as a preview, and is not shipped.
   - No site: the proof alone, and the report says so.

   Look at it at a desktop's width and at a phone's, in every language built: a line
   that mixes directions is read there, not in the file. What the build shows and the
   proof does not — a picture with words drawn into it, a block with no media, a line
   that wraps badly — is fixed in the file or listed under Open.
4. **Wait for the owner's word.** Each correction is made in the source language and in
   every other language file, goes through the pass again (step 6), and the proof and
   the build are rendered again.

### 8. Every correction is asked one more question
After fixing what the owner corrected: **is this one sentence, or a rule?** Say what the
correction teaches, in a line. When it is a rule, propose where it goes and add it on a
yes, in the same turn:

- how a sentence is phrased, in any language → `writing-style`'s `human-voice.md`
  reference;
- how this skill works — the brief, a slot, a limit, the order of steps → this file or
  its template;
- how this kind of product sounds → its voice card, in `writing-style`'s
  `voice-families.md` reference;
- a term → the app's glossary.

A line for a skill or its references is changed only in a checkout of `app-factory`, the
repo these plugins come from (`$APP_FACTORY` when set), by its
`docs/maintenance/4-changing-a-skill.md`. No checkout: put the rule in the report. Never
edit the installed copy; an update replaces it.

A correction that is fixed and not asked about will be made again on the next page. The
report lists every rule a session added, under Decided.

### 9. Hand over
Stamp the file, report, and stop. Translation is the site's translator calling
`translate-copy`, which writes `<slug>/site/page.<lang>.md` beside the source; building
is the site's. The requests under *Media needed* go to the skill that captures media
for that platform (`appstore-media`, `play-store-media`, `microsoft-store-media` for a
Windows window); a picture no skill captures — a web page — is named in the report as the owner's to supply.

## Report

Given when the file is written, in the conversation, in the owner's language; the same
entry is appended to `<slug>/content-log.md` (`CONTENT-LOG.md` at the repo root when
there is no hub).

- **Read:** `profile.md`, `README.md`, `prices.json` — each with its commit — the media
  files found, and where the search terms came from.
- **Wrote:** `site/page.md`, naming each slot written or changed, and each left as it
  was.
- **Decided:** the one thing; which features got a block, which were listed and which
  left out, with the reason for each; the headline chosen and the two not chosen; which
  optional sections exist and why.
- **Sources:** for the headline, the subhead and each feature block — the row it comes
  from, the profile line behind the row, and the code behind that line when it is a fact.
- **Open:** the media requests, each with the block waiting on it; cells no source could fill; a search term with no
  place; a slot at its limit in the source language, which a translation will overflow;
  a claim the profile makes that the code no longer supports;
  a rule waiting to be added to the factory.

## Boundaries

- **It writes one file**, and beside it the proof and, when asked for, a review copy —
  neither is built or shipped. Never a site's HTML, a dictionary, a store field or the profile.
- **It does not invent.** A claim missing from the profile goes to `app-profile`, not onto
  the page.
- **It does not decide how sentences are phrased.** A phrasing rule that seems missing
  is added to `writing-style`'s `human-voice.md` reference, not here.
- **It does not translate**, and does not write a second-language file.
- **It does not send its own text to another model.** `copy-review` does, when the owner
  says so.
- **It does not choose search terms or judge the site's standing in search** —
  `content-planner`, `seo-measure` and `web-seo` (web-track).
- A page for something that is not an app — a company page, a reference page, an article —
  is not this skill.
