---
name: web-seo
description: >-
  Keep a site findable: audit its pages and repair what stops them being found — titles,
  descriptions, canonicals, hreflang, structured data, the sitemap, orphan pages, a
  crawler block — and check the live site for what breaks silently: a stuck deploy, a
  page that lost its place in the sitemap, an edge rule that shut a bot out. It is the
  one owner of a site's search health, and it runs at three points: before a publish
  (the gate), after a new page ships, and weekly against the live site. Use when the
  user asks whether pages are indexable, to check a page before it ships, after shipping
  a new page, for a technical SEO audit, or why a page is not in Google ("בדוק את הדף
  לפני העלאה", "ביקורת SEO טכנית", "למה הדף לא בגוגל", "בדיקת תקינות האתר"). It does
  NOT take the reading or judge a target — `seo-measure` does — does NOT plan content
  (`content-planner`), and does NOT write the product's words (`page-copy`,
  `writing-style`).
---

# web-seo — whether a site can be found, and the repair when it cannot

**Where the site is, and what it is made of**, comes from `.claude/seo-site.json` in
the site's own repo — hostnames, which directory serves which property, the publish
command. It is optional: without one, the repo is the site. The shape is in
[references/site-descriptor.md](references/site-descriptor.md).

A page cannot rank above what its markup allows, and a page nothing can reach has not
failed at anything yet. So the technical half comes first and has one owner. This skill
is that owner:

| it owns | it does not |
|---|---|
| a page's title, description, canonical, `h1`, `lang`, hreflang, structured data, Open Graph | how the page reads — `page-copy`, `writing-style` |
| the sitemap, `robots.txt`, and what a crawler or an AI agent is served | how many people came — `seo-measure` |
| that every page is linked to, and that every link and asset resolves | what the site should say next — `content-planner` |
| that the live site is the site in the repo | deploying it |

It is one of four. **`seo-measure`** takes the 28-day reading and judges it against a
target; when a reading shows a page unindexed, blocked or unreachable, the repair comes
back here. **`content-planner`** decides what to make next. **`article-writer`** writes
from its brief.

This file is the method. What running it taught — the runs behind each rule — is in
[LESSONS.md](LESSONS.md).

## Prerequisites

- **Tools:** Python 3 for `scripts/audit.py`, `scripts/live_check.py`, `scripts/pagespeed.py` and `scripts/access_check.py` (standard library only, nothing to install); `curl` for the live checks; and the site's own commands where its descriptor names them — `sitemap_command`, `verify_command`, `publish_command` (on one site, `npm run seo` and `npm run verify:deploys`).
- **Credentials:** none for the audit, the gate or the live check. `pagespeed.py` is usable only with the PageSpeed Insights API enabled on a Google Cloud project (§1).
- **Hub (`$APP_HUB`):** optional — `DATA.md` gives the audit the support address whose mail links it checks, and the descriptor's `state_dir` may point the live check's state file into it; without a hub, every mail link is checked and the state file is in the site's repo.
- **Other tracks:** none required — `page-copy` and `writing-style` (both writing-track) own the wording it points at. A skill that puts a new page on the site is that site repo's own, not a factory track.

## 0. The three points it runs at

Nothing here runs by itself. Each point has a trigger, a check, a place its result is
written, and a rule about what it may stop.

| point | trigger | what runs | stops a publish? | where it is written |
|---|---|---|---|---|
| **Before a publish — the gate** | the site's publish command, or "check the page before it goes up" | `audit.py --gate <file>` | **yes, on a new finding that keeps a page from being found**: a missing title or description, a broken or foreign canonical, hreflang that is not reciprocal, a page missing from the sitemap or in it with no page behind it, a page nothing links to, a `noindex` on a page that is not a 404. Everything else — length, alt text, Open Graph, analytics, a dead link — is reported by the full audit and stops nothing | the gate file, in the site's repo (§1) |
| **After a new page ships** | a new page or site went live — by hand, or from the site's own skill for it | the site's `sitemap_command`; `live_check.py` on the property; IndexNow for the changed URLs; the inbound link | no — the page is already out; a failure here is repaired and published again | the run's report |
| **Weekly — the live check** | "check the site", or `seo_state.py due` saying it is due | `live_check.py --errors --state <file>`, `access_check.py` | no | `health.json` in the descriptor's `state_dir` |

