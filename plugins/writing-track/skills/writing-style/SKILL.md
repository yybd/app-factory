---
name: writing-style
description: >-
  How customer-facing product copy is written, in any language: the style, the phrasing
  and the tone that make an ordinary person understand what the app does on the first
  read. The craft every copy-writing skill applies before it drafts and runs after —
  store listings, release notes, product sites, README marketing sections, in-app
  strings, captions, replies to reviews. Use when the user says copy is convoluted,
  wordy, clunky, unclear, unprofessional, hard to read, sounds machine-written or reads
  as a translation, "מסורבל", "מנוסח רע", "לא ברור", "נשמע כאילו מודל כתב", "תשפר את
  הניסוח", or asks to rewrite, tighten or polish text in any language; and run it
  before copy is delivered to a store or a site. It does not decide what to say and does
  not draft a surface from nothing: a profile is `app-profile`, a name and subtitle
  `app-identity`, a store listing `store-metadata-writer`, in-app text `ui-strings`, an
  app's page `page-copy`, an article `article-writer`, a launch post `announce` — each runs this skill.
---

# Writing style — plain on the first read, the same in every language

This skill is **how** customer-facing text is written and edited, across every language
the product ships in. It applies the voice of the product's family (a card in
`references/voice-families.md`, named in the app's profile); it does not
invent the voice, and it does not invent facts about the product.

**The three defects it exists to stop:**
1. **Unclear copy:** sentences that are grammatical and pass every banned-word filter, yet
   leave a normal reader guessing what the app actually does.
2. **Machine voice and translationese:** copy that any product could carry — ratings
   in place of description, a contrast nobody needed, every section built alike; and
   target-language copy (Hebrew above all) built on an English sentence skeleton.
3. **Stiff spec voice:** copy that avoided hype and jargon, yet still reads like a cold
   technical manual instead of a knowledgeable person explaining a useful tool.

*(Factual drift across surfaces — profile, stores, site — is `copy-audit`'s job, not this
skill's.)*

## Prerequisites

- **Tools:** none beyond Claude Code — `measure_copy.py` is stdlib Python 3.
- **Credentials:** none.
- **Hub (`$APP_HUB`):** optional — `$APP_HUB/PRODUCT.md` says which product is in which voice
  family and may add a card of its own; without it, the repo's own `PRODUCT.md`,
  `CLAUDE.md` or shipped copy sets the standard.
- **Other tracks:** `app-store-metadata` (apple-track) and `play-store-metadata`
  (android-track) re-validate character-limited store fields, and the Microsoft Store's
  limits are in `store-metadata-writer`'s `microsoft.md` reference; the deliver skills (`app-store-deliver`, apple-track; `play-store-deliver`,
  android-track) re-deliver them; `page-builder` (web-track) holds the page-structure rule.

## Who runs this, and when

**Every skill that writes customer-facing text runs it twice:** before drafting, it reads
Parts A and C, `references/human-voice.md` and the voice card of the product's family; after drafting, it runs Part B over what
it wrote.

`references/voice-families.md` holds the voice cards — how each kind of product sounds —
and how to add, change or remove one.

**`references/human-voice.md` is the one home** of what makes copy read as written by
someone who knows the product: what to show, how to show it, the patterns that mark
machine text, Hebrew, and the check after writing — with the evidence and its date. No
writing skill keeps its own copy of those rules; each points there, and a rule that
changes is changed there. The
surface itself — its structure, its limits, where the file lives — belongs to that skill,
not to this one.

A user can also invoke it directly on text that already shipped.

---

## The single test — two halves

**1. Can a reader parse each sentence on the first pass?** If you have to re-read to follow
the syntax, it fails, whatever else is right about it.

**2. Does an ordinary reader immediately know what the app does *for them*?** Parsing a
sentence and receiving its point are different things. After one read, could a person who
has never seen the app say **what they would do with it** — not repeat the words they read?

```
Bad:  "The app holds the text you send over and over and puts it where you type:
       a custom keyboard on iPhone and iPad."
Good: "The app puts the text you send over and over on a keyboard you can reach
       inside any app."
```

