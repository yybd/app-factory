*English · [עברית](6-content-flow.he.md)*

# 6 — one path for content, from the app's code to the site

**Type:** a decision, with the plan that follows from it. **Status:** decided by the owner
on 2026-12-27. Built so far: the content contract and a Report section in every skill,
`writing-track`, `page-copy`, `translate-copy`, `copy-review`, `privacy-scan` and
`content-flow`. Not built: `release-app`, the split of `seo-strategist`, the two renames.
**Dated.** Where this disagrees with the skills as they ship, the skills are right. How the copy skills divide the work today is kept in
[docs/maintenance/2-copy-system.md](../maintenance/2-copy-system.md).

---

## What prompted it

The owner's complaint: many of the studio's product pages do not tell a visitor exactly
what the app does. A read of the whole path, from an app's README to its page, found why.

1. **A product page's words have no source.** The profile carries five short strings. The
   dozens of strings a page needs — the problem, how it works, the feature blocks, the
   limits — were written by the site's page-building skill straight into the site's
   translation files, with no source in the hub, no approval step and no review.
2. **No skill owned the question "does this page say what the app does".** `writing-style`
   judges wording; `copy-audit` judges agreement.
3. **The site was edited directly.** `copy-audit`, run against the site, reported about 60
   places where a card, a meta description or a hero no longer matched the profile.
4. **The media was store media.** Screenshots sized and captioned for a store were reused
   on pages, with nothing tying a claim on the page to the shot that proves it.
5. **`writing-style` did not load where pages are written.** It sits in `shared-track`;
   11 site repos enable `web-track` and `design-track` only.
6. **"First launch" and "update" were treated as a property of the app.** They are a
   property of each distribution route: an app can be live as a direct download and new
   on a store in the same run, and neither orchestrator fits it.

## The decision

### Ten rules

1. **The code settles facts.** A disagreement about what the app does is closed in the
   source, not between documents.
2. **Every text has one source and one owner.** Everything else is derived.
3. **All content is written in the hub.** The site and the stores receive a copy.
4. **A site's own skills build and ship; they do not write about an app.** A missing
   sentence is added in the hub and derived again.
5. **Every skill reports what it did** — in the conversation and in a log, with the source
   of each main sentence.
6. **Every derived file carries a stamp:** which source, at which commit, it came from.
7. **A reviewer reports and does not rewrite.** The skill that wrote the text fixes it.
8. **Nothing leaves without an explicit yes:** a store submission, a site deploy, a post.
9. **An update reads the world, not its memory:** what the code builds, what is live,
   what is recorded.
10. **Each language is written from the meaning,** not translated from the source.

### The source layers

| # | What | File | Where | Owner |
|---|---|---|---|---|
| 0 | facts | the code | the app's repo | — |
| 1 | name, subtitle, ranked features | `README.md` | the app's repo | `app-identity` |
| 2 | facts, positioning, market, short strings | `profile.md` | hub | `app-profile` |
| 3 | the full words of the app's page | `site/page.md` | hub | `page-copy` *new* |
| 4 | the page in each other language | `site/page.<lang>.md` | hub | the site's translating skill, through `translate-copy` *new* |
| 5 | one term per language, for the app, the stores and the site | `glossary.md` | hub | `translate-copy` *new* |
| 6 | the app's data practices | `privacy.md` | hub | `privacy-scan` *new* |
| 7 | which shot proves which claim | `site/media-plan.md` | hub | `appstore-media` |
| 8 | store listing text | `store/` | hub | `store-metadata-writer` |
| 9 | prices | `prices.json` | hub | `price-sync` |
| 10 | briefs, articles, reference pages | the hub's marketing area | hub | `content-planner` *new*, `article-writer` |
| 11 | the built pages | the site's own files | the site | the site's own skills, building only |

`page.md` has fixed sections, in this order: what it is, in one sentence · who it is for
and the problem · how it works, in three steps · features, each with the shot that proves
it · limits · price and platforms · questions · the meta strings.

### Translation: one skill for the meaning, one translator per surface

Translation covers every language an app ships, not one. It is two jobs, and they are
split the way decision 5 splits writing: the craft once, the task per surface.

