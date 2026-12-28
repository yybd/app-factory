---
name: content-planner
description: >-
  Decide what a site should make next, and brief it: one ranked backlog across page
  fixes, new pages, reference pages, articles, the store listing, video and off-site
  work, built from real demand and from what competitors hold; and the brief an article
  or a reference page is then written from. Use when the user asks what to write next,
  for a content plan or an SEO strategy, who the site is up against, how to be cited by
  ChatGPT or AI Overviews, for an article brief or outline, or when a new site is being
  planned ("מה כדאי לכתוב", "תוכנית תוכן", "אסטרטגיית SEO", "שרטט מאמר", "מי המתחרים",
  "איך להופיע בתשובות AI"). It does NOT take or judge the reading (`seo-measure`), does
  NOT audit or repair pages (`web-seo`), does NOT write the article (`article-writer`)
  or an app page's words (`page-copy`), and never publishes or posts.
---

# content-planner — what to make next, and the brief it is made from

A site is found when four things hold in order: the right bots can reach it, it is in
the indexes answers are drawn from, it ranks for what people and engines actually
search, and what it says is worth quoting. `web-seo` keeps the first two true and
`seo-measure` says how the third is going. **This skill owns the fourth: what the site
should say that it does not say yet, and whether saying it is worth the work.**

It never writes prose and never publishes; it ends in a backlog entry, a competitor
read, a brief, or an instruction to another skill. What it knows about search is dated
and kept by `seo-measure`:
[knowledge.md](../seo-measure/references/knowledge.md), with what running the method
taught in [LESSONS.md](../seo-measure/LESSONS.md).

**It works for any site.** Where the site's facts come from and where the plan is kept
are named in the site's own descriptor, `.claude/seo-site.json` — the shape is in
`web-seo`'s [site-descriptor.md](../web-seo/references/site-descriptor.md):

| descriptor key | what it tells this skill | without it |
|---|---|---|
| `state_dir` | where the backlog, the briefs and the competitor reads are kept | `.seo/` in the site's repo |
| `product_facts` | the source of truth for what the product is | the site's own product document or pages |
| `voice` | the document that says how this site writes | the site's shipped copy sets the standard |
| `articles` | where article sources live, in which languages, and the build command | the writer asks |
| `offsite_board` | an existing record of listings and outreach | one is started in the state directory |
| `video_pipeline` | the repo and entry skill that produce video from a brief | video briefs go to the owner |

## Prerequisites

- **Tools:** Python 3 for `scripts/page_facts.py` (standard library only, nothing to install); a web search or fetch tool for the result pages, the forums and the answer engines.
- **Credentials:** none. The demand evidence it reads is `seo-measure`'s recorded reading or the owner's export.
- **Hub (`$APP_HUB`):** optional — where the descriptor points `state_dir` or `product_facts` into a hub, that is where the plan and the product's own words are; without one, both live in the site's repo.
- **Other tracks:** `page-copy` and `writing-style` (writing-track), `store-metadata-writer` (shared-track) and `announce` (announce-track) are where some backlog entries are sent; none is required to run this.

## 0. Which run is this?

| the request | the run | section |
|---|---|---|
| "what should we write", "content plan", "what would move this", a *missed* verdict from `seo-measure` that points at a gap | **plan** — one ranked backlog | §2 |
| "who are we up against", a new product, the yearly look | **compete** — who holds the result pages and the answers | §3 |
| "brief this", "outline the article" | **brief** — and hand to `article-writer` | §4 |
| a site not built yet | **the build checklist** | §5 |
| "where should we be listed", the entity pass | **off-site** | §6 |

A request about a number — are we on target, why no traffic — is `seo-measure`'s. A
request about one page's markup is `web-seo`'s.

## 1. Every run starts the same way

1. Read the descriptor, and in the state directory: `backlog.md`, the briefs under
   `briefs/` with their status, and `competitors/`.
2. Read the last scorecard `seo-measure` saved (`reports/`), or run
   `python3 ${CLAUDE_PLUGIN_ROOT}/skills/seo-measure/scripts/seo_state.py status`.
   **A plan made with no reading is a guess**: with none recorded, say so and send the
   owner to `seo-measure` first; a backlog can still be drafted, marked as unranked.
3. Read [knowledge.md](../seo-measure/references/knowledge.md), and
   `knowledge-updates.md` in the state directory if there is one.

## 2. Deciding what to make

[references/content-plan.md](references/content-plan.md) is the method. In short:

1. **First ask whether new content is the answer.** Walk the action ladder in
   `seo-measure`'s [targets.md](../seo-measure/references/targets.md); refresh before
   writing new.
2. **Read demand where it is real** — Search Console's queries and its
   striking-distance report, Bing's grounding queries, autocomplete, the forums and
   trackers where the readers ask, the product's own reviews and support mail, the
   sub-questions engines research. **Never invent a search volume.**
