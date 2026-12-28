# Targets — what to aim at, and how to tell a miss from "too early"

The numbers this file names (stage thresholds, growth rate, lags, noise bars) live in
[../calibration.json](../calibration.json), so they can be tuned from what the sites
actually did. `../scripts/seo_state.py` applies them.

## The one exposure target

Per site, per 28-day period: **non-branded impressions** — how often the site was shown
to someone who did not already type its name. It has a precondition and an outcome:

- **Precondition — index coverage.** Every page that deserves indexing is indexed, with
  Google's chosen canonical agreeing with the page's own. Until this holds, an exposure
  target is untestable: a page Google has not fetched has not failed at anything.
- **Outcome — the site's conversion.** The one action the site exists for: a store-badge
  click, a download, a form sent, a sign-up. The descriptor names it
  (`conversion_events`). Exposure that never moves it is a page or funnel problem, and
  `web-seo` §6 is where that is diagnosed.

Why non-branded impressions and not clicks: at small volume clicks are noise (30 clicks
a period cannot distinguish a 30% change from nothing), and AI answers remove clicks
without removing exposure. Why not total impressions: a brand search is someone who
already found you.

**When the split cannot be measured.** Search Console withholds rare queries, and on a
small site that is most of them — the first baseline taken with this skill had between
60% and 100% of every site's impressions on queries Google did not name. Below the
named share in `calibration.json` (`brand_split.min_named_share`) the non-branded figure
is a count of a handful of rows, not a measure, and `seo_state.py propose` sets the
target on **total impressions** instead, reporting the branded figure beside it. The
split becomes the target again when the named share rises above the bar — which is
itself a sign the site has left the long tail of withheld queries.

Brand split: Search Console's branded filter is UI-only, so the descriptor carries
`brand_terms` (a regex: the brand, product names, common typos, transliterations).
Report three numbers — branded, non-branded, and *hidden* (totals minus the sum of the
rows; rare queries are withheld, often close to half of all clicks). Take totals from a
request with **no** `query` dimension, and never mix by-page and by-property totals.

## What else is recorded each period

| tier | metric | source | role |
|---|---|---|---|
| health | indexed ÷ published, canonical agreement | URL Inspection (`web-seo` snapshot) | gate |
| exposure | **non-branded impressions** | Search Console + brand pattern | **the target** |
| exposure | impressions, pages with ≥1 impression, distinct non-branded queries | Search Console | breadth — steadier than sums at low volume |
| exposure | branded impressions | Search Console | awareness created anywhere, AI answers included; watch, no target |
| AI | generative-AI impressions (Google) | Search Console UI — manual | watch |
| AI | citations, cited pages, grounding queries (Bing/Copilot) | Bing Webmaster Tools UI — manual | watch; the grounding queries are topic ideas |
| AI | citation rate and mention rate on the prompt panel | the panel (below) | target only after two baseline runs |
| AI | sessions referred by assistants | analytics, own source pattern | a **floor** — most assistant traffic arrives with no referrer |
| engagement | clicks; pages with ≥1 non-branded click | Search Console | lagging, wide band |
| conversion | **the conversion event**, by source group | analytics or a first-party counter | **the outcome** |

**Never a target:** site-wide average position (ranking for new queries at position 40
makes it worse while the site improves), site-wide CTR (mix-driven, and AI Overviews
depress it whatever you do), domain authority, "SEO scores", total sessions.

Analytics is fit for ratios and trends on the same population, not for absolute counts:
a developer audience blocks it at roughly half, and not at random. Absolute demand comes
from Search Console, a first-party counter, or the store's own numbers.

## Setting the target

1. **Baseline** — the last 28 complete days ending three days ago; when history exists,
   the three periods before it too, for a trailing growth rate. **Not during a core
   update's rollout**: take it after the rollout ends, or mark it provisional.
