---
name: web-seo
description: >-
  Read how a site is doing in Google and on-site, decide what is actually wrong, and fix
  it: index coverage, impressions and queries, the conversion funnel, and the things
  that break silently — a stuck deploy, a re-enabled crawler block, a page that lost
  indexing, a sitemap that never listed a new page. Use when the user asks how the site
  or an app page is doing in search, why there is no traffic, whether pages are indexed,
  what to improve, to check the analytics or funnel, after shipping a new page, or for a
  periodic read ("איך האתר בגוגל", "למה אין תנועה"). It runs a full on-page technical
  audit and reads the live search and analytics data. It does NOT set up the measurement
  stack, and does NOT write the product's words — `page-copy` writes an app page's, and
  `writing-style` edits wording.
---

# web-seo — what a site is doing in search, and what to do about it

**Where the site is, and what it is made of**, comes from `.claude/seo-site.json` in
the site's own repo — hostnames, which directory serves which property, the publish
command, and the credentials for the live half. It is optional: without one, the repo
is the site. The shape is in [references/site-descriptor.md](references/site-descriptor.md).

**A baseline is worth more than any single reading.** Search numbers only mean
something against an earlier measurement of the same thing, so the first run of this
skill on a site is a baseline, and every later one is compared to it. Keep it where the
site keeps its own notes.

Work in two passes and in this order: **audit the pages** (`audit.py` — offline,
seconds, everything actionable now), then **read Google's response** — a snapshot
of Search Console and analytics. **No client for those APIs ships here**; GA4 is
read through Google's `analytics-mcp` server when the machine has it (§3), and the
rest of the snapshot is whatever export or dashboard the site already has. It can only
report what the pages already earned. Diagnosing from the response alone is how a markup problem gets
mistaken for a demand problem.

It does **not** set up measurement — that exists — and it does not write the
product's words: an app page's words are written by `page-copy` into the hub
(`<slug>/site/page.md`), any other page's are the owner's, and `writing-style` edits
either. This skill decides *what* needs saying and where; those decide how it reads.

This file is the method. What running it taught — the runs behind each rule — is in
[LESSONS.md](LESSONS.md).

**It takes the reading; it does not judge it against a goal.** Whether the site is where
it should be, what the exposure target is, and what to write next are `seo-strategist`'s
— which starts from this skill's reading and sends indexing, markup and access problems
back here.

## Prerequisites

- **Tools:** Python 3 for `scripts/audit.py`, `scripts/live_check.py` and `scripts/pagespeed.py` (standard library only, nothing to install); `curl` for the live checks; and the site's own commands where its descriptor names them — `sitemap_command`, `verify_command`, `publish_command` (on one site, `npm run seo` and `npm run verify:deploys`).
- **Credentials:** Search Console and analytics credentials, only for the live reading (§3) — named by the descriptor's `search_console` / `analytics` entries (e.g. `$KEYS_ROOT/services/google/search-console.json`). No API client ships here; the audit needs none.
- **MCP:** optional — Google's [`analytics-mcp`](https://github.com/googleanalytics/google-analytics-mcp) server, for reading GA4 in the live half (§3). It is installed on the machine, not shipped here; with no `mcp__analytics-mcp__*` tools in the session, take GA4's numbers from an export or the UI and say so.
- **Hub (`$APP_HUB`):** optional — `<slug>/profile.md` is read to compare a page's title and first paragraph against the product's own words (§4), and `DATA.md` gives the audit the support address whose mail links it checks; without a hub, compare against the page alone, and every mail link is checked.
- **Other tracks:** none required — `page-copy` and `writing-style` (both writing-track) own the wording it points at. A skill that puts a new page on the site (`add-app-to-site` on one site) is that site repo's own, not a factory track.

## 0. When to run this

**Monthly.** The routine read. Search moves on the scale of weeks, so a monthly
cadence is frequent enough to catch a regression and slow enough that each
reading has something new in it.