3. **Score the topic** on the five lines; publish at the bar in
   [calibration.json](../seo-measure/calibration.json). **No first-hand material, no
   topic** — that rule is what separates this from content nobody needed.
4. **Check the site's own inventory**; update or merge before adding a URL.
5. **Pick the form from the intent** — a focused answer, a reference page, a comparison,
   an article, a tool, the product page itself. For an app, the store listing's long
   description is the page AI answers quote most
   ([references/offsite.md](references/offsite.md)).
6. **Route it** by the table in content-plan.md §9. Where the named skill is not loaded,
   say which track carries it.

**What comes out is one ranked backlog** (content-plan.md §0), kept as `backlog.md` in
the state directory: fixes to existing pages, product facts, alternatives and comparison
pages, landing and concept pages, reference assets, articles, the store listing, video,
and work on other people's sites — in one order, each with its evidence, its prize, its
effort and the skill that does it. Present the next three to five entries with the
reasoning. It is not a calendar: the pace follows the evidence available.

Pages whose review date has come (the briefs' own dates) → the refresh rules in
content-plan.md §8.

## 3. The competitor read

[references/competitors.md](references/competitors.md). Name eight to fifteen queries
per product; read the result page for each and record the *kinds* of page that hold it;
find the three to six domains that recur; put our page beside the ones above it with
`scripts/page_facts.py` and answer the five questions; ask the answer engines the same
queries and record who is cited. Save `competitors/<name>.md`. **Every gap becomes a
backlog entry or is written down as not worth closing** — and nothing is ever copied: a
competitor's page shows which questions the reader has, and the answers come from the
owner's own material.

## 4. The brief, and the hand-over

Fill [references/brief-template.md](references/brief-template.md) completely and save it
as `briefs/<YYYY-MM-DD>-<slug>.md` in the state directory.

- The **gates** — demand evidence, inventory check, thesis, what the piece adds, the
  evidence inventory, inbound links — are what stop a commodity page, a duplicate or an
  orphan. An empty gate ends the brief, and `Status: rejected` with the reason is a
  valid result.
- The planner writes each section's **opening answer**. If it cannot, the answer is not
  known yet and the section is not ready to commission.
- Each language's query is **researched in that language**, never translated.
- **The owner approves the brief** before anything is written. Then: hand it to
  `article-writer`, which writes, returns its claims ledger and its TODOs, and passes
  the text through `writing-style`. After the page is live and indexed, `announce`
  writes the posts.
- When the piece is published, set the brief's status, and have `seo-measure` log an
  action against the target it serves, so its window is on record.

## 5. A site not built yet

[references/build-checklist.md](references/build-checklist.md): the decisions that are
free now and expensive later — where each kind of content lives, one product one page,
languages as separate URLs, the conversion event, and the per-page list. `page-builder`
decides the structure; `web-seo`'s audit enforces the mechanical half once files exist;
`seo-measure` takes the baseline once it is live.

## 6. Off-site

[references/offsite.md](references/offsite.md): one name everywhere, every profile
pointing home, and the board of listings and outreach. Drafted here, done by the owner.

## Report

Given when the run ends, in the conversation and in the user's language:

- **Read** — the descriptor; the reading or scorecard the plan stands on, and its date;
  `backlog.md` and the briefs as they were; each export the owner supplied; the result
  pages and engines read in a compete run.
- **Wrote** — which run it was, and what it left in the state directory: `backlog.md`,
  a brief under `briefs/`, `competitors/<name>.md`, the off-site board.
- **Decided** — the order of the backlog and why the first entry is first; the form
  chosen for a topic; a topic rejected, and the gate that ended it.
- **Sources** — each demand claim to the query report or thread it was read in, with
  its date; each competitor claim to the page it was read on; each rule to its section
  of `knowledge.md`.
- **Open** — a brief awaiting the owner's approval; exports asked for; posts and
  listings drafted and not sent; entries routed to a skill that is not loaded.

The same entry is appended to `content-log.md` in the state directory, beside the brief
or backlog it describes — a site's plan is about no one app.

## Boundaries

- **It does not take or judge the reading.** `seo-measure` records it, holds the target
  and gives the verdict; this skill reads the result.
- **It does not audit or repair pages.** `web-seo` does.
- **It does not write the article or the page.** `article-writer` writes from the brief;
  `page-copy` writes the words of an app's own page; `page-builder` structures a page;
  `writing-style` owns wording that already exists.
- **The owner approves every brief** before a word is written from it.
- **It does not publish, post, submit, email or create accounts.** Listings, community
  posts and outreach are drafted here (or by `announce`) and done by the owner.
- **It does not invent.** No search volume without a source, no rating, review, quote or
  number that does not exist, no date changed without the content changing.