**The meaning — `translate-copy`** *new*, shared by every translator below. It writes the
sentence in the target language from what it means, with the profile open so it knows the
product; it owns `<slug>/glossary.md`; and it runs the cold read. It writes to no surface.

**The surface — one translator each, working to that surface's own specification:**

| Surface | Translator | Its specification |
|---|---|---|
| strings inside the app | `apple-localization` · `android-localization` · `capacitor-localization` | the file format, plurals, format arguments that break a build |
| store listings | `app-store-metadata` · `play-store-metadata` | a character limit per field |
| the app's page | the site's own translating skill | the length and shape of each slot on that site — a headline, a hero, a card |

A surface translator extracts the strings, hands them to `translate-copy` with the context
and the constraints, checks what comes back against its specification, and writes it in
its own format. The page's translations are written to the hub like the page itself; the
site's skill is the one that knows what fits a slot, which is why that surface's
translator is the site's.

**The word on a button in the app is the word the store and the page use for it**, so the
glossary is seeded from the app's own string catalogs. Store keywords are not translation:
they are researched per language, and stay with `aso-keywords`.

One skill that also wrote every surface was rejected, for the reason decision 5 gives: it
would load in place of the skills that hold each surface's limits and validators. A
request to translate an app, a listing or a site still starts the surface's skill, which
calls `translate-copy`.

### Three contracts every skill in the path keeps

**The report.** A skill ends by saying what it read, what it wrote and where, what it
decided and why, the source of each main sentence, and what it left open — in the
conversation and in `<slug>/content-log.md`. `copy-audit` checks that every stage that ran
left an entry.

**The stamp.** A derived file opens with front matter naming the skill that generated it,
the source file and its commit, and the app's commit and version. The update run reads the
stamps to know what is stale.

**The review — `copy-review`** *new*, the one skill that sends a text to be reviewed.
There are three texts — the strings inside the app, the store listing, the app's page —
and each is reviewed the same way, because each writer ends by calling the same skill:
`ui-strings`, `store-metadata-writer` and `page-copy` after the source text, and
`translate-copy` after every translation. The writer runs `writing-style` first (an
edit), then `copy-review` (a review), and fixes what it found. **The owner can also call
it directly, at any point, on any text** — a file, a page, a listing, a sentence.

| Review | Who | In-app strings | Store listing | The app's page |
|---|---|---|---|---|
| facts against the code | a fresh subagent with the repo | not applicable — a string names a control, it claims nothing | always | always |
| cold read | a small model that sees only the text | always, a screen at a time | always | always |
| style, and the owner's language read as a native | a model of another family | the first wording of the interface | a new listing or a large rewrite | a new page or a large rewrite |
| a language the owner does not read | another model translates it back; compared with the source | a new language | a new language | a new language |

The cold read answers five questions from the text alone: what it does, who it is for,
what it runs on, what it costs, what it cannot do. A privacy page gets the fact check
only, and strictly.

**The two reviews by another model happen only when the owner says so.** `copy-review`
stops, says which it recommends for this text and why, and waits; a small update — release
notes, one string, one corrected sentence — is never recommended. Decision 5 stands: no
skill starts a cross-model review on its own. Called directly by the owner, that call is
the request.

It reports into `<slug>/content-log.md` and rewrites nothing. One round; a second only for
a critical finding. `content-flow` sends nothing to review: it checks that each text has a
review entry before the next stage starts, and stops when one is missing.

### The tracks

| Change | |
|---|---|
| **`writing-track`**, new | `writing-style` · `copy-audit` · `content-flow` · `page-copy` · `translate-copy` · `copy-review`. Enabled wherever customer-facing text is written — apps, the hub, sites, repos that only announce |
| `shared-track` | loses `writing-style` and `copy-audit`; gains `privacy-scan`; `launch-app` and `prepare-app-release` become `release-app` |
| `web-track` | `seo-strategist` becomes `seo-measure` (the reading, the target, the periodic verdict) and `content-planner` (what to write, the competitor read, the brief); `web-seo` keeps the technical audit and gives up the reading |
| `apple-track` | `localization-i18n` → `apple-localization`, `app-icon-generator` → `apple-icon-generator`; `app-store-deliver` moves detail into references (done in 0.29.0) |