The 28-day reading is the fourth clock and it is `seo-measure`'s. Both clocks are read
with one command, and **every run of this skill ends by saying what it printed**:

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/seo-measure/scripts/seo_state.py due
```

**Two weeks after anything deliberate** — new pages, a sitemap change, rewritten
titles, new internal links — is the earliest a reading means something. Not sooner:
Google learns a URL exists days before it decides to fetch it and weeks before that
shows in rankings. The one exception is a regression check: if a deploy might have
broken something, run the live check the same day.

**Not** daily, and not to watch a number move. Nothing here responds on that timescale.

## 1. The checks

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/web-seo/scripts/audit.py            # everything
python3 ${CLAUDE_PLUGIN_ROOT}/skills/web-seo/scripts/audit.py --errors   # only breakage
python3 ${CLAUDE_PLUGIN_ROOT}/skills/web-seo/scripts/audit.py --root <dir>   # no descriptor
```

It ships with this skill and reads the descriptor, so it runs on any site. Every check
in it exists because it was found broken on a real one (see
[LESSONS.md](LESSONS.md#every-check-in-the-audit-was-found-broken-on-a-real-site)).

Offline, seconds, and every finding is actionable today. **It runs before any
reading**, because a page cannot rank above what its markup allows: there is no
point reading impressions for a page whose title is truncated, whose description
Google had to invent, or that nothing links to.

It checks titles, descriptions, canonicals, `h1`, structured data, Open Graph,
`lang`, hreflang reciprocity, image alt text and dimensions, analytics coverage,
sitemap membership, duplicate titles and descriptions across pages, orphan pages,
**links and assets that point at nothing**, **mail links with no subject** (or a
subject not URL-encoded — where there is a hub, the form is in its `DATA.md`,
`### support mail`), thin content, and per-property `robots.txt`/`sitemap.xml`. Errors are broken; warnings are weaker than they
should be; notes are for awareness.

### The gate — what stops a publish

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/web-seo/scripts/audit.py --gate <file>                # exit 1 on a new finding
python3 ${CLAUDE_PLUGIN_ROOT}/skills/web-seo/scripts/audit.py --gate <file> --gate-write   # record today's as known
```

The gate is the audit, narrowed twice. **By kind**: only the findings in the table of
§0, the ones that keep a page from being found. **By history**: a finding listed in the
gate file was there before this change, and does not stop it. So a site with old faults
can turn the gate on today, and from then on nothing new gets through.

- The gate file belongs to the site's repo and is committed. `--gate-write` is run once,
  when the gate is first turned on, and again only to record a page that is **meant** to
  stay out of search — a landing page for an app link, a retired policy. Each such line
  is the owner's decision, never a way to get a publish out.
- A 404 page is `noindex` by design and is never listed.
- When a known finding is fixed, the gate says so; remove its line.
- The site wires the gate into its own publish command. Where the skill's script cannot
  be found on a machine, the site's wrapper says *not checked* and lets the publish
  through: a gate that fails closed on a missing tool stops the wrong thing.

**It does not cover everything, and the gaps are deliberate.** It is a static
analysis of the repo, so it cannot see what the live site serves. Two scripts beside it
do, and a clean audit is not a clean site until they have run:

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/web-seo/scripts/live_check.py             # every property, every sitemap URL
python3 ${CLAUDE_PLUGIN_ROOT}/skills/web-seo/scripts/live_check.py --errors --state <file>   # the weekly regression check
python3 ${CLAUDE_PLUGIN_ROOT}/skills/web-seo/scripts/pagespeed.py              # Core Web Vitals, each property's home page
```

**`live_check.py`** requests every URL in every sitemap and reports what a file cannot
show: a sitemap entry that redirects or does not answer 200 (the canonical-that-redirects
class — why: see
[LESSONS.md](LESSONS.md#the-audit-cannot-see-a-canonical-that-redirects)), a `noindex`
the host added, a canonical that is not the page's own URL, a redirect chain on the way
in, JSON-LD that does not parse, and a type missing a property Google requires for its
rich result. With `--state` it remembers each sitemap's size and fails when one has
shrunk by a fifth — which makes it the **weekly regression check**: seconds per page,
failures only, nothing to interpret. Its notes about a missing rating on an app page are
not faults; a rating is added only when a genuine, visible one exists.

**`pagespeed.py`** asks Google's PageSpeed Insights API. It prints the lab run and, where
Chrome has enough real visits to report, the field data Google actually uses — a small
site usually has none, and the script says so rather than printing zero. The budget is
Google's own: LCP ≤ 2.5 s, CLS ≤ 0.1, INP ≤ 200 ms. It is a gate, not a lever. The API
answers without credentials only at a small shared quota that is often exhausted. What
makes it usable is the PageSpeed Insights API enabled on a Google Cloud project, and
then either an access token in the `PAGESPEED_ACCESS_TOKEN` environment variable — a
site that already reads Search Console through a service account can mint one from it
with the `openid` scope, so no new secret is needed — or an API key in
`PAGESPEED_API_KEY`.

### Who is let in

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/web-seo/scripts/access_check.py
```

The served `robots.txt` against the repo's, and the same pages requested as each AI
user agent ([references/agents.md](references/agents.md)). A refusal here outranks
every other finding: a bot that is turned away reads nothing else. It catches
user-agent rules only; where a CDN or host keeps a bot log, read that too.

**`noindex` pages are excluded from every check and reported as notes.** That
exclusion is correct for the 404s and dangerous for anything else: a product page
marked noindex by accident would otherwise vanish from this report at the moment
someone needed telling. Read the notes.

## 2. What to do with what it finds

The audit says *what*. This says *what it is worth* — several of these are not
worth fixing in the order their counts suggest.

**Duplicate title or description.** Treat as the most serious finding, ahead of
anything cosmetic. Two pages with the same title are two pages competing for one
query, and Google keeps one. Usually the real answer is not to rewrite the title
but to admit there should be one page (why: see
[LESSONS.md](LESSONS.md#two-pages-for-one-product-compete-and-consolidating-beat-any-rewording)).

**Orphan page.** Equally serious and usually invisible. A page nothing links to
is a page Google will not fetch. Fix by linking from a page that *is* crawled — not by
adding it to the sitemap again. A sitemap is a hint; a link is a path.

**Missing description.** Real. Google writes the snippet itself from page text,
and it writes a worse one than you would.

**Description over 160 characters.** Google truncates it; there is no penalty.
So this is not "trim to 160" — it is *"do the first 155 characters stand alone
as the pitch?"* If they do, the overflow is harmless and you can leave it. Only
rewrite when the sentence that matters is the one being cut off.

**Title over 65 characters.** Same logic, but the fix is nearly always the same
edit: the `· <Studio>` suffix is what gets cut, and the distinctive word belongs
at the front. `<Distinctive name> — <what it is, in three words>` is right; the ones
that read `<App> — <long clause> · <Studio>` are wrong at the end, not the start.

**Missing structured data.** Worth it on product pages, which is what a buyer
searches for. Not worth it on a privacy policy. Never invent `aggregateRating`
to qualify for a rich result — a rating belongs in the markup only when a genuine
one is visible on the page, and fabricating it is worse than the gap it fills.

**Missing Open Graph.** On legal and privacy pages, which nobody shares, it is
cosmetic. The one that matters is `og:image` on product pages, and it needs a
real 1200×630 image. **Do not
point it at the square app icon** — it renders as a small box and looks like a
broken preview, which is worse than none.

**Missing alt text.** Accessibility first, search second. Fix it because the
image is unreadable to a screen reader, and describe what the screenshot shows
rather than repeating the app's name.

## 3. After a new page ships

1. Run the descriptor's `sitemap_command` **after committing the pages** — where
   `lastmod` is taken from the git commit date, running it first leaves every entry a
   commit stale. Confirm the page is in its property's sitemap.
2. Confirm something links to it (why: see
   [LESSONS.md](LESSONS.md#a-new-page-with-no-inbound-link-produced-the-whole-baseline-finding)),
   and that it carries the analytics tag.
3. Once it is live: `live_check.py` on its property — the URL answers 200, is not
   `noindex`, its canonical is its own URL, its JSON-LD parses.
4. Ping IndexNow with the changed URLs, with whatever the project uses for it. That
   tells Bing, Yandex and Seznam to come and look. Google ignores IndexNow — its side is
   the sitemap, which is already submitted and does not need resubmitting. Do not ping
   unchanged URLs.
5. Tell `seo-measure` the date, so the page's first reading is not taken before it can
   mean anything.

## 4. How the site should be built

Recommendations to make when asked what to change structurally, or when
reviewing a new page before it ships. These are conclusions from what the
portfolio actually did, not general advice.

**One product, one page, one domain.** Before adding a page for an app that already has
one, decide which domain owns it and link to that from everywhere else. Where a
duplicate already exists, consolidate with a 301 — and do it while the pages are
still unindexed, which costs nothing, rather than after they have earned
something to lose.

**A page ships with an inbound link or it does not ship.** Being in the sitemap
is not enough — Google treats a sitemap as a suggestion and a link as a path.
Whatever creates a page, the same change should add the link that reaches it.

**Nothing more than two clicks from its property's home page.** A catalogue page
that lists every product is a hub; each product site's home is its own. A page
reachable only from a footer is reachable in principle and not in practice.

**Link one property to another only where the audience genuinely overlaps** —
a link nobody follows still dilutes the page it sits on; `seo-measure` reads whether
the click between properties happens.

**Say what the app is, in the words someone would type.** Titles and first paragraphs
should carry the job the app does — "Markdown editor", "App Store screenshots",
"encrypt files on your Mac" — not only the product name. A name nobody knows is
not a keyword.

**Do not build pages for search that a person would not want.** A set of privacy
policies will be a page per app and rank for nothing; they exist because the stores
require them, and that is a good enough reason to keep them
exactly as they are. Do not pad them, do not add structured data to them, and do
not count them when judging whether the site is working.

**Every new language needs reciprocal hreflang.** A page that lists an alternate
which does not list it back is ignored, and the audit checks this because it is
invisible otherwise.

## 5. Check what breaks silently

Each of these has happened or can happen, and none of them raises an error:

- **A stuck deploy.** The repo is ahead of what the site serves, and nothing says so.
  Run the descriptor's `verify_command` where the site has one; without one, fetch a
  page that changed and compare it with the repo (why: see
  [LESSONS.md](LESSONS.md#five-of-seven-vercel-projects-were-failing-on-fatal-bad-object)).
- **The edge rewriting who may fetch the site.** A CDN's bot controls can *prepend*
  rules to the served `robots.txt` that the repo's file never had, or challenge
  non-browser clients — and they change without the repo changing: Cloudflare replaced
  its single AI switch with three (Search, Training, Agent) on 2026-07-01 and migrated
  existing domains to new presets on 2026-09-15, where a legacy "Block" also stops
  Googlebot and Bingbot. Check from outside, never from the dashboard:
  `curl -s https://<your-domain>/robots.txt | grep -i disallow` against the repo's file,
  or `access_check.py` (§1), which also requests the pages as each AI user agent.
- **New pages missing from the sitemap.** Run the descriptor's `sitemap_command`
  after committing the pages — where `lastmod` is taken from the git commit date,
  running it first leaves every entry a commit stale.
- **The analytics tag missing from a page.** The audit reports it per page; the file
  the descriptor names as `analytics_script` is where the tag lives. Whether the
  property has gone quiet is `seo-measure`'s to notice, and the tag is this skill's to
  repair.
- **Cross-domain measurement switched off.** A UI setting, unreachable by API,
  and nothing reports its absence — the journey from one property to another just
  stops appearing.
- **A property's consent state.** Where consent mode is used and the published policy
  names consent as the legal basis, it stays `analytics_storage: denied` until a
  cookie banner exists. Never flip it to raise a number.

## 6. What this cannot do

**There is no API to request indexing for ordinary pages.** Google's Indexing API
accepts only `JobPosting` and `BroadcastEvent`; using it for anything else is
against its terms and does nothing. Request Indexing is a manual action in the
Search Console UI with a quota of roughly ten a day — so it is a tool for a
handful of priority pages, never for a backlog of fifty. For a backlog the real
levers are internal links and sitemaps.

Cross-domain measurement, Custom definitions and the CDN's bot setting are all
UI-only. Say so plainly rather than appearing to have done them.

## Report

Given when the run ends, in the conversation and in the user's language:

- **Read** — which point of §0 this was, and which checks ran on which pages:
  `audit.py` (which properties, how many pages; the full run or the gate),
  `live_check.py` (how many sitemap URLs were requested), `access_check.py` (which
  agents), `pagespeed.py` (which home pages; lab or field data).
- **Changed** — each file edited in the site's repo (a title, a description, a link, a
  regenerated sitemap, the gate file, the `--state` file), apart from what was only
  reported. **Nothing was deployed**: a fix is in the working tree until the site's own
  publish step runs. The requests to the live site and to PageSpeed Insights, and an
  IndexNow ping if one was sent, are all that left the machine.
- **Decided** — for the gate: passed, or stopped and on which finding; each line added
  to the gate file as known, and who said the page is meant to stay out of search.
- **Open** — the UI-only actions that are the owner's (Request Indexing, cross-domain
  measurement, the CDN's bot setting); a check that did not run and why (quota
  exhausted, no network); wording sent to `page-copy` or `writing-style`; and what
  `seo_state.py due` printed — when the next live check and the next reading are due.

## Boundaries

- **It repairs what stops a page being found.** It does not invent traffic: a page
  nobody links to and nobody searches for is a content problem, not an indexing one.
- **It does not take the reading, set a target or judge one.** `seo-measure` does, and
  sends indexing, markup and access problems back here.
- **It does not plan content or brief an article.** `content-planner` does.
- **It does not write the product's words.** `page-copy` writes an app page's, into the
  hub; `writing-style` edits wording that exists.
- **It does not run on its own, and it does not deploy.** It says what needs to ship
  and what to verify afterwards.
