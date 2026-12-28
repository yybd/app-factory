---
name: release-app
description: >-
  Take an app to released on every route it ships on — App Store, Google Play, Microsoft
  Store, direct download for Mac, Windows and Linux, and the site — whether a route is
  new or already live. Use when the user says "release the app", "launch my app", "publish it
  for the first time", "prepare the app for release", "ship a new version", "what's left
  before release", "add Windows / Android to the release" ("שחרר את האפליקציה", "תשיק את
  האפליקציה", "הכן את האפליקציה להפצה", "גרסה חדשה", "מה נשאר לפני השחרור"). On every run
  it first reads where each route stands from three sources — what the code builds, what
  is live, what the hub records — shows the table, and runs only the steps each route
  needs: the launch steps for a first route, the update steps for a live one, both in
  one run for an app that is live in one place and new in another. It sequences the
  other skills and keeps the state file; it does NOT write copy, capture media, build or
  upload itself, and it never submits or deploys without the owner's yes.
---

# Release an app — every route, first or update, from one reading of the state

> **Conversational language:** talk to the user in the `conversational language` set in
> the hub `DATA.md` (`$APP_HUB/DATA.md`); fall back to the language the user writes in.

An app is rarely "new" or "live". It is live as a direct download and new in a store, or
live on Apple and gaining Windows. So this skill does not ask which kind of release this
is: it reads each route, and the answer may differ per route.

## Prerequisites

- **Tools:** Python 3 for `scripts/read_routes.py` (standard library only). Everything
  else — the build, the upload, the validators — belongs to the skills it drives.
- **Credentials:** none held here. Reading the state signs in to nothing: the store
  checks are anonymous requests for public pages. The shipping skills own theirs.
- **Hub (`$APP_HUB`):** optional for a run in which every route is an *update* — the
  code and the stores give the state, and each owning skill falls back to the repo's
  own tree. **Required as soon as one route is *first*:** the state file is
  `$APP_HUB/<slug>/README.md` and the profile there decides what is launched. With a
  first route and no hub, stop before any step and name
  `python3 factory/init_hub.py --create` (its shape is `docs/contracts/hub.md`).
- **Other tracks:** `content-flow`, `copy-audit` (writing-track); `app-identity`,
  `app-profile`, `privacy-scan`, `store-metadata-writer`, `price-sync` (this track);
  `app-store-review-compliance`, `appstore-media`, `apple-icon-generator`,
  `ship-apple-app`, `app-store-deliver`, `macos-direct-distribution`,
  `notarize-and-distribute` (apple-track); `play-store-compliance`, `play-store-media`,
  `android-icon-generator`, `play-store-ship`, `play-store-deliver` (android-track);
  `windows-direct-distribution`, `microsoft-store-media`, `microsoft-store-ship`
  (windows-track); `linux-local-build`, `linux-direct-distribution` (linux-track); `web-seo` and `seo-measure` (web-track); the `$SITE` repo's own skill for the site.
  A track that is not enabled removes its routes from the run, and the table says so.

