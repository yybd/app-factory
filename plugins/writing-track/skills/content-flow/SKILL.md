---
name: content-flow
description: >-
  Drive everything an app says about itself, from the code to the live page, in one order:
  README, profile, the strings inside the app, the page and its translations, the privacy
  text, media, the store listings, the site, and the audit that compares them. Run it in
  full for a new app or a rewrite; run it as an update after a release, and it compares the
  code with what each text was derived from, says which texts the change touches and which
  it does not, and runs only those. Use when the user wants an app's content written or
  brought up to date end to end, asks what has to change after a new version, feature,
  platform, language, price or name, or asks where the content stands: "תעדכן את כל התוכן
  של האפליקציה", "מה צריך לעדכן אחרי הגרסה", "תעביר את האפליקציה בזרימת התוכן", "איפה
  התוכן עומד", "נוספה פלטפורמה". It sequences other skills and writes no copy itself; it
  does not build, sign, upload or submit, and it never sends a text to another model —
  `copy-review` does, when the owner says so.
---

# Content flow — one order for everything an app says

An app says what it is in eight places, and each is written by a different skill, in a
different repo, on a different day. Nothing breaks when they drift: the store promises a
feature the page never mentions, the page quotes a price the store dropped, a translation
describes last year's app. This skill does not write any of it. It knows the order, knows
what each text was derived from, and after a change says exactly which texts are now
behind — and why the others are not.

## Prerequisites

- **Tools:** `git`, to compare the app's code and the hub with the commits recorded in each
  file's stamp. Nothing else of its own; every stage runs another skill's tooling.
- **Credentials:** none held here.
- **Hub (`$APP_HUB`):** required for more than one surface — the stamps, the content log and
  the page live in `<slug>/`. Without a hub it runs what works in the app's own repo —
  `app-identity`, `ui-strings`, `page-copy`, `privacy-scan`, and each store's metadata
  skill directly — and says which stages it cannot run: `app-profile` and
  `store-metadata-writer` need a hub, so without one there is no profile, no brief, and
  nobody writes the Microsoft Store's text.
- **Other tracks:** `app-identity`, `app-profile`, `ui-strings`, `store-metadata-writer`,
  `privacy-scan`, `price-sync` (shared-track); the media, keyword and listing skills of
  apple-track and android-track; `microsoft-store-media` and `microsoft-store-ship`
  (windows-track), which make the third store's pictures and send its listing;
  `linux-direct-distribution` (linux-track), which puts the direct channel's notes in a
  Linux update; the localization skill of each platform; a site's own building and
  translating skills, which load only inside the site's repo.

## Three rules it holds every stage to

1. **Every stage reports before the next begins** — what it read, wrote, decided, where
   each sentence comes from, what is open (`docs/contracts/content.md`). A stage that ends
   without a report has not ended.
2. **A text moves on only when its newest review entry is *passed* and newer than the
   text.** This skill does not review and does not send anything to review; it reads the
   content log, and stops when the entry is missing, stale or *back to*.
3. **Nothing leaves the machine without a yes for that thing.** A store delivery, a site
   deployment, a post — each is asked for by name, at its own stage.

## Start: read the state, then say which run this is

Read, and show as one table — surface, file, derived from, at which commit, last review:

- the app's repo: its `HEAD`, version and build number, and what platforms it builds;
- every stamped file under `<slug>/`: `profile.md`, `site/page.md` and each
  `page.<lang>.md`, `glossary.md`, `privacy.md`, `store/` with its `brief.md`, and the record the site keeps of the page file it
  last copied, where it keeps one;
- `<slug>/content-log.md`: the newest entry per text.

| What it finds | The run |
|---|---|
| no profile, or no page | **full** |
| stamps present, and the code has moved since | **update** |
| stamps present, the code has not moved | nothing to do — say so, and offer `copy-audit` |
| the owner asks for a rewrite | **full**, from the stage they name |

## A full run

| | Stage | Runs | Stops for the owner on |
|---|---|---|---|
| 1 | facts | `app-identity`, then `app-profile` | the name, the features, the advantages, the voice family |
| 2 | in the app | `ui-strings`, then the platform's localization skill | its brief (platforms, glossary); then the strings as shown — before a build carries them |
| 3 | the page | `page-copy` | its brief; then the page, in the language the owner chooses |
| 4 | other languages | the site's translator, which calls `translate-copy` | terms proposed for the glossary |
| 5 | privacy | `privacy-scan` | what the code could not settle; any change in data practices |
| 6 | media | `appstore-media`, `apple-app-store-screenshots`, `play-store-media`, `microsoft-store-media` | the shot list, which includes every *Media needed* request the writers logged |
| 7 | stores | `aso-keywords` when a study is due, then `store-metadata-writer`, then `app-store-metadata` and `play-store-metadata` | its brief; then each store's listing as shown |
| 8 | the site | the site's own skill builds from the hub | the local page, before anything is deployed |
| 9 | audit | `copy-audit` | the report; then, separately, each delivery and the deployment |