Every word in the first is simple, and it still fails:
- **An abstract mechanism where the reader already has a name** ("puts it where you type"
  instead of "a keyboard").
- **Accurate but unanchored** ("a snippet and text-template manager" is true, and the
  reader still has to build the picture).
- **The point arriving after the setup** (the answer comes after the colon).
- **What it *is* structurally instead of what you *do* with it.**

---

## Part A — Principles for drafting

### 1. Start from facts, never slogans
Before a single marketing sentence, have four facts from the profile or the code:
1. **Who is it for, and what goes wrong for them today?** One plain sentence.
2. **What does the app do?** Verb, object, result — no metaphor.
3. **What is the real mechanism?** On-device, local files, SSH, a native engine. Specifics
   are credible; adjectives are not.
4. **What are the real limits?** Platforms, language gates, free vs paid, offline vs cloud,
   privacy boundaries.

Never invent counts, testimonials, competitors' flaws, or a feature not verified in the
shipped build for *that* platform and *that* language.

### 2. How clear, human prose actually sounds
Avoiding bad habits is only half the craft. Without a positive target, editing turns warm
meaning into flat changelog lines. Aim for **calm, direct, human clarity** — the way a
thoughtful builder explains a tool to someone sitting next to them:

- **Lead with the user's task, not the app's anatomy.** Say what happens when they use it
  (*"Open a folder of Markdown files and start writing"*), not what it is made of (*"A
  folder-based Markdown writing environment"*).
- **Use concrete verbs and active voice.** Name who does what: *you pick*, *the app checks*,
  *it saves*. Prefer *open, save, send, pick, check, compare, switch, export* over vague
  verbs like *manage, handle, facilitate, provide, support, leverage, enable*.
- **Give one everyday example when an idea is abstract.** *"Type 'pay the bill Sunday at
  9' and it sets the reminder"* lands faster than *"natural-language date parsing"*.
- **Keep a calm, helpful tone.** Plain does not mean cold or clipped. Sound respectful,
  steady and honest about limits — zero exclamation marks, zero sales pressure.
- **Give the big picture before the details.** A reader needs to place the app (what it is,
  who it is for, what problem it solves) in the first sentence or two, before reading any
  feature list or technical note. How an opening does that is §5.
- **Shape it for scanning.** Short paragraphs (two or three sentences), headings that name
  what is inside, one clear point per bullet. (Clean peer bullets are helpful structure —
  unlike a slogan-like run of three inside a sentence.)

### 3. Before → after — what good looks like

| Defect | Before | After |
|---|---|---|
| **Unclear / buried point** | "A snippet and text-template manager that puts text where you type: a custom keyboard." | "Save the replies you send over and over, and paste them from a keyboard inside any app." |
| **Hype / empty adjectives** | "Effortlessly supercharge your backups with our powerful, seamless sync engine!" | "Back up a Mac folder to your NAS or external drive, and see every file before anything is deleted." |
| **Stiff spec voice** | "Files are stored locally. No cloud account is used. Deletion requires approval." | "Your files stay on your Mac with no account required, and the app asks before deleting anything." |
| **Abstract mechanism** | "Intelligent scheduling adapts to your working cadence." | "Pick a backup schedule once, and the app runs it in the background while you work." |
| **Hebrew translationese** | "קבצים מכספת Obsidian נערכים במקומם, וזה מניח שורת לשוניות מעל החלון." | "פותחים קבצים מכספת Obsidian ועורכים אותם במקום, עם שורת לשוניות מעל החלון." |

### 4. Two registers: the spec and the buyer
- **The spec** (`profile.md`, technical docs) may hold exact paths, concurrency, format
  signatures, algorithm and module names.
- **Buyer copy** (stores, site, captions) replaces or explains every term an ordinary user
  would not recognise on sight. Detail that changes no install or purchase decision stays
  in the spec.

| Jargon (keep in the spec, or explain) | Buyer-friendly |
|---|---|
| `in place` | replaces the original file directly; no copy is imported |
| `recursive` | encrypts a folder and everything inside it |
| `FSEvents` / `--files-from` | notices each saved file and sends only what changed |
| `cascade across workspace` | finish every sub-task and the parent task updates itself |
| `strict superset` | opens in the other plugin too, with the extra details kept |
| `telemetry` | usage data |
| `WYSIWYG preview` | a preview that matches the exported file |
| `Foundation Models` | Apple Intelligence on your Mac |
| `Per-block RTL` | mixed Hebrew/Arabic and English text shows in the right direction |
| `MCP server` (for non-developers) | a connector for Claude and ChatGPT |
| `flushes it and renames` | writes to a safe copy first, so a crash cannot corrupt the file |
| `DSEG7 / VFD` | a 7-segment digital clock font / a vintage fluorescent look |
| `Markdown` (for a non-technical buyer) | a plain text file (Markdown) |

A project's `PRODUCT.md` may list the jargon its own copy keeps reaching for — read it.

### 5. The opening — the reader's problem, then how it is removed
This is the rule for the first sentences of any customer-facing text: a store description
in any store, an app's page, a section that introduces a product. It is §2's "big picture
before the details", made specific.

An opening that names the product and lists its features tells the reader what it *is*
and leaves them to work out whether they need it. Say in one clause what the app is, then
state the problem in the reader's own terms, then the mechanism that removes it. A kind
of thing the reader has not met, such as a new file format, is defined first, in a
sentence or two: `references/human-voice.md` §3.

**Name the work being saved, not the benefit.** "The difference between a saved paragraph
and a finished reply" is a claim about a difference; the reader still has to infer what the
difference is. "What costs time is going back to their message for the name, the order
number, the date — and typing each one in by hand" is the same point, and the reader
recognises themselves in it because it describes what they actually do.

**How much room the problem gets depends on how much of the opening is seen:**

| The surface | Where the problem goes |
|---|---|
| **Cut off after a few lines** — a store description, of which only a preview shows before "more" | Inside the preview. One clause for what the app is, and the problem starts immediately after. If the whole preview is spent on the product, the problem is not in the listing as far as most readers are concerned. |
| **Read in full** — an app's page, a product site | Develop it: the reader arrived deliberately. A short paragraph, then **show it** — the input beside the output — rather than describing it a third way. |

Check a cut-off surface literally: print exactly what shows before the cut and read only
that. Whatever falls outside it is read by a small minority. How many characters show is
the surface's own fact, and its skill states it.

**Do not repeat a claim in the opening that a later section already owns.** If a sync
section exists, the opening does not need "on all your devices"; the space is better spent
on the problem. Cutting a duplicate is not cutting a claim.

**Each surface's own rules** — how long a caption is, what a subtitle may carry, how much
of a description shows before the cut — live in the skill that writes that surface.

### 6. What only someone who knows the product can write
The positive half of the craft is in `references/human-voice.md` §2–§3: a real task, the
screen's real name, what the click does, a number that answers a buying question, the
condition beside the promise — and uneven emphasis, so that what matters gets room and an
ordinary feature gets a clause or nothing. Read it before drafting. A writer who holds
none of those for a feature asks for them; a general phrase is not a substitute.

---

## Part B — The editing pass

### 1. Read the project's standard first
1. The voice card of the product's family (`references/voice-families.md`; the app's
   profile names the family), and the project's `PRODUCT.md` at the repo root or in the
   hub, which assigns products to families and may add a card or a layer of its own.