## Step 1, on every run: read the state

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/release-app/scripts/read_routes.py --repo <app repo> --slug <slug>
```

It changes nothing. For each of the seven routes it reads three sources:

| Source | What it reads |
|---|---|
| **what the code builds** | Xcode targets and their platforms, Sparkle, an Android application module, Expo's identifiers, a Tauri or electron-builder bundle, an NSIS script, an MSIX manifest, a Tauri config for Linux or a deb or AppImage target |
| **what is live** | the App Store's public lookup by bundle id; the Play listing page; the Microsoft Store catalogue by Store ID; the download or update feed at its URL; the page at its URL |
| **what is recorded** | the state file's `Routes` line; the profile's `Distribution` line; `site/page.md` |

and gives each route one of four states:

| State | Means | What runs |
|---|---|---|
| **not relevant** | the code does not build for it, nothing is live, nothing names it | nothing |
| **first** | the code builds for it, nothing is live | the launch steps |
| **update** | the code builds for it, something is live | the update steps |
| **conflict** | two sources disagree | **stop and ask** |

The usual conflicts, and what each one is:

- **Live, and the record says it is not** — the state file was not closed when the route
  went live. Ask; on a yes, close the route in the file (below) and treat it as *update*.
- **The record says live, and nothing answers** — a URL moved, an app was removed, or
  the record was written ahead of the fact. Do not treat it as *first* without asking: a
  second listing for the same app is the cost of guessing.
- **Named in the profile, no code for it** — a route that was planned, or code that
  lives in another repo. Ask which.
- **Live, and the code does not build for it** — a platform dropped from the code, or
  the wrong repo.

A row marked *unverified* could not be read live (no URL recorded, no network): it was
classified from the record alone. Say so in the table, and look for yourself — the store
page, the URL — before a step that depends on it. **The script's reading of the code is
a first pass, not a verdict**: a route it missed, or one it found in a sample project,
is corrected in the table before the owner sees it, with the reason.

**Read the profile's `Distribution` line, not the document.** A profile compares the app
with its competitors and is full of other people's store links; only that line names
the app's own routes, and the script reads only it.

## Step 2: show the table, and wait

One row per route: its state, the evidence for each source in a few words, and the steps
that state selects. Under the table, what the fixed checks found (below). Then stop for
the owner's word. Nothing in step 3 starts before it, and a *conflict* row is settled
first.

When the hub has no state file and a route is *first*, create it from
`references/state-file.md` before anything else, with the `Routes` line as the table
read it.

## Step 3: run only what each route needs

### The steps, and which state runs them

| | Step | Where the session stands | Skill | first | update |
|---|---|---|---|---|---|
| 0a | identity — the name, the feature list, the README | **app repo** | `app-identity` | settle the name | check the README still matches what ships |
| 0b | profile — the source of every text, and the voice family | anywhere | `app-profile` | write it | only when a feature, platform or price changed |
| 0c | the words inside the app | **app repo** | `ui-strings` → the platform's localization skill | ✓ | when a string changed |
| 1 | compliance — what changes the project before it is built | **app repo** | `app-store-review-compliance` · `play-store-compliance` | ✓ | ✓ |
| 2 | the binary's one-time setup — credentials, signing, the direct target and its updater, the icon | **app repo** | the platform track; `macos-direct-distribution` · `windows-direct-distribution` · `linux-direct-distribution` | ✓ | — |
| 3 | the store record and the privacy URL the store demands | the app repo, then **$SITE** or any host | `privacy-scan` → the site's own skill | ✓, before anything is submitted | when data practices changed |
| 4 | media — captured from a running build | **app repo** | `appstore-media` · `play-store-media` · `microsoft-store-media` | ✓ | only when the screen changed |
| 5 | version — read from the project file, never from notes | **app repo** | — | ✓ | ✓ |
| 6 | the listing, for every store on the run, then the audit | anywhere | `store-metadata-writer` → the per-store skills → `copy-audit` | ✓ | what changed, and the release notes |
| 7 | build, upload, deliver | **app repo** | `ship-apple-app` · `play-store-ship` · `microsoft-store-ship` · `notarize-and-distribute` · `windows-direct-distribution` · `linux-local-build` then `linux-direct-distribution`; `app-store-deliver` · `play-store-deliver` for a listing-only change | ✓ | ✓ |
| 8 | the page's words, then the site | the hub, then **$SITE** | `page-copy` → the site's own skill | a first presence | what the release changed, live when the version is |
| 8b | the version beside each download link on the site | **$SITE** | the site's own `versions` command (below) | ✓ | ✓, on every update, also when no text changed |
| 9 | after | anywhere | `web-seo` (the new page: sitemap, inbound link, the live check) · the reviews responders · `price-sync` · the search reminder below | ✓ | ✓ |
| 10 | close the route in the state file | the hub | this skill | ✓ | — |

**Step 8b runs whenever a version goes live, on any route.** A site can show the version
beside its download links, read from what is live. When `$SITE` is set and offers the
command, this compares the two and changes nothing:

```bash
if [ -n "${SITE:-}" ] && grep -q '"versions"' "$SITE/package.json" 2>/dev/null
then npm --prefix "$SITE" run --silent versions -- --check
else echo "no site to update"; fi
```

When it says the site is behind, show the lines and ask; on a yes, the site's own publish
command refreshes the numbers and publishes, from a session that stands in `$SITE`. A
store route waits for review, so write *the site waits for <version> to go live* in the
state file, and run 8b when step 1 next finds it live. No site, or a site without the
command: say so and move on. What a site has to offer is in `docs/contracts/site.md`.

**Step 9 ends with the search reminder**, where the site has a search record:
`seo-measure`'s `seo_state.py due`, run from the site's repo. It prints how old the last
reading and the last live check are. Nothing runs on a schedule, so this line in the run's report is how a due reading
gets noticed; taking it is `seo-measure`'s, and never part of a release. Where
`web-track` is not installed, say so in one line and move on.

**A platform added to an app that already ships is a *first* route beside *update*
routes, in one run.** The shared steps (0a, 0b, 5) run once; the new route gets 2, 3 and
a first listing while the live ones get only what changed.

**Every step that carries text is `content-flow`'s** (writing-track): a full run for a
*first* route, its update run otherwise. It holds the order of the writers, waits at
each brief and each text shown for approval, and reads the reviews. This skill calls it
at 0b, 0c, 6 and the first half of 8, in the mode the route's state selects, and keeps
what `content-flow` does not do: the binary, the privacy URL going live, the sending,
the state file. Where writing-track is not enabled, the skills in the table are called
directly.

### What the route changes

- **A store route** needs step 3 before step 7: no store accepts a submission without a
  privacy URL that opens. The privacy page needs no media, so run it early, beside the
  binary.
- **A direct route alone** has no listing and no submission: step 6 is skipped, and
  step 8 is the release itself — the page carries the download link and every
  constraint that has to sit beside it. A direct Windows build signed without
  Authenticode is warned about by SmartScreen on first run; say so beside the link, and
  in the state file. A direct Linux route is two packages with two update paths — a deb
  that announces a newer version and an AppImage that updates itself — and the page
  names the oldest system each starts on and which architecture is which.
- **A direct route beside a store** keeps step 6 for the store.
- **Stores review on their own clocks.** Release them together only when the owner wants
  that; nothing technical requires it.

### Order that is not negotiable

- **0a before 0b before everything.** Every later field quotes the name; a name changed
  at step 6 invalidates the listing, the captions and the page at once.
- **1 before the build.** Compliance changes the project — a target API level, a
  permission, a privacy string. Finding it after archiving means archiving twice.
- **4 before 6, and before 8 when the site presence is a page.** Copy quotes the
  screenshots, and a page embeds them. When no screen changed, the two are independent.
- **5 before 6.** The changelog's folder is named after the build number, and the
  changelog for this build must exist before the upload.
- **`ship-apple-app` runs `app-store-deliver` itself** after the upload; do not run it a
  second time.

### Checks that run on every update, whatever seems to have changed

A release that "only fixes a bug" is where the others drift. Each is its owner's check,
run and reported under the table in step 2:

| Check | Owner |
|---|---|
| features in the code against the profile | `content-flow`'s update run |
| what the code collects against `privacy.md` | `privacy-scan` |
| the languages the app ships against the listing's and the page's | `content-flow` |
| every place a price is written | `price-sync` |
| store rules for this build | the compliance skill of each store |
| the profile, the stores and the site against each other | `copy-audit` |

**Support contact in the app, on the site and in every store, per `DATA.md`**
(`### support mail`): the compliance scan reports the in-app side, the metadata
validators the store side, the site's own skill the page. The address is read from
`DATA.md`, never written here.

