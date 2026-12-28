# The toolbox — what must exist for this skill to work, and what is optional

Checked at setup, and reported as a table: **present · missing · not needed here**. A
missing required tool is the first line of the setup report, above any number — without
it the run produces opinions, not measurements. Everything in the first two tiers is
free.

## Required — without these there is nothing to judge

| tool | what it gives | without it |
|---|---|---|
| **Google Search Console**, the site verified as a *Domain* property | impressions, clicks, queries, index coverage per URL — the only first-party record of how Google sees the site | no exposure target can be set or checked. The skill can still audit access and pages, and says that is all it did |
| **API access to it** — a service account added as a user of the property, or the owner's export of the Performance and Pages reports each period | the same numbers every period, in the same shape | the owner exports by hand each month; slower, and the record depends on someone remembering |
| **A count of the site's conversion** — an analytics property (GA4 or any other) with the conversion as a named event, or a first-party counter | whether exposure turns into the thing the site exists for | the site has an exposure target and no outcome to check it against |
| **The site's repo and its publish command** | the audit reads the files; a fix that is not published does not exist | — |
| **A web search or fetch tool in the session** | the live checks: access, core-update status, the result page for a topic, the knowledge refresh | the skill works from its dated knowledge alone and says so |

## Strongly recommended — free, and each closes a blind spot

| tool | the blind spot it closes |
|---|---|
| **Bing Webmaster Tools**, every host verified, sitemap submitted | Bing's index is what Copilot answers from; its **AI Performance** report is the only free first-party count of AI citations that names the queries. Also the place IndexNow reports to |
| **IndexNow**, a key file and a ping on publish | changed pages reach Bing, Yandex and others in minutes rather than weeks |
| **Programmatic analytics access** — for GA4, Google's `analytics-mcp` server on the machine | conversions and assistant referrals read the same way every period instead of from screenshots |
| **The host's or CDN's bot log** — an AI-bots ruleset in *log* mode, or the CDN's crawler report | whether AI search and user-triggered bots really reach the pages. `access_check.py` tests user-agent rules only; the log shows the real bots, and a user-triggered fetch is the nearest free thing to an "AI impression" |
| **A first-party counter** for a site read by developers | analytics is blocked by roughly half of that audience, and not at random |
| **A page-speed measurement** — Lighthouse locally, or Google's PageSpeed API with a free key | Core Web Vitals, which the offline audit cannot see |
| **The free webmaster tier of a link index** (several vendors give a verified site its own backlink and keyword data at no charge) | who links to the site — otherwise invisible until Search Console's sampled Links report |
| **A clean browser profile** | the manual prompt panel and the live result-page checks |

## Optional, paid — in the order worth buying

Offer these to the owner with the cost; never assume one. For each: what it adds, and
when it starts paying for itself.

| # | tool | adds | buy when | rough cost (2026-11; re-check before quoting) |
|---|---|---|---|---|
| 1 | **The answer engines' own APIs with web search** — for an automated prompt panel | the only direct, repeatable view of whether the site is mentioned and cited, as a rate with an error band | as soon as AI visibility is a goal; it is the cheapest paid item and the one with no free substitute beyond ten prompts by hand | a few dollars a month per site; one engine has a free monthly allowance |
| 2 | **A pay-per-use search-data API** (result pages and keyword volumes by the query) | real search volumes and competitors' ranking pages, without a subscription | when content planning is regular and "no reliable volume number" starts costing decisions | cents per query; a planning session is a dollar or two |
| 3 | **A full SEO suite** (keyword research, competitors' backlinks, rank history) | competitor link profiles and gap analysis at scale | when the site is past pre-traction and competes for terms others actively defend | from about a hundred dollars a month — out of proportion for a site under a few thousand impressions |
| 4 | **An AI-visibility tracker** | the consumer interfaces themselves, including Google's AI Overviews, which no API reproduces | when item 1 shows a non-trivial citation rate worth defending | tens to hundreds of dollars a month, often per site |
| 5 | **Longer log retention or a log drain at the host** | a history of bot hits, where the free view keeps a day | when the bot log has become a metric that is read every period | cents to a few dollars a month at small volume |

**Not worth buying at any size this skill is aimed at:** a daily rank tracker (Search
Console already gives position, and average position is not a target), a
directory-submission service, an "indexing" service, anything that sells a guaranteed
citation.

## What the skill does with the answer

- Every missing **required** tool: stop and say what is needed and how to get it, before
  proposing a target.
- Every missing **recommended** tool: one line in the report with the blind spot it
  leaves, and keep going.
- Paid tools: mention the one that would have changed a decision **in this run**, with
  its cost — not the whole list every time.
- Record the toolbox in the state directory (`toolbox.md`), so the next run does not
  ask again and a reviewer can see what the numbers were and were not based on.