2. The app's own `profile.md` for hard copy rules: a feature that must not be advertised in
   one locale, a glossary ban, a required notice ("Apple Silicon only"), a pricing embargo.
3. Failing those, `CLAUDE.md`, a style guide, or the shipped copy.

The card owns the voice; `references/human-voice.md` owns the patterns that read as
machine-written. This skill owns the craft. If the
standard is silent on a point below, the point still applies — it is a property of readable
prose, not of one house style.

### 2. Measure before you judge
```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/writing-style/scripts/measure_copy.py <file-or-dir>...
```
Per sentence it reports length, subordinate-clause markers, em-dash asides and **adjacent
sentences with high word overlap** — the restatement a human reliably misses. It reads every
locale (the locale comes from the path), measures Japanese and Chinese in characters, and
names any language that got the length checks only. Across `metadata/`, release notes,
`i18n/*.json` and `x.md` / `x.<lang>.md` twins it compares unit counts against the English.

**A spotlight, not a verdict.** A 30-word sentence that reads cleanly stays; a 15-word one
that has to be parsed twice goes. **And a clean report is not clean copy:** the script
cannot see whether a point arrives on the first read, which is where most failures live. A
page once returned zero candidates while opening three sections in a row with a negation.
**Read it yourself anyway**, at a normal reader's pace.