## The state file

```
$APP_HUB/<slug>/README.md
```

It answers one question: **what is the next unblocked step**, per route. A release
crosses repos and days; this file is the only thing that carries it across the gaps,
and it sits in the hub because that is the one tree every repo reaches by path. Its
shape is `references/state-file.md`.

- **This skill writes it, as each step closes, in the session that closed it.** A step
  that closed and was not recorded is a step that will be redone.
- **What is in it:** the routes and where each stands, what is blocking in order,
  decisions still open, traps that already cost time on this app.
- **What is not:** copy, the version, the live listing text, general rules. If it
  changes when you ship, it does not belong in the profile either: status goes here.

### Closing a route

When a *first* route goes live, in the file and not only in the conversation:

1. Fold that route's blockers into *What exists*, wording intact.
2. Write the fact on the `Routes` line: `App Store: live since <date> · <URL>`. Step 1
   reads this line on the next run.
3. Keep *Known traps for this app*: it is the part that stays true.

Routes close separately. A file whose every route is live keeps its notes and loses its
blocking list; the next run reads it as *update* everywhere.

## At every hand-off

A release alternates between the app's repo and the site's, and the skills of each load
only inside it.

1. **Write the state file** — the step that closed, and the first blocker now.
2. **Say plainly what remains and where** — the repo, and the skill to run there, as a
   line that can be pasted.
3. **Do not reach into the other repo.** A path written from outside bypasses the skill
   that owns it, and the boundary guard refuses it on purpose.

The site's page for a new version goes live when the version does, which review
decides, hours to days later. That is a hand-off with a precondition, not a step to run
now.

## Report

Said in the conversation, in the owner's language, at the end of every session.

- **Read** — the table from step 1: per route what the code builds, what is live and
  what was recorded; the version and build number as read from the project file.
- **Wrote** — the state file (the step closed, the first blocker, a route closed); the
  version bump; what each skill driven this session wrote, by repo.
- **Decided** — each route's state, and each row corrected by hand and why; how a
  conflict was settled, in the owner's words; each step skipped and why.
- **Sources** — the reports of the skills driven this session, each by its content-log
  entry; nothing they reported is restated from memory.
- **Open** — the first blocker now, per route, and who clears it; rows still
  unverified; the site leg with its precondition.
- Every repo that got a commit, and whether each was pushed.
- The next session's repo and first command, literally.
- **Review is a wait, not a step.** No store exposes a status worth polling; the honest
  signal is the store page.

The same entry is appended to `<slug>/content-log.md` in the hub, or to `CONTENT-LOG.md`
at the root of the app's repo when there is no hub.

## Boundaries

- **It sequences; it does not do.** Copy, media, compliance fixes, the build and the
  upload each belong to the skill named at that step. When this skill starts writing
  listing text or capturing a screen, it is in the wrong place.
- **It does not submit, publish or deploy on its own.** A store submission and a site
  deploy are the owner's decisions, asked for by name each time.
- **It does not decide a conflict.** It shows the three sources and asks.
- **It does not order the texts.** `content-flow` owns which text is written when, and
  can run alone when copy is improved with no release.
- **A first route needs a hub.** It does not fall back to a file in the app's repo.

## Related
- `APP-LIFECYCLE.md` and `ORCHESTRATION.md` (factory root) — the map, and who calls whom.
