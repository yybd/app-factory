*English · [עברית](ORCHESTRATION.he.md)*

# Orchestration — which skills drive the others, and in what order

Most skills here do one job. A few do none of the work themselves: they decide what runs,
in what order, and check what came back. This page is about those.

**Part 1 is what ships today. Part 2 is what [decision 6](docs/decisions/6-content-flow.md)
replaces it with, and is not built yet.** When it is, Part 1 goes and Part 2 loses its
heading.

For the sequence a single app follows, see [APP-LIFECYCLE.md](APP-LIFECYCLE.md); for who
owns which topic, [SKILLS.md](SKILLS.md).

---

## Three things every orchestrator here does

1. **It writes no copy and builds nothing.** It runs the skill that owns each step and
   reads the result.
2. **A move between repos is a stop.** A site's skills load only inside the site, the
   build only exists in the app's repo. The orchestrator writes the state, says where to
   go, and continues there. It never writes into another repo from outside.
3. **Nothing leaves without an explicit yes** — a store submission, a site deploy, a post.

---

# Part 1 — today

## Two levels

```
launch-app             a first release      ┐
                                             ├─ drive the skills below
prepare-app-release    version N+1          ┘

store-metadata-writer  → app-store-metadata · aso-keywords · play-store-metadata
ship-apple-app         → app-store-deliver
play-store-ship        → play-store-deliver
```

## `launch-app` — an app that has never shipped

**How it works.** It reads a state file at the start of every run and writes it at every
stage boundary: `<slug>/README.md` in a hub, `LAUNCH.md` in the app's repo without one. A
launch crosses repos and days, and that file is the only thing that survives a session.

**It settles the routes before the stages.** From the `Distribution` line of the profile it
decides which of four routes the app is on — App Store, Google Play, direct download for
macOS, direct download for Windows — and the stage list follows from the answer.

| | Stage | Where the session stands | Skill |
|---|---|---|---|
| 0a | identity | the app's repo | `app-identity` |
| 0b | profile | anywhere | `app-profile` |
| 1 | the binary | the app's repo | the platform's track |
| 2 | the privacy URL (store routes) | the site, or anywhere | the site's own skill |
| 3 | media | the app's repo | `appstore-media` · `play-store-media` |
| 4 | store copy, then a consistency check | anywhere | `store-metadata-writer` → `copy-audit` |
| 5 | ship | the app's repo | `ship-apple-app` · `play-store-ship` |
| 6 | site presence | the site | the site's own skill |
| 7 | after | anywhere | `web-seo` · the reviews responders |

On a direct route, 4 and 5 are replaced by `macos-direct-distribution` →
`notarize-and-distribute`, or `windows-direct-distribution`, and stage 6 is the release.

## `prepare-app-release` — an app that already ships

**How it works.** It stands in the app's repo, reaches the hub by path, and hands the
site off. Seven steps, each feeding the next:

1. identity — a check that the README still matches what shipped
2. compliance — before the build, because its findings change the project
3. media — only when the interface changed
4. version — read from the project file, never from notes
5. copy and metadata, then `copy-audit` when more than one surface changed
6. build, upload, publish
7. deliver the listing

## The three that drive a short stretch

| Skill | What it drives |
|---|---|
| `store-metadata-writer` | writes the store-neutral copy from the profile, then hands each store's files to `app-store-metadata`, `aso-keywords` and `play-store-metadata` |
| `ship-apple-app` | checks everything is present, builds, calls `app-store-deliver` for the listing, uploads, submits |
| `play-store-ship` | the same for Play, with `play-store-deliver` |

## What this arrangement does not cover

- **The site is a hand-off, not a stage anyone drives.** Both orchestrators end at "now run
  the site's skill".
- **A page's words have no step.** They are written while the page is built.
- **"First" or "update" is asked once, of the app.** An app live as a direct download and
  new on a store fits neither orchestrator.
- **After release nothing is driven.** Reviews, prices and search run on request.

---

# Part 2 — planned (decision 6, not shipped)

## The picture

```
release-app      the binary, the stores, direct distribution — per route
     │
     ├──► content-flow      the words, the media, privacy, the site
     │         └──► store-metadata-writer → the per-store skills
     │
     └──► ship-apple-app · play-store-ship · microsoft-store-ship
```

Two orchestrators instead of two that overlap. Each reads the state, shows what will
run, and runs only that. `content-flow` also runs alone, when copy is improved with no
release.

## `release-app`

Replaces `launch-app` and `prepare-app-release`.

**Step 1, on every run: read the state.** For each route — App Store, Google Play,
Microsoft Store, direct for Mac, direct for Windows, the site — three sources:

| Source | How |
|---|---|
| what the code builds | targets, build configuration, platform folders |
| what is live | the listing pulled from the store, the update feed, the page |
| what is recorded | the state file, the profile, the stamps |