**Two weeks after anything deliberate** — new pages, a sitemap change, rewritten
titles, new internal links. Not sooner. Google learns a URL exists days before it
decides to fetch it and weeks before that shows in rankings, so a reading taken
the next morning reports the change as a failure that has simply not happened yet.
The one exception is a regression check: if a deploy might have broken something,
check the same day.

**After a new page or site ships** — by hand, or by the site's own skill for it.
Confirm it reached the sitemap (the descriptor's `sitemap_command`, after committing),
that it carries the analytics tag, and that something links to it (why: see
[LESSONS.md](LESSONS.md#a-new-page-with-no-inbound-link-produced-the-whole-baseline-finding)).

**Before any decision that leans on traffic numbers** — pricing, killing an app,
deciding a positioning did not work. This is the one that matters most here: a page
that was never crawled has not failed at anything (why: see
[LESSONS.md](LESSONS.md#low-downloads-were-never-a-pricing-signal-and-now-that-is-testable)).

**Not while a Google core or spam update is rolling out** — a rollout runs about two
weeks and rankings move throughout it. Check Google's Search status dashboard before a
reading; if one is in progress, take the reading anyway when it is due, mark it as taken
mid-rollout, and conclude nothing from a drop until the rollout has ended.

**Not** daily, and not to watch a number move. Nothing here responds on that
timescale, and reading it that way produces false alarms in both directions.

## 1. Audit the pages first

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/web-seo/scripts/audit.py            # everything
python3 ${CLAUDE_PLUGIN_ROOT}/skills/web-seo/scripts/audit.py --errors   # only breakage
python3 ${CLAUDE_PLUGIN_ROOT}/skills/web-seo/scripts/audit.py --root <dir>   # no descriptor
```

It ships with this skill and reads the descriptor, so it runs on any site. Every check
in it exists because it was found broken on a real one (see
[LESSONS.md](LESSONS.md#every-check-in-the-audit-was-found-broken-on-a-real-site)).

Offline, seconds, and every finding is actionable today. **Run it before the
snapshot**, because a page cannot rank above what its markup allows: there is no
point reading impressions for a page whose title is truncated, whose description
Google had to invent, or that nothing links to.

It checks titles, descriptions, canonicals, `h1`, structured data, Open Graph,
`lang`, hreflang reciprocity, image alt text and dimensions, analytics coverage,
sitemap membership, duplicate titles and descriptions across pages, orphan pages,
**links and assets that point at nothing**, **mail links with no subject** (or a
subject not URL-encoded — where there is a hub, the form is in its `DATA.md`,
`### support mail`), thin content, and per-property `robots.txt`/`sitemap.xml`. Errors are broken; warnings are weaker than they
should be; notes are for awareness.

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

## 3. Take a reading

The live half needs Search Console and analytics credentials, which the descriptor
names (`search_console`, `analytics`). **This skill does not ship that client** (why:
see [LESSONS.md](LESSONS.md#why-no-search-console-client-ships-here)). What the skill
needs is the numbers, however they arrive — a script the project already has, an
export, or the Search Console UI.

What to collect, per property, against the baseline:

| | why |
|---|---|
| indexed / submitted | a page that is not indexed cannot be read at all |
| impressions and clicks, per query | impressions without clicks is a different problem from neither |
| pages that **lost** indexing since the last reading | the only finding here that is urgent |
| the conversion step this site exists for | §6 |
| for a blog with its own counter: opened / read / tool per article, and sources | the subsection below — analytics alone cannot be trusted for it |

### GA4 through `analytics-mcp`

When the session has the `mcp__analytics-mcp__*` tools, GA4 is read with them, not
from screenshots or exports — they answer the exact question, over the exact range,
the same way every month. The property comes from the descriptor's
`analytics.ga4_property`; when the descriptor has none, `get_account_summaries` lists
what the credentials can see — pick the property by name and say which one was read.

| question | tool |
|---|---|
| which accounts and properties are there | `get_account_summaries` |
| sessions / users / views per host, page, source, country, against the baseline's range | `run_report` — `dimensions` such as `hostName`, `pagePath`, `sessionSource`; `metrics` such as `sessions`, `activeUsers`, `screenPageViews` |
| the conversion step (§6) — the descriptor's `conversion_events` | `run_report` with `eventName`, or `run_funnel_report` for the steps in order |
| a custom dimension or event parameter by its API name | `get_custom_dimensions_and_metrics` first |
| "is the tag firing at all?" right after a deploy | `run_realtime_report` — minutes, not days |

Read with the same date range as the baseline, and end it **yesterday** — today is
still being processed and reads low. The server is read-only; it never changes the
property (writes are an explicit `--allow-write` it is not installed with).

**Setting it up on a machine** (once, outside any repo): `pipx install analytics-mcp`,
then `claude mcp add analytics-mcp --scope user -e GOOGLE_APPLICATION_CREDENTIALS=<the
descriptor's analytics credentials> -e GOOGLE_CLOUD_PROJECT=<its project id> --
<pipx's analytics-mcp binary>`. A service-account JSON works as those credentials
when the account was added as a user inside GA4 and the Cloud project has the
Analytics Admin and Data APIs enabled; otherwise run `gcloud auth application-default
login` with the `analytics.readonly` scope and point at the file it prints. An empty
`get_account_summaries` means the credentials work but were never added to any GA4
property — the same mistake as a Search Console 403.

A 403 from Search Console has two causes that look identical and have different fixes:
the API is switched off in the Cloud project, or nobody shared the property with the
service account. Check both before assuming either.

### A blog — its own counter is the count, analytics is the undercount

A blog promoted to developers (LinkedIn, Medium, Hacker News) is read by exactly the
people whose browsers block `google-analytics.com`, so GA4 can show an article as
"one user" — or no row at all — while people are reading it (why: see
[LESSONS.md](LESSONS.md#ga4-saw-a-blog-that-was-being-read-as-one-nobody-read)). Where the site
counts its own reads first-party — the descriptor's `blog_counter` entry says what it
counts and how to read it — **that counter is the number, and GA4 is read through the
ratio between them, never on its own.** Without such an entry, say that the blog's
numbers are a floor, not a count.

Read four things per article, over the same range for both sources (a counter that
keeps monthly totals is compared with GA4 over those months, starting no earlier than
the day the counter began — otherwise the ratio is diluted by days it never saw):

| number | healthy | worrying | what to do |
|---|---|---|---|
| **counter ÷ analytics** | stable from one reading to the next, whatever its size (2–5× is ordinary for a developer audience) | jumps or collapses between readings; or **below 1** | A steady ratio is a fact about the audience — use it to correct GA4's other numbers, and do not "fix" it. A sudden change means one of the two broke: a below-1 ratio is almost always the counter failing (credentials, a blocked endpoint, an origin check), so check it before anything else. |
| **read ÷ opened** (reached the end) | roughly a third or more on a long article | under ~15% | Low means people open and leave. Look at what the first screen promises against what the headline (and the post that shared it) promised — the mismatch is usually there, not in the prose. Compare languages: one translation far below the other is a translation problem. |
| **tool ÷ opened** (clicked the article's one call to action) | a few percent, and higher among readers who reached the end | zero while reads are healthy | People finish and are not offered a next step they want. That is a §6 problem — the closing box's wording or the link's target — not a traffic one. |
| **sources** | each promotion shows up under its own name | almost everything `direct` | LinkedIn's and Medium's apps often send no referrer, so their readers land in `direct`. Put `?utm_source=linkedin` (or `medium`, …) on every link you share; the counter names a `utm_source` before it looks at the referrer. Then compare: which channel sends readers who **finish**, not only who open. |

A handful of opens is noise: the owner's own test loads look exactly like readers. Say
how many there are rather than turning three opens into a percentage, and read the
rates only once an article has a few dozen opens.

### After a deploy that changed pages

Ping IndexNow with the changed URLs, with whatever this project uses for it. That
tells Bing, Yandex and Seznam to come and look. Google ignores IndexNow — its
side is the sitemap, which is already submitted and does not need resubmitting.
Do not run it on unchanged URLs; it gains nothing and the spec discourages it.

## 4. Diagnose — five states that look alike

**Read index coverage per property, never as a total.** The total hides the
shape: a studio-wide percentage can call a portfolio "38% indexed" while three whole
domains have nothing (why: see
[LESSONS.md](LESSONS.md#coverage-per-property-never-as-a-total)).

Then place each property in one of these. They are not degrees of the same
problem; they have different causes and different fixes.

| what you see | what it means | what actually helps |
|---|---|---|
| **Not indexed / unknown to Google** | Google has not fetched the page, or has never heard of it | Reachability. Internal links from pages that *are* crawled, the page's presence in a sitemap, and manual Request Indexing for a handful. Copy changes do nothing — nobody has read the page. |
| **Crawled — currently not indexed, across many pages** | Google fetched them and chose not to keep them. At scale this is sometimes a verdict on the site as a whole, not a fault in any page: Google's own staff say that when its systems doubt a site's quality they crawl less and index less, and that there is no technical issue to fix | Fewer, better pages. Merge or remove the thin and near-duplicate ones, and make the remaining ones say something the others do not. Requesting indexing again does nothing. Before reacting to a sudden spike, check for a reporting bug at Google — one in September 2026 showed this status for a few days |
| **Indexed, zero impressions** | Reachable, and competing for nothing anyone types | Relevance. What does the page claim to be about? Compare its title, `h1` and first paragraph against the words in `<slug>/profile.md` and against what people actually search. |
| **Impressions, few clicks** | Shown and not chosen | The title and meta description are the entire advert. Rewrite those before touching the page. |
| **Clicks, no conversion** | People arrive and do not take the action the site exists for | The funnel. Nothing on the page offers a next step — see §6. |

**Indexing is the floor, not the goal.** If a property reaches full indexing and
impressions stay at zero, the work moves to relevance (the standing example: see
[LESSONS.md](LESSONS.md#indexed-for-sixteen-months-and-never-once-shown)).

## 5. Find the cheapest movement first

Search Console's query report, filtered to positions 5–20 ("striking distance") —
already shown, not yet clicked. Moving position 11 to 6 costs a title and a
paragraph; ranking for a query that ranks nowhere costs a new page and months.
Read it before proposing anything new.

For each such query, check whether the page it ranks with actually targets it.
Often it ranks *despite* the copy, on a phrase the page mentions once — which
means saying it properly is a small, high-yield edit.

Watch for borrowed demand — traffic arriving on a **competitor's product name** or a
domain's previous owner. That is real traffic and it is worth keeping, but it is not
evidence that anything ranks for what the app is, and it must never be reported as
if it were (why: see
[LESSONS.md](LESSONS.md#borrowed-demand-the-traffic-was-for-a-competitors-product)).

## 6. The funnel — the reason any of this exists

A site exists for one action, and the descriptor names it (`conversion_events`): a
store-badge click, a download, a sign-up. Where a portfolio gives some products away
so they bring people who may later buy a paid one, the click from one property to
another is that action, and an analytics event for it is the only direct evidence
that the arrangement works.

If sessions rise and the conversion stays at zero, that is a **linking and copy
problem, not a traffic problem** — and the fix is on the page, not in search (why:
see [LESSONS.md](LESSONS.md#no-product-site-linked-to-any-other)).

Audience overlap is real and should be respected: link where the readers of one
property plausibly want the other. A free app's readers do not overlap commercially
with a paid developer tool — pointing them at it helps neither, and a link nobody
follows still dilutes the page it sits on. Symmetry is not a reason; do not propose
links just to raise a number.

## 7. How the site should be built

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

**Link one property to another only where the audience genuinely overlaps** — §6.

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

## 8. Check what breaks silently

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
  or `seo-strategist`'s `access_check.py`, which also requests the pages as each
  AI user agent.
- **New pages missing from the sitemap.** Run the descriptor's `sitemap_command`
  after committing the pages — where `lastmod` is taken from the git commit date,
  running it first leaves every entry a commit stale.
- **GA4 gone quiet.** Sessions at zero across all hosts usually means the tag or
  the measurement id moved, not that nobody visited. Look in the file the descriptor
  names as `analytics_script`. `run_realtime_report` while you load a page yourself
  settles it in a minute.
- **Cross-domain measurement switched off.** A UI setting, unreachable by API,
  and nothing reports its absence — the journey from one property to another just
  stops appearing.
- **A property's consent state.** Where consent mode is used and the published policy
  names consent as the legal basis, it stays `analytics_storage: denied` until a
  cookie banner exists. Never flip it to raise a number.

## 9. What this cannot do

**There is no API to request indexing for ordinary pages.** Google's Indexing API
accepts only `JobPosting` and `BroadcastEvent`; using it for anything else is
against its terms and does nothing. Request Indexing is a manual action in the
Search Console UI with a quota of roughly ten a day — so it is a tool for a
handful of priority pages, never for a backlog of fifty. For a backlog the real
levers are internal links and sitemaps.

Cross-domain measurement, Custom definitions and the CDN's bot setting are all
UI-only. Say so plainly rather than appearing to have done them.

## 10. The reading

Lead with the number that decides everything else — index coverage per property,
against the previous snapshot. Then impressions, then clicks, then the funnel — and,
for a blog with its own counter, the counter's numbers first and GA4's beside them,
never GA4's alone.
Name what moved, what did not, and which of the five states each property is in.
Recommend the cheapest available action, and say what you did not do.

Do not report a percentage that averages a well-indexed domain together with one
that has nothing indexed (why: see
[LESSONS.md](LESSONS.md#coverage-per-property-never-as-a-total)).

## Report

§10 is the shape of the reading. With it, when the run ends, say what the run itself
did — in the conversation, in the user's language:

- **Read** — which checks ran and on which pages: `audit.py` (which properties, how
  many pages), `live_check.py` (how many sitemap URLs were requested), `pagespeed.py`
  (which home pages; lab or field data). For the reading: where Search Console's and
  GA4's numbers came from — `analytics-mcp`, an export, the UI — the date range, the
  baseline it was compared with, and whether a Google update was rolling out.
- **Changed** — each file edited in the site's repo (a title, a description, a link, a
  regenerated sitemap, the baseline, the `--state` file), apart from what was only
  reported. **Nothing was deployed**: a fix is in the working tree until the site's own
  publish step runs. The requests to the live site and to PageSpeed Insights, and an
  IndexNow ping if one was sent, are all that left the machine.
- **Open** — the UI-only actions that are the owner's (Request Indexing, cross-domain
  measurement, the CDN's bot setting); a check that did not run and why (no credentials,
  quota exhausted); wording sent to `page-copy` or `writing-style`; what goes to
  `seo-strategist`; the date the next reading means something.

## Boundaries

- **It reads and repairs what is measurable.** It does not set up the measurement
  stack, and it does not invent traffic: a page nobody links to and nobody searches
  for is a content problem, not an indexing one.
- **It does not write the product's words.** `page-copy` writes an app page's, into the
  hub; `writing-style` edits wording that exists.
- **It does not set or judge a target, plan content or brief an article.**
  `seo-strategist` does, from this skill's reading.
- **It does not deploy.** It says what needs to ship and what to verify afterwards.
