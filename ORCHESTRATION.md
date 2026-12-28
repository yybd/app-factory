*English · [עברית](ORCHESTRATION.he.md)*

# Orchestration — which skills drive the others, and in what order

Most skills here do one job. A few do none of the work themselves: they decide what runs,
in what order, and check what came back. This page is about those.

**There are two.** `release-app` (shared-track) takes an app to released on every route,
and `content-flow` (writing-track) holds the order of everything a customer reads.
[Decision 6](docs/decisions/6-content-flow.md) put them in place of `launch-app` and
`prepare-app-release`, which overlapped and are gone since 0.27.0.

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

## The picture

```
release-app      the binary, the stores, direct distribution — per route
     │
     ├──► content-flow      the words, the media, privacy, the site
     │         └──► store-metadata-writer → the per-store skills
     │
     └──► ship-apple-app · play-store-ship · microsoft-store-ship
```

Each reads the state, shows what will
run, and runs only that. `content-flow` also runs alone, when copy is improved with no
release.

## `release-app` — ships, in shared-track

One orchestrator for a release, whatever each route's state. An app is rarely "new" or
"live": it is live as a direct download and new in a store, or live on Apple and gaining
Windows. So the question is asked per route, on every run.

**Step 1, on every run: read the state.** For each route — App Store, Google Play,
Microsoft Store, direct for Mac, direct for Windows, direct for Linux, the site — three
sources:

| Source | How |
|---|---|
| what the code builds | targets, build configuration, platform folders |
| what is live | the store's public record, the update feed, the page |
| what is recorded | the state file, the profile, the page file |

`plugins/shared-track/skills/release-app/scripts/read_routes.py` in the skill does the reading and changes nothing: anonymous
requests for public pages, no sign-in. A route it could not read live is classified from
the record and marked *unverified*.

Each route comes out as one of four:

| State | Meaning | What runs |
|---|---|---|
| not relevant | the code does not build for it | nothing |
| first | the code builds, nothing is live | the launch steps: name, store record, privacy URL, first presence |
| update | live, and the code is ahead | the update steps |
| conflict | two of the three sources disagree | **stop and ask** |

**A platform added to an app that already ships is a *first* route beside *update*
routes**, in one run.

**Step 2: show the table and wait.** One row per route, and under it what the fixed checks
found.

**Step 3: run.** It calls `content-flow` for every stage that carries text, in the same
mode, and the ship skills at the end.

**Checks that run on every update, whatever seems to have changed:** features against the
profile · privacy against `privacy.md` · languages · prices · compliance · `copy-audit`.

**The state file** is `<slug>/README.md` in the hub: the routes and where each stands,
what is blocking in order, decisions still open. The skill writes it as each step
closes, and closes a route in it when the route goes live — that line is what the next
run reads. A run with a *first* route needs a hub; a run of updates alone does not.

**The site is a hand-off, not a step it drives.** The site's skills load only inside the
site's repo, and a page about a new version goes live when review lets the version out.
The skill writes the state, says where to go and what to run there, and stops.

## The three that drive a short stretch

| Skill | What it drives |
|---|---|
| `store-metadata-writer` | writes a brief the owner approves, then every store's fields from it to that store's rule file, checks them and shows them for approval. The App Store's and Google Play's files go to `app-store-metadata` and `play-store-metadata`; the Microsoft Store's it writes itself, for `microsoft-store-ship` |
| `ship-apple-app` | checks everything is present, builds, calls `app-store-deliver` for the listing, uploads, submits |
| `play-store-ship` | the same for Play, with `play-store-deliver` |


## `content-flow` — ships, in writing-track

**A full run** — a new app, or a rewrite:

| | Stage | Runs | Stops for the owner on |
|---|---|---|---|
| 1 | facts | `app-identity`, `app-profile` | the name, the features, the advantages, the voice family |
| 2 | in the app | `ui-strings`, then the platform's localization skill | its brief; then the strings as shown, before a build carries them |
| 3 | the page | `page-copy` | its brief; then the page, in the language the owner chooses |
| 4 | other languages | the site's translating skill, which calls `translate-copy` for the meaning | terms proposed for the glossary |
| 5 | privacy | `privacy-scan` | what the code could not settle; any change in data practices |
| 6 | media | `appstore-media`, `apple-app-store-screenshots`, `play-store-media`, `microsoft-store-media` | the shot list, with every *Media needed* request the writers logged |
| 7 | stores | `aso-keywords` when a study is due, `store-metadata-writer`, then `app-store-metadata` and `play-store-metadata` | its brief; then each store's listing as shown |
| 8 | the site | its own skill builds from the hub | the local page |
| 9 | audit | `copy-audit` | the report; then each delivery and the deployment, by name |

Stages 2, 3, 4, 5 and 7 each end in `copy-review`, called by the writing skill itself;
`content-flow` reads the log and does not start the next stage until the newest review
entry for that text is *passed* and newer than the text.

**An update run:**

1. compare the code with the last stamp
2. classify the change
3. show which surfaces it touches, which it does not, and why
4. on a yes, run only those stages; the review check and `copy-audit` always run

| Change | README | profile | in-app strings | page + translations | privacy | media | stores | site |
|---|---|---|---|---|---|---|---|---|
| a feature added or removed | ✓ | ✓ | if it has words | ✓ | if it touches data | if it shows on screen | ✓ | ✓ |
| a new platform | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| a new language | — | ✓ | ✓ | a new translation | — | if the screen is translated | ✓ | ✓ |
| the name | ✓ | — | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| a price | — | ✓ | if the app shows it | — | — | if a caption shows it | ✓ | ✓, through `price-sync` |
| a permission, library or server | — | if it changes the privacy stance | the permission prompt | if mentioned | ✓ | — | the privacy label | ✓ |
| a bug fix | — | — | — | — | — | — | release notes | — |
| a design change | — | — | — | — | — | ✓ | screenshots | screenshots |

The same map, with how to tell each class from a diff, ships with the skill as
`plugins/writing-track/skills/content-flow/references/impact-map.md`.

## Where a review happens, and who sends it

**One skill sends a text to review: `copy-review`.** No orchestrator does, and no writer
does it by itself.

| Called by | When |
|---|---|
| `ui-strings` | after the wording of the strings inside the app |
| `store-metadata-writer` | after the store listing text |
| `page-copy` | after the words of the app's page |
| `translate-copy` | after every translation, on any of the three |
| `privacy-scan` | after the privacy text |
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
| `web-seo` — the technical audit, the gate before a publish, the weekly live check | `content-planner` — the backlog, the competitor read, the brief |
| `seo-measure` — the 28-day reading, the target, the verdict | |
| `copy-audit` — do the surfaces still agree | `article-writer` — the article, into wherever the site keeps its sources |
| the reviews responders | the site's own skill — builds it |
| `price-sync` | `announce` — the posts |