**Stage 7 covers every store the app is released in.** `store-metadata-writer` writes all
of them from one brief. The App Store's and Google Play's files are then stored and
checked by their metadata skills; the Microsoft Store has no such skill, so the writer
writes those files itself and `microsoft-store-ship` sends them.

**The three writers work the same way**, and this skill waits at each of their stops: a
brief the owner approves, the text, the checks, the text shown for approval, and for each
correction the question whether it is one sentence or a rule.

**Why this order.** The page is written before the media, because media is shot to prove
what the page says. The store text is written after the media, because it quotes the
screenshots. A *Media needed* request that the store writer raises at stage 7 goes back
to stage 6 before the listing is shown. Privacy is scanned before the stores, because a listing links to it. The
in-app strings come first of the three texts, because the store and the page use the
words that are on the buttons.

**A full run on an app that is already live keeps what was decided.** The name and the
subtitle stay as `app-identity` decided them with the owner; the keyword fields change
only as recorded experiments in `aso-keywords`; the app's glossary keeps its approved
terms, and `translate-copy` writes against it. Everything else is written again.

**Stages 2, 3, 4, 5 and 7 each end in `copy-review`**, called by the writing skill itself.
Before starting the next stage, read the log (rule 2).

**Stage 8 happens in another repo.** A site's skills load only inside the site. Stop,
name the repo, the site's own command that copies the page from the hub, and what
the page file's commit is. Do not write into the site from here.

## An update run

### 1. Compare
For each stamped file: has a file it was `derived_from` moved since the recorded commit?
Has the app's code moved since `app_commit`? List the commits and the files they touched.

### 2. Classify the change
Read the diff, not the commit messages. `references/impact-map.md` has the classes and
how to tell each from the code: a feature added or removed, a new platform, a new
language, the name, a price, a permission or library or server, a bug fix, a design
change. One release is usually several.

**A platform is checked every time, not assumed.** What the code builds is compared with
what the profile says it ships on. A platform the code now builds and the profile does not
list is a *new platform* however small the diff, and it touches every surface.

### 3. Show the plan, and wait
Three lists, before anything runs:

- **Will run** — each stage the map marks, and the change that marks it.
- **Will not run** — each stage left alone, and why it is still true.
- **Cannot tell** — a diff the map does not classify. Ask; do not guess towards less work.

### 4. Run only those stages
In the order of the full run. Each skill is told what changed, so it rewrites the
sections the change touches and leaves the rest byte for byte.

### 5. Always, at the end
- the review check (rule 2) on every text that changed;
- `copy-audit` across all surfaces, changed or not — the point of an update is that the
  untouched ones are still true;
- the stamps: every file that was rewritten carries the new commit; every file left alone
  is listed as *checked, unchanged* in the log, so the next run does not ask again.

## Report

Given at the end of every run and at every stop, in the conversation, in the owner's
language; the same entry is appended to `<slug>/content-log.md` (`CONTENT-LOG.md` at the
repo root when there is no hub). `references/content-log-template.md` is the file's shape.

- **Read:** the state table — each surface, what it was derived from and at which commit —
  and, on an update, the commits compared.
- **Wrote:** nothing of its own but the log entry. For each stage: the skill that ran and
  the files its report names.
- **Decided:** which run this was; on an update, how each change was classed and which
  stages that put in and left out; each stage skipped and why.
- **Sources:** the report of each skill it drove, by its heading in the log.
- **Open:** the stage it stopped at and what it waits for; reviews that applied and did not
  run; every delivery and deployment not yet asked for; the next repo and first command.

## Boundaries

- **It writes no copy** and edits no text. A sentence that is wrong goes back to the skill
  that owns it.
- **It sends nothing to review**, and nothing to another model.
- **It does not deliver, deploy or post.** It reaches the stage, says what is ready, and
  the owner asks for each by name.
- **It does not build or ship the app.** A release — version, build, signing, submission —
  is `release-app`'s (shared-track). **It owns when; this skill owns the texts.** It calls
  this skill at each step that carries text — a full run for a route released for the
  first time, an update run for a live one — and takes the build and the sending from
  there. Called on its own, this skill ends at texts that are ready and sends nothing.
- **It does not cross into a repo whose skills are not loaded.** It stops and says where
  to continue.