### 3. Edit, in this order
Cutting first means not polishing sentences that should not exist:
1. **Fix factual errors and hard-rule violations** — a wrong feature or platform, a leaked
   placeholder, a banned glossary word. (Flag them; see Boundaries.)
2. **Cut what repeats.** Two sentences making one point → keep the clearer one.
3. **Split what is compound.** One idea per sentence; about 25 words is a ceiling, not a goal.
4. **Unstack clauses.** At most one subordinate clause; no clause inside a clause.
5. **Delete throat-clearing.** Start at the fact.
6. **Replace vague verbs and hidden actors.** Passive phrasing and filler verbs (*is
   managed, provides the ability to*) hide what actually happens; make the actor clear.
7. **Then** tune wording, warmth and rhythm.

**Stop when it reads.** A rule is a reason to *look*, not to change. If a sentence lands on
the first pass, leave it — long, or with a dash. Every edit made for a counter rather than a
reader is a regression.

### 4. Read it for machine voice
A second read, with `references/human-voice.md` open: §4 for the patterns to look for,
§6 for the passes — substance, benefit claims, shape, sentences, the product, each
language on its own. The list of patterns is dated and is kept only there, because it
goes stale: what marked machine text two years ago is now rarer in it than in people's
writing.

Two things that file says and an editor forgets:
- **A pattern is a reason to look, not to change.** A dash, a list of three or a contrast
  that the content calls for stays.
- **Spec voice is the tell an editor creates.** One clause, one fact, one length, nothing
  implicit — a pass that split every long sentence and deleted every dash has probably
  produced it.

The test: would the developer who built the thing write that line in a README?

### 5. The ordinary reader, one glance
Every line — **openings, subtitles and captions above all** — is read by someone who has
never used the product:
- **Telegraphic fragments:** *"End the day. See what moved."* → *"In the evening, see what
  you finished."*
- **A metaphor standing in for the fact:** *"Empty your head in one go"* → *"Type a list and
  get a reminder for each item."* An image may stay only if the plain fact follows in the
  same sentence.
- **Inside references:** *"Never '2 of 3'"* assumes the reader has seen the screen it argues
  with.
- **The product's own words, unexplained:** a feature name or an acronym used as if it were
  plain language.
- **A missing actor:** *"The estimates follow how long things really take"* → *"The app
  learns how long things really take you."*
- **Whole sections too:** a section about a product, or a paid part of one, opens by saying
  what it does before its cards and screenshots. The page-structure rule is in `page-builder`
  (web-track).

Read the line aloud to someone outside the project. If they ask "meaning what?", rewrite it.
Plain and slightly longer beats short and clever.

### 6. Leaks and spelling in what you edited
In the text you are editing, catch what a buyer must never see: placeholders (`N`, `TBD`,
`TODO`, `{{…}}`), raw Markdown (`**bold**`, `# `, backticks) in a plain-text store field,
stray `\r\n`. In `en-US`, American spelling (`license`, `recognize`, `canceled`, `color`),
not British — unless the locale is `en-GB`.

Whether the text agrees with the app's **other** surfaces — the profile's translation, the
other stores, the site — is the `copy-audit` skill (this track).

---

## Part C — Every language

Each sentence in a target language is written from the **meaning**, in that language's
syntax — never English word order with the words swapped. The voice rules travel with it:
hype words have equivalents in every language and are just as banned.

### Keep the versions aligned
Every locale carries the same claims in the same order, unit for unit (a bullet is one
unit). Never merge two sentences, drop one, or add one. A deliberate regional difference is
marked as such in the profile, so a reviewer knows it is intended.

