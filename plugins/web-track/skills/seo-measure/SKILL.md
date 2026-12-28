---
name: seo-measure
description: >-
  Read how a site is doing in search and judge it against a target: take the 28-day
  reading from Search Console, analytics and the site's own counters, record it, say
  whether each target is on track, blocked or missed, and name the one cheapest action.
  Sets the exposure target from a measured baseline for the owner to approve, keeps the
  prompt panel for AI answers, and re-checks its own dated knowledge. Use when the user
  asks how the site is doing in Google, why there is no traffic, whether the site is on
  target, for an exposure target, the monthly read, the funnel, or how many people read
  an article ("איך האתר בגוגל", "למה אין תנועה", "יעד חשיפה", "אנחנו ביעד?", "הקריאה
  החודשית"). It does NOT audit or repair pages — `web-seo` does — does NOT decide what
  to write (`content-planner`) or write it (`article-writer`), and never publishes.
---

# seo-measure — the reading, the target, and the verdict

Search numbers mean something only against an earlier measurement of the same thing and
against a target somebody agreed to. This skill owns both: **it takes the reading,
records it, and says whether the site is where it should be.**

It is one of four, and each runs at its own pace:

| skill | owns | runs |
|---|---|---|
| `web-seo` | whether a page *can* be found: markup, sitemap, indexability, crawler access | before a publish, after a new page, weekly against the live site |
| **`seo-measure`** | whether it *is* found: the reading, the target, the verdict | every 28 days |
| `content-planner` | what to make next: the backlog, the competitor read, the brief | when a verdict or the owner asks for it |
| `article-writer` | the article, from an approved brief | per brief |

A reading that shows a page is not indexed, blocked or unreachable goes back to
`web-seo`. A verdict of *missed* that points at a gap goes on to `content-planner`. This
skill ends in a recorded reading, a verdict and one action — never in an edited page.

**What it knows is dated.** [references/knowledge.md](references/knowledge.md) is the
state of the evidence on a named day. Search changes under it, so the skill carries the
list of facts likely to have moved and re-checks them (§6). What running it taught is in
[LESSONS.md](LESSONS.md).

**It works for any site.** What the site is for and where its record is kept are named
in the site's own descriptor, `.claude/seo-site.json` — the shape is in `web-seo`'s
[site-descriptor.md](../web-seo/references/site-descriptor.md):

| descriptor key | what it tells this skill | without it |
|---|---|---|
| `state_dir` | where readings, targets, actions and the panel are kept | `.seo/` in the site's repo |
| `search_console`, `analytics` | the properties, and the command or credentials that read them | the owner's export or the UI |
| `blog_counter` | a first-party count of article reads, and how to read it | the blog's numbers are a floor, not a count |
| `brand_terms` | the pattern that separates branded queries from the rest | ask the owner once, and record it |
| `conversion_events` | the action the site exists for | ask; a site with no conversion has only an exposure target |

## Prerequisites

- **Tools:** Python 3 for `scripts/seo_state.py` and `scripts/volatile.py` (standard library only, nothing to install); a web search or fetch tool for the knowledge refresh; the site's own reading command where its descriptor names one.
- **Credentials:** Search Console and analytics credentials, named by the descriptor's `search_console` / `analytics` entries (e.g. `$KEYS_ROOT/services/google/search-console.json`). **No API client ships here**: the numbers arrive through a script the site already has, an export, or the UI. A prompt panel run through an engine's API needs that engine's key, which the owner supplies and this skill never stores.
- **MCP:** optional — Google's [`analytics-mcp`](https://github.com/googleanalytics/google-analytics-mcp) server, for reading GA4 (§3). It is installed on the machine, not shipped here; with no `mcp__analytics-mcp__*` tools in the session, take GA4's numbers from an export or the UI and say so.
- **Hub (`$APP_HUB`):** optional — where the descriptor points `state_dir` into a hub, that is where the record is; without one it lives in the site's repo.
- **Other tracks:** none required. `page-copy` and `writing-style` (writing-track) own the wording a verdict may point at.

## 0. Which run is this?

| the request | the run | section |
|---|---|---|
| the first time on a site, or a new site | **setup** — tools, indexes, baseline, proposed target | §2 |
| "how is the site doing", "are we on target", the monthly read | **review** — reading → verdict → one action | §3–§5 |
| "how many read the article", "check the funnel" | **a partial reading** — the one table asked for, with its date range, and nothing concluded beyond it | §3 |
| items overdue in `volatile.py due`, or "is this still true?" | **refresh** — re-check the dated facts | §6 |

"What should we write", "who are we up against" and "brief this" are `content-planner`'s.
A page's markup, a sitemap, a blocked crawler are `web-seo`'s.

## 1. Every run starts the same way

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/seo-measure/scripts/seo_state.py status
python3 ${CLAUDE_PLUGIN_ROOT}/skills/seo-measure/scripts/seo_state.py due
python3 ${CLAUDE_PLUGIN_ROOT}/skills/seo-measure/scripts/volatile.py due
```

1. Read the descriptor and `status`: what readings and targets exist. A site with
   nothing recorded is a **setup** run whatever was asked.
2. `due` says how old the last reading and the last live check are, and when each is
   next due. **A review asked for before its 28 days are up is taken only when the owner
   says why** — a suspected regression is a reason; curiosity is not, and the reading
   would be recorded as an extra one, outside the series.
3. Read [references/knowledge.md](references/knowledge.md), and `knowledge-updates.md`
   in the state directory if there is one — it wins where the two disagree.
4. **Check whether a Google core or spam update is rolling out** (the status page is in
   [references/volatile.json](references/volatile.json), item `core-updates`). During a
   rollout: no baseline, no verdict of "missed", no rewrite in response to a drop. Take
   a due reading anyway, mark it as taken mid-rollout with `seo_state.py annotate`.
5. If `volatile.py due` lists items, say so in the report; re-check the ones this run
   leans on before leaning on them (§6).

## 2. Setup — the first run on a site

In this order, because each step is the precondition of the next:

0. **The toolbox.** [references/tools.md](references/tools.md) lists what must exist
   (Search Console with API access or exports, a count of the conversion), what is
   recommended and free, and what is optional and paid. Report present / missing, write
   it to `toolbox.md` in the state directory, and **stop on a missing required tool**
   before proposing any target.
1. **Access and the audit** — `web-seo`: its `access_check.py`, `audit.py` and
   `live_check.py`. Do not re-implement them, and do not take a baseline from a site
   whose pages fail them: the baseline would measure the breakage.
2. **Indexes.** The site is verified in Search Console *and* Bing Webmaster Tools, the
   sitemaps are submitted, and a `site:` search in Brave returns it. Each engine answers
   from a different index ([knowledge.md](references/knowledge.md) §1).
3. **Record the baseline**: one `seo_state.py record` per site for the last complete
   28-day period, with at least `nonbranded_impressions`, `impressions`, `clicks`,
   `indexed`, `indexable` and the conversion count. Name the snapshot it came from in
   `--source`.
4. **Propose the target**: `seo_state.py propose --site <host>`. It names the stage and
   proposes a threshold or a growth target with its basis
   ([references/targets.md](references/targets.md)). Where most impressions are on
   queries Search Console does not name, it sets the target on total impressions and
   says so. **Show it to the owner; they approve or change it; only then `set-target`.**
   A baseline taken during a core update is provisional and says so.
5. **The prompt panel**: write `panel.json` in the state directory (15–30 prompts per
   site and language, in the three groups in targets.md) and take a first run, by hand
   or — if the owner agrees to the cost — through an engine's API.

The entity pass and the off-site board, which a setup used to end with, are
`content-planner`'s.

## 3. Take the reading

Every 28 days, and not sooner: nothing here moves faster, and a reading taken the
morning after a change reports it as a failure that has not happened yet. The one
exception is a regression check, and that is `web-seo`'s live check, not a reading.

What to collect, per property, against the baseline:

| | why |
|---|---|
| indexed / submitted | a page that is not indexed cannot be read at all |
| impressions and clicks, per query | impressions without clicks is a different problem from neither |
| pages that **lost** indexing since the last reading | the only finding here that is urgent — it goes to `web-seo` the same day |
| the conversion step this site exists for | §5 |
| for a blog with its own counter: opened / read / tool per article, and sources | the subsection below — analytics alone cannot be trusted for it |
| the AI tier | Search Console's generative-AI impressions and Bing's AI Performance (both UI-only — ask the owner for the export or the numbers), the panel's rates with their n, assistant referrals as a floor |

Then record it: `seo_state.py record …`, one per site.

### GA4 through `analytics-mcp`

When the session has the `mcp__analytics-mcp__*` tools, GA4 is read with them, not
from screenshots or exports — they answer the exact question, over the exact range,
the same way every period. The property comes from the descriptor's
`analytics.ga4_property`; when the descriptor has none, `get_account_summaries` lists
what the credentials can see — pick the property by name and say which one was read.

| question | tool |
|---|---|
| which accounts and properties are there | `get_account_summaries` |
| sessions / users / views per host, page, source, country, against the baseline's range | `run_report` — `dimensions` such as `hostName`, `pagePath`, `sessionSource`; `metrics` such as `sessions`, `activeUsers`, `screenPageViews` |
| the conversion step (§5) — the descriptor's `conversion_events` | `run_report` with `eventName`, or `run_funnel_report` for the steps in order |
| a custom dimension or event parameter by its API name | `get_custom_dimensions_and_metrics` first |
| "is the tag firing at all?" right after a deploy | `run_realtime_report` — minutes, not days |

Read with the same date range as the baseline, and end it **yesterday** — today is
still being processed and reads low. The server is read-only.

**Setting it up on a machine** (once, outside any repo): `pipx install analytics-mcp`,
then `claude mcp add analytics-mcp --scope user -e GOOGLE_APPLICATION_CREDENTIALS=<the
descriptor's analytics credentials> -e GOOGLE_CLOUD_PROJECT=<its project id> --
<pipx's analytics-mcp binary>`. A service-account JSON works as those credentials
when the account was added as a user inside GA4 and the Cloud project has the
Analytics Admin and Data APIs enabled. An empty `get_account_summaries` means the
credentials work but were never added to any GA4 property — the same mistake as a
Search Console 403.

A 403 from Search Console has two causes that look identical and have different fixes:
the API is switched off in the Cloud project, or nobody shared the property with the
service account. Check both before assuming either.

**GA4 gone quiet** — sessions at zero across all hosts — usually means the tag or the
measurement id moved, not that nobody visited. `run_realtime_report` while you load a
page yourself settles it in a minute; the tag itself is `web-seo`'s to repair.

### A blog — its own counter is the count, analytics is the undercount

A blog promoted to developers is read by exactly the people whose browsers block
`google-analytics.com`, so GA4 can show an article as "one user" — or no row at all —
while people are reading it (why: see
[LESSONS.md](../web-seo/LESSONS.md#ga4-saw-a-blog-that-was-being-read-as-one-nobody-read)).
Where the site counts its own reads first-party — the descriptor's `blog_counter` entry
says what it counts and how to read it — **that counter is the number, and GA4 is read
through the ratio between them, never on its own.** Without such an entry, say that the
blog's numbers are a floor, not a count.

Read four things per article, over the same range for both sources:

| number | healthy | worrying | what to do |
|---|---|---|---|
| **counter ÷ analytics** | stable from one reading to the next, whatever its size (2–5× is ordinary for a developer audience) | jumps or collapses between readings; or **below 1** | A steady ratio is a fact about the audience. A sudden change means one of the two broke: a below-1 ratio is almost always the counter failing, so check it before anything else. |
| **read ÷ opened** (reached the end) | roughly a third or more on a long article | under ~15% | People open and leave. Look at what the first screen promises against what the headline (and the post that shared it) promised. Compare languages: one translation far below the other is a translation problem. |
| **tool ÷ opened** (clicked the article's one call to action) | a few percent, and higher among readers who reached the end | zero while reads are healthy | People finish and are not offered a next step they want — a §5 problem, not a traffic one. |
| **sources** | each promotion shows up under its own name | almost everything `direct` | Some apps send no referrer, so their readers land in `direct`. Put `?utm_source=<channel>` on every link you share. Then compare which channel sends readers who **finish**, not only who open. |

A handful of opens is noise: the owner's own test loads look exactly like readers. Say
how many there are rather than turning three opens into a percentage.

## 4. Diagnose, then the verdict

**Read index coverage per property, never as a total** (why: see
[LESSONS.md](../web-seo/LESSONS.md#coverage-per-property-never-as-a-total)). Then place
each property in one of five states. They are not degrees of one problem; they have
different causes, different fixes and different owners.

| what you see | what it means | what helps | whose |
|---|---|---|---|
| **Not indexed / unknown to Google** | Google has not fetched the page, or never heard of it | Reachability: internal links from crawled pages, the sitemap, manual Request Indexing for a handful. Copy changes do nothing | `web-seo` |
| **Crawled — currently not indexed, across many pages** | Google fetched them and chose not to keep them — at scale, sometimes a verdict on the site as a whole | Fewer, better pages: merge or remove the thin and near-duplicate ones. Before reacting to a sudden spike, check for a reporting bug at Google | `content-planner`, with the owner |
| **Indexed, zero impressions** | Reachable, and competing for nothing anyone types | Relevance: the title, `h1` and first paragraph against the product's own words and what people search | `page-copy` / `writing-style` |
| **Impressions, few clicks** | Shown and not chosen | The title and meta description are the entire advert. Rewrite those first | `page-copy` / `writing-style` |
| **Clicks, no conversion** | People arrive and do not take the action | The funnel — §5 | the page's owner |

**Indexing is the floor, not the goal** (the standing example: see
[LESSONS.md](../web-seo/LESSONS.md#indexed-for-sixteen-months-and-never-once-shown)).

**The cheapest movement.** Search Console's query report, filtered to positions 5–20 —
already shown, not yet clicked. Moving position 11 to 6 costs a title and a paragraph;
ranking for a query that ranks nowhere costs a new page and months. For each such
query, check whether the page it ranks with actually targets it.

**Borrowed demand** — traffic arriving on a competitor's product name or a domain's
previous owner — is real and worth keeping, but it is not evidence that anything ranks
for what the product is, and it is never reported as if it were (why: see
[LESSONS.md](../web-seo/LESSONS.md#borrowed-demand-the-traffic-was-for-a-competitors-product)).

**The verdict.**

1. `seo_state.py review` gives each active target one of: **too early · blocked · on
   track · behind · below once · missed · met**. Only **blocked** and **missed** trigger
   work. *Too early* means leave the page alone; *below once* means wait a period.
2. Read what moved against the noise rules in targets.md: under twenty events, raw
   numbers and no percentage; a flag is not a regression; check a "trend" is not one
   query or one day.
3. **Blocked** → the blocker goes to `web-seo` (indexing, canonical, access).
   **Missed** → diagnose, then take **one** rung of the action ladder in targets.md,
   cheapest first. New content is rung four, not rung one — and when the rung is new
   content or a page that should not exist, the verdict goes to `content-planner` with
   the evidence.
4. Log it: `seo_state.py action --site … --metric … --what "…"`. The script stamps the
   date it can first be judged. Judge the actions whose date has come, in the report.
5. Bing's *grounding queries*, the striking-distance queries and the five-state table
   are handed to `content-planner` as demand evidence; they are not acted on here.

## 5. The funnel — the reason any of this exists

A site exists for one action, and the descriptor names it (`conversion_events`): a
store-badge click, a download, a sign-up. Where a portfolio gives some products away so
they bring people who may later buy a paid one, the click from one property to another
is that action, and an analytics event for it is the only direct evidence that the
arrangement works.

If sessions rise and the conversion stays at zero, that is a **linking and copy
problem, not a traffic problem** — and the fix is on the page, not in search (why: see
[LESSONS.md](../web-seo/LESSONS.md#no-product-site-linked-to-any-other)).

Audience overlap is real and should be respected: link where the readers of one
property plausibly want the other. Symmetry is not a reason; do not propose links just
to raise a number.

**Before any decision that leans on traffic numbers** — pricing, retiring a product,
deciding a positioning did not work — check the state first: a page that was never
crawled has not failed at anything (why: see
[LESSONS.md](../web-seo/LESSONS.md#low-downloads-were-never-a-pricing-signal-and-now-that-is-testable)).

## 6. Keeping itself current — three loops

**Per site — data.** Readings, targets and actions in the state directory are the
site's history. An outcome about one site stays there.

**Per method — lessons.** An outcome that would change how *every* site is judged goes
in [LESSONS.md](LESSONS.md), dated, as *expected / happened*. One that changes a
threshold also changes [calibration.json](calibration.json), with the same date in
both. Change a threshold from several sites or several periods, never from one.

**Per fact — the refresh.** `volatile.py due` lists the facts past their interval, each
with where to check it and what it changes.

1. Read the source named in `check` — the primary page, not a summary of it.
2. **Unchanged** → stamp it (`volatile.py checked <id>`). An unstamped item is an
   unchecked one.
3. **Changed** → say what was true, what is true now, and what in the method it
   changes. Then:
   - *In a session standing in this skill's own repository*: edit
     [references/knowledge.md](references/knowledge.md) (and the file named in
     `lives_in`), add the dated line to LESSONS.md, stamp the item, and tell the owner a
     release is needed for it to reach other machines.
   - *Anywhere else* (an installed copy is a cache the next update overwrites): append
     the finding to `knowledge-updates.md` in the state directory and stamp with
     `volatile.py --stamps <state_dir>/volatile-checked.json checked <id>`; report it,
     so the skill's maintainer can fold it in.
4. A change that contradicts a rule this skill, `web-seo` or `content-planner` has been
   applying is reported **first** in the run's report, above the numbers.

A full re-research is worth it once a year, or when a refresh finds the ground has
moved in several places at once. The old reports stay: they are the record of why a
rule was written.

## 7. The scorecard

The scorecard in targets.md: one verdict line first — on track, blocked or missed, and
the single most important action — then the table (metric · now · before · target ·
band · state), which of the five states each property is in, movers, the AI tier with
its n, what was done and whether its window has passed, what is next with its re-check
date, and the caveats. For a blog with its own counter, the counter's numbers come
first and GA4's beside them, never GA4's alone.

Say what is not known. No percentage on a base under twenty. Never average a
well-indexed property together with one that has nothing indexed. Never report an
average position or a CTR for a whole site. And say what the skill did **not** do:
every export it asked the owner for.

The scorecard is saved as `reports/<YYYY-MM-DD>.md` in the state directory, so the next
review, and anyone asking "what did the last reading say", has it without a rerun.

## Report

§7 is what the owner reads about the site. This is the account of the run itself, given
when it ends, in the conversation and in the user's language:

- **Read** — the descriptor, `seo_state.py status` and `due`; where Search Console's and
  GA4's numbers came from (`analytics-mcp`, the site's reading command, an export, the
  UI), the 28 days read and the baseline they were compared with; `knowledge.md` and
  `knowledge-updates.md`; whether a Google update was rolling out.
- **Wrote** — what the run left in the state directory: a reading, a target proposed or
  set, an action, an annotation, the scorecard under `reports/`, `panel.json`,
  `toolbox.md`, `knowledge-updates.md`. No page was edited and nothing was deployed.
- **Decided** — the verdict per target and the one rung taken; the basis of a proposed
  target; which of the five states each property is in.
- **Sources** — each number to its snapshot or export and date; each rule to its
  section of `knowledge.md`.
- **Open** — a target awaiting the owner's approval; exports asked for; what was sent to
  `web-seo` (a blocker) and to `content-planner` (a gap); `volatile.py` items due; the
  date the next reading is due, and the date each action can first be judged.

The same entry is appended to `content-log.md` in the state directory — a site's
reading is about no one app.

## Boundaries

- **It does not audit or repair pages.** `web-seo` owns the markup, the sitemap,
  indexability and crawler access, and the three points at which they are checked.
- **It does not decide what to write.** `content-planner` keeps the backlog and writes
  the brief; `article-writer` writes from it.
- **It does not edit wording.** `page-copy` writes an app page's words, into the hub;
  `writing-style` edits wording that exists.
- **It does not set the target — it proposes one.** The owner approves it.
- **It does not run on its own.** A reading is taken when asked; `seo_state.py due`
  is how every other skill says that one is due.
- **It does not set up measurement or hold credentials**, and it ships no API client.
- **It does not invent.** No percentage on a base under twenty, no number without the
  snapshot it came from.