50 skills become 55: 8 new, 3 retired.

### Two orchestrators

**`release-app`** — the binary, the stores, direct distribution. Its first step, on every
run, reads three things per route (App Store, Google Play, Microsoft Store, direct for
Mac, direct for Windows, the site): what the code builds, what is live, what is recorded.
Each route comes out as *not relevant*, *first*, *update* or *conflict*; a conflict stops.
A platform added to an app that already ships is a *first* route beside *update* routes.

**`content-flow`** — the words, the media, privacy, the site. A full run walks the layers
in order and stops for the owner at fixed points. An update run compares the code with the
last stamp, classifies the change — a feature, a platform, a language, a name, a price, a
permission, a bug fix, a design change — and shows which surfaces it touches before
running only those. The review and `copy-audit` run every time.

Neither writes text or builds anything. Moving between repos is a stop: write the state,
say where to go, continue there.

## What was rejected

- **Keeping the page's words in the site repo, with a stricter skill.** The words would
  still have no reviewable source, and `copy-audit` would still be comparing a page with
  five strings.
- **Extending `app-profile` to hold the page.** A profile is a document of facts; a page is
  a document that persuades. One file doing both is edited for one purpose and breaks the
  other.
- **`article-writer` for product pages.** Decision 5 gave it "a site page's words", and its
  own description says it does not write a product's own page. The gap was real.
- **Two orchestrators for first launch and update.** See point 6 above.
- **A cross-model review on every text.** Rejected in decision 5, and it stays rejected.
- **Reading the hub at deploy time.** The host that builds the site has no hub. The copy
  from the hub happens before the commit, and its output is committed.

## What it reverses

| Earlier | Now |
|---|---|
| a site is the canonical home of its articles | their source is the hub; the site bakes them |
| two orchestrators, because "a first launch is not an update" | one; the distinction holds, per route |
| search is three skills | four: audit, measure, plan, write |
| the site's page skill scans the app for its data practices | `privacy-scan` writes them to the hub; the page is derived |

## The cost

- 8 new skills, 3 retired, and the three contracts added to about 45 others.
- Two renames and one move between tracks, each through `factory/check_references.py`. A
  migration once broke 39 references across two repos.
- About 1,000 more tokens of descriptions in total, and about 1,200 in every repo that
  enables `writing-track`.

## Build order

| | What | Done when |
|---|---|---|
| 0 | this record; the planned shape noted in the hub and site contracts | written in both languages |
| 1 | small corrections to `SKILLS.md`, and a check that would have caught them | the check fails on the old text |
| 2 | the three contracts, a uniform skill structure, enforced by `check_skills.py` | the check fails on a skill with no report section |
| 3 | `writing-track` | `writing-style` loads in the site repos |
| 4 | `page-copy`, `translate-copy`, `copy-review`, `privacy-scan`, with their templates | each produces a valid, stamped, logged file for one app |
| 5 | the site side: a copy script, a check before deploy, the site's skills reduced to building | one page built wholly from the hub, and a hand edit is caught |
| 6 | `content-flow` | a full run on one app, and an update run that finds a real change |
| 7 | a pilot on two apps | cold read before and after; the owner approved both pages |
| 8 | `release-app` | it classifies a mixed app correctly |
| 9 | the search split; articles and reference pages move to the hub | the blog builds from the hub with no URL changed |
| 10 | the renames; `app-store-deliver` split | no broken reference |
| 11 | every live app brought under the check | — |
| 12 | the skill map, generated from the skills | checked against disk |

2 before 4, 6 and 8. 4 and 5 before 6. 6 before 7. 7 before 11. Steps 1, 3, 9 and 10 stand
alone. The pilot comes before the merge and the splits so that what it teaches arrives
early.

**2026-12-27 — migration fallbacks removed.** The skills describe one way of working, the
current one: `copy-audit` compares a site with the page file only, and every live app is to
be run again through `content-flow` (step 11). An app not yet run gets a finding that says
so.