Two reasons: side-by-side review only works when units correspond; and in a language nobody
on the team reads, this comparison is the **only** check.

**A count mismatch means a claim was dropped or added — never that a sentence needs
splitting or merging.** Find the missing or extra claim and fix *that*, and check which side
is wrong rather than assuming it is the translation. Reshaping a sentence that reads well so
a counter agrees is how a good paragraph becomes spec voice.

### The cold read — the source out of sight
Read the target language **alone**, as someone who never saw the English. Four things show
only that way:
1. **A verb carried over by dictionary, not by meaning.**
2. **A grammatical frame the target does not have** — an English cleft, a passive opening, a
   colon setup.
3. **A pronoun (`it`, `this`, `זה`, `הוא`) that lost its referent** in the reordering.
4. **A claim that dissolved inside a sentence** while the unit count still matches —
   compare claims *within* each unit.

**Who reads it.** The best reader is a native speaker; when the project has one, send it
and treat what they flag as a defect, not a preference. A cheaper second reader is a fresh
subagent given **only the target text** — not the English, not your reasoning — asked where
it stumbles; it is not anchored on what the writer meant. Neither replaces the other. When
no reader of a language checked it, **say so plainly** rather than reporting it as checked.
A review by a different model is `copy-review`'s (this track), and only when the user
asks for one.

### Hebrew — traps caught in real audits

How Hebrew copy is phrased — register, verbs against action nouns, connectives, address —
is `references/human-voice.md` §5. The table below is narrower: literal translations that
real audits caught.

| English → literal Hebrew | Why it fails | Natural Hebrew |
|---|---|---|
| `in place` → `במקום` / `במקומם` | reads as "instead of" | `ישירות בתיקייה המקורית, בלי לייבא עותק` |
| `This puts a row of tabs…` → `זה מניח שורת לשוניות` | literal verb, vague `זה` | `האפליקציה מוסיפה שורת לשוניות מעל…` |
| `It follows you` → `הוא הולך אחריך` | creepy, literal | `הסרגל מתעדכן אוטומטית לפי התוכנה הפעילה` |
| `hides it` → `מסלק אותו` | forceful | `מסתיר ומציג את הסרגל` |
| `keeps the way back open` → `שומר לך דרך חזרה` | literal idiom | `ואפשר לחזור אחורה אם נמחק משהו בטעות` |
| `curated index` → `מפתח אצור` | obscure | `מפתח נושאים ערוך` |
| `grounded question` → `שאלה מקורקעת` | literal jargon | `תשובה המבוססת על מקורות` |
| `vetted contributors` → `מורשים מסוננים` | sounds censored | `כותבים מאושרים` |
| `built to refuse` → `בנוי לסרב` | unnatural | `אומר בגלוי כשאין מקור` |
| `container background` → `רקע המכולה` | a shipping container | `הרקע של הווידג'ט` |
| `case-insensitive` → `ללא תלות ברישיות` | clunky | `בלי תלות באותיות גדולות או קטנות` |
| `verdict` → `פסיקה` | legal / halachic | `תוצאה (עבר / לא עבר)` |
| `login item` → `פריט התחברות` | literal OS term | `הפעלה אוטומטית בכניסה למחשב` |
| `cascade` → `קסקדה` | English in Hebrew letters | `כשמשימות המשנה מסתיימות, משימת האב מתעדכנת` |
| `two clicks deep` → `שני קליקים לעומק` | literal idiom | `דורש לפחות שתי לחיצות` |
| `live tail` → `זנב חי` | not Hebrew | `צפייה חיה בהודעות חדשות` |
| `ships a single X` → `משלחת` | literal verb | `מגיעה עם` / `כוללת` |
| `notarized` → `מנוטריזת` / `נוטריזציה` | unnatural OS jargon | `מאושרת בבדיקת אבטחה של Apple` |
| `narrow Mac apps` → `אפליקציות Mac צרות` | reads as "troubles / problems" | `כלי Mac ממוקדים` |
| `telemetry` → `טלמטריה` | technical jargon | `איסוף נתוני שימוש` |
| `encrypted container` → `מכל מוצפן` | shipping-container feel | `קובץ מוצפן` / `פורמט סגור` |