Each route comes out as one of four:

| State | Meaning | What runs |
|---|---|---|
| not relevant | the code does not build for it | nothing |
| first | the code builds, nothing is live | the launch steps: name, store record, privacy URL, first presence |
| update | live, and the code is ahead | the update steps |
| conflict | the record and the live state disagree | **stop and ask** |

**A platform added to an app that already ships is a *first* route beside *update*
routes**, in one run.

**Step 2: show the table and wait.** One row per route, and under it what the fixed checks
found.

**Step 3: run.** It calls `content-flow` for every stage that carries text, in the same
mode, and the ship skills at the end.

**Checks that run on every update, whatever seems to have changed:** features against the
profile · privacy against `privacy.md` · languages · prices · compliance · `copy-audit`.

## `content-flow`

**A full run** — a new page, or a rewrite:

| | Runs | Stops for the owner on |
|---|---|---|
| 1 | `app-identity`, `app-profile` | the name, the features, the advantages |
| 2 | `page-copy`, `writing-style` | — |
| 3 | the site's translating skill, which calls `translate-copy` for the meaning | — |
| 4 | checks that `copy-review` ran on 2 and 3 (below) | the findings, and the owner's own language |
| 5 | `privacy-scan` | any change in data practices |
| 6 | `appstore-media`, `play-store-media` | the shot list |
| 7 | `store-metadata-writer` | — |
| 8 | the move to the site: its skill builds from the hub | the local page |
| 9 | `copy-audit` | the report, then the deploy |

**An update run:**

1. compare the code with the last stamp
2. classify the change
3. show which surfaces it touches, which it does not, and why
4. on a yes, run only those stages; 4 and 9 always run

| Change | README | profile | page + translations | privacy | media | stores | site |
|---|---|---|---|---|---|---|---|
| a feature added or removed | ✓ | ✓ | ✓ | if it touches data | if it shows on screen | ✓ | ✓ |
| a new platform | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| a new language | — | ✓ | a new translation | — | if the screen is translated | ✓ | ✓ |
| the name | ✓ | — | ✓ | ✓ | ✓ | ✓ | ✓ |
| a price | — | ✓ | — | — | if a caption shows it | ✓ | ✓, through `price-sync` |
| a permission, library or server | — | if it changes the privacy stance | if mentioned | ✓ | — | the privacy label | ✓ |
| a bug fix | — | — | — | — | — | release notes | — |
| a design change | — | — | — | — | ✓ | screenshots | screenshots |

## Where a review happens, and who sends it

**One skill sends a text to review: `copy-review`.** No orchestrator does, and no writer
does it by itself.

| Called by | When |
|---|---|
| `ui-strings` | after the wording of the strings inside the app |
| `store-metadata-writer` | after the store listing text |
| `page-copy` | after the words of the app's page |
| `translate-copy` | after every translation, on any of the three |
| **the owner** | at any point, on any text — a file, a page, a listing, a sentence |

What it runs:

| Review | Who | Started by |
|---|---|---|
| facts against the code — a store listing and a page; not strings, which claim nothing | a fresh subagent with the repo | `copy-review`, always |
| cold read: what it does, who it is for, what it runs on, what it costs, what it cannot do | a small model that sees only the text | `copy-review`, always |
| style, and the owner's language read as a native — a new text or a large rewrite | a model of another family | **the owner** |
| a language the owner does not read — a new language | another model translates it back, and the two are compared | **the owner** |

**A skill never starts a cross-model review on its own.** `copy-review` stops, says which
of the two it recommends for this text and why, and waits; for a small update it
recommends neither. Asked for one — or called by the owner directly, which is the same
thing — it goes through whatever the owner has installed for that model: the Antigravity
skills for Gemini, another vendor's own command-line tool. That tool's terms are the
owner's decision, which is why the ask is theirs every time. When the owner declines, a
fresh subagent with the `writing-style` checklist stands in, and the log records that the
review stayed inside one model family.

It reports into `<slug>/content-log.md` and rewrites nothing; the skill that wrote the
text fixes it. One round; a second only for a critical finding. A disagreement about a
fact is settled in the code; a disagreement about wording, by the owner.

**What `content-flow` does about it:** it checks that each text has a review entry before
the next stage starts — the in-app strings before the build, the page before media is
shot, the store listing before it is delivered — and stops when one is missing.

## After release

No orchestrator. Two groups, run on request or on a schedule:

| Review and measurement | More content |
|---|---|
| `web-seo` — the technical audit | `content-planner` — the brief |
| `seo-measure` — the reading against the target | `article-writer` — the article, into the hub |
| `copy-audit` — do the surfaces still agree | the site's own skill — builds it |
| the reviews responders | `announce` — the posts |
| `price-sync` | |