2. **Stage**, from the baseline's non-branded impressions:
   - *pre-traction* (below `stages.pre_traction_below`) — no growth-rate target; the
     noise band is wider than any plausible growth. Targets are **inputs** (pages
     indexed, pages published or refreshed, inbound links placed) and one **threshold**
     ("the first N non-branded impressions in a period").
   - *emerging* — target = baseline × (1 + g)³ over three periods, where g is the site's
     own trailing median growth once there are three periods, else `growth.default`.
     Cross-check against the bottom-up sum: for each query already at positions 5–30,
     impressions × (the site's own CTR at the target position − its current CTR), top
     twenty, discounted by half.
   - *established* — growth from the site's own history, plus position targets on a
     fixed query set.
3. **Write it with its window**: value, date, the lag of the indicator, and the noise
   band below which a miss counts. `seo_state.py propose` prints exactly this, and the
   owner approves or changes it before `seo_state.py set-target` records it. **The skill
   proposes; the owner sets.**
4. **Restate at most once a quarter**, with the reason written into the target file.

## Reviewing it — only two states trigger work

`seo_state.py review` classifies each target each period.

| state | when | what to do |
|---|---|---|
| **too early** | less time has passed since the last relevant change than that indicator's lag, and the leading indicators are green | nothing. Re-check at the lag date. Never rework a page inside its window |
| **blocked** | a leading indicator is red — not indexed, wrong canonical, stale deploy, bot access refused, no impressions four weeks after indexing | fix the blocker now; the clock restarts |
| **behind** | the window is still open and the value is under the pace line by more than the noise band | watch; nothing to do yet |
| **below once** | the window has passed and the value is under target and under the noise band, for the first period | wait for the next period before calling it missed |
| **missed** | the window has passed, leading indicators are green, the value is under target **and** under the noise band, **two periods running** | diagnose, choose **one** intervention from the ladder |
| **on track / met** | inside or above the band | carry on; record what was done |

**The target was wrong** is not a state the script gives. It is `seo-measure`'s
conclusion when the first three periods disprove the growth or CTR assumption the target
was built on: restate once, with the reason.

Lags (from `calibration.json`): indexing — days to two weeks; first impressions — one to
four weeks; position and non-branded impressions — two to eight weeks; clicks and AI
citations — four to twelve; conversions and branded growth — eight to sixteen.

## Noise — when a change is a change

Counts behave like Poisson: a true rate of N has a spread of about √N.

| count | 95% band |
|---:|---|
| 10 | 4–17 (±60%) |
| 30 | 19–41 (±37%) |
| 100 | 80–120 (±20%) |
| 400 | 360–440 (±10%) |
| 1,000 | 940–1,060 (±6%) |

- Compare two counts with z = (A − B) ÷ √(A + B). Flag at |z| > 2; call it a regression
  only at |z| > 3 or two flagged periods running — with several sites and several
  metrics, a 95% rule cries wolf most weeks.
- **Under 20 events, report the two raw numbers, never a percentage.**
- Before calling a site-wide trend, check that the change is not one query, one page or
  one day; if it is, report that item.
- Whole weeks only. A 28-day period holds four of each weekday, which is why it beats a
  calendar month.
- Annotate what moves the numbers from outside: core and spam updates, reporting changes
  at Google, a consent banner, a launch post. `seo_state.py annotate` keeps them beside
  the readings.

## The action ladder — cheapest first

When a target is **missed**, take the first rung that applies, one change at a time so
its result can be attributed, and log it with `seo_state.py action` (the re-check date
is the action date plus the indicator's lag).

1. **Indexing or canonical** wrong → `web-seo` (reachability, internal links).
2. **Shown, not chosen** — high impressions, low CTR on a query → title and opening
   text; `writing-style` for the wording.
3. **Almost there** — queries at positions 5–20 → strengthen the page that already ranks
   (say the phrase properly, add the missing sub-answer, add inbound internal links).
4. **A query gap** seen in Search Console or in Bing's grounding queries, with no page
   that owns it → a content decision: [content-plan.md](../../content-planner/references/content-plan.md), then a brief.
5. **Pages fine, nobody knows the site exists** → [offsite.md](../../content-planner/references/offsite.md).
6. **Three periods of honest work and still missed** → the target was wrong.

## The prompt panel — the only direct view of AI answers

A fixed set of prompts, versioned in the state directory (`panel.json`): 15–30 per site
and language, in three groups — *category* prompts that name no brand, *comparison*
prompts that name alternatives, and *branded* sanity prompts. Never edit a prompt in
place: retire it and add a new one, with dates.

- Answers are not deterministic, so the measure is a **rate**: the share of runs where
  the brand is mentioned, and the share where one of the site's URLs is cited. Run each
  prompt several times per engine, and report the rate with its n — at 100 runs a rate
  near 10% carries about ±6 points.
- Record per run: engine, model, date, language, location, whether the brand was
  mentioned, which of our URLs were cited, which other domains were cited (they are the
  off-site target list — [offsite.md](../../content-planner/references/offsite.md)).
- **Zero cost:** run it by hand in a clean browser profile, ten prompts a month. **A few
  dollars a month:** the engines' own APIs with web search (OpenAI, Anthropic, Gemini,
  Perplexity) — say what it costs and let the owner decide; this skill ships no client
  and holds no key. An API answer is an index of *retrievability*, not what a consumer
  sees, and none of them reproduces Google's AI Overviews.
- A paid tracker starts at tens of dollars a month per site and adds scraping of the
  consumer UIs. For a site with near-zero citations it is not worth buying yet.

## The scorecard

One page, same shape every period, numbers before narrative:

1. Site, period, data freshness per source, annotations inside the period.
2. **One verdict line**: on track / blocked / missed, and the single most important action.
3. The table: metric · this period · previous · target · band or z · state. Grouped
   health → exposure → AI → engagement → conversion.
4. Movers: queries and pages up and down, new queries, pages that lost impressions.
5. Actions: what was done last period and whether its window has passed; what is next,
   each tied to a metric and a re-check date.
6. Caveats: known undercounts, any definition that changed.

For several sites add one roll-up row each: indexed share, non-branded impressions,
clicks, conversions, state.