**Hebrew consistency:**
- **One term per product family**, everywhere (`לשוניות` *or* `טאבים`, `לחיצה` *or* `קליק`).
- **One form of address per listing** — not singular (`שלך`) in one line and plural
  (`שלכם`, `תוכלו`) in the next.
- **No raw English tokens** in a Hebrew sentence (`refs`, `prompt`, `Mirror`) unless it is a
  brand name or explained.
- **RTL:** isolate Latin product names and punctuation so the sentence never scrambles.

---

## Before it ships — ten gates

1. [ ] Someone who never saw the app knows what it does from the first two lines.
2. [ ] No invented claim, number or testimonial; every fact traces to the profile or code.
3. [ ] No banned word, superlative or exclamation mark, in any locale (per the voice card's *Never* line and `human-voice.md`).
4. [ ] Every jargon term, acronym or feature name is explained or replaced.
5. [ ] No placeholder, no raw Markdown in a plain-text field.
6. [ ] When the text lives on several surfaces, `copy-audit` found them in agreement.
7. [ ] Every hard rule in the app's profile is obeyed.
8. [ ] American spelling in `en-US`.
9. [ ] Each target language passed a cold read — or the report says which did not.
10. [ ] Character limits re-validated and `measure_copy.py` re-run after the edits.

---

## Report

Given when the pass ends, in the conversation, in the user's language. It reports edits;
this skill authors nothing.

- **Read** — the files edited, each with its commit; the standard applied (`PRODUCT.md`,
  the profile's hard rules, or what stood in for them); `measure_copy.py`'s output before
  and after.
- **Wrote** — no new text: each sentence it changed, before and after, by file and field
  or section.
- **Decided** — for each change, the rule it applies (a repeat cut, a compound split, a
  machine tell, a jargon term explained, a Hebrew trap); for each flagged sentence left
  alone, why it reads.
- **Sources** — the meaning of each edited sentence is the sentence that stood there; a
  fact that looked wrong is traced to the profile or the code and flagged, not rewritten.
- **Open** — languages no reader checked in a cold read, limited fields not yet validated
  again, facts flagged for the owner, and the surfaces that must be re-delivered.

When it runs inside another skill, these lines go into that skill's report. Run on its
own, the entry is appended to `<slug>/content-log.md` in the hub, or to `CONTENT-LOG.md`
at the repo root when there is no hub.

## Boundaries

- **Does not decide content.** What the product is and why it is worth using comes from the
  project's source of truth (for a studio app, `<slug>/profile.md`).
- **Does not draft a surface from nothing.** The skill that owns the surface does, and runs
  this one.
- **Preserves meaning exactly.** Every fact, number, limit, product name and caveat
  survives. A sentence that looks wrong rather than clumsy is a question for the owner —
  flag it, do not silently rewrite it away.
- **Does not change a character-limited field without re-validating** — for the App Store,
  the `app-store-metadata` skill's validator (apple-track; invoke it by name).
- **Shows the diff:** before and after for the lines that changed, not a wall of unchanged
  text.
- **Edited text must be re-delivered.** Editing the source changes nothing a user sees: store
  text goes back through its deliver skill, site text through the site's own repo and build.

## Where the pieces live

| Part | Where |
|---|---|
| The craft — this workflow, the checks, the order of edits | this file |
| What reads as human, what to show, the dated list of machine patterns, Hebrew phrasing | `references/human-voice.md` — the one home of those rules |
| The measurement | `scripts/measure_copy.py` |
| The voice — how each kind of product sounds, and how to add, change or remove a card | `references/voice-families.md` |
| Which product is in which family; a project's own card or jargon | the app's profile (`Voice family`), and the project's `PRODUCT.md` |
| Each surface's structure and limits | the skill that writes the surface |
| Which skill writes which surface, and runs this pass | the map at the end of that `PRODUCT.md` |

A rule about **how sentences work** belongs here. A rule about **what we sound like**
belongs in the project's standard. A rule about **one surface** belongs to its skill.
