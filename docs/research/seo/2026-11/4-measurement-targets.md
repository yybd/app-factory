# 4 — Measurement, KPIs and targets for small static sites (state of play, November 2026)

Research date: 2026-11-15. Scope: about eight small static sites on Vercel, zero or near-zero budget, an AI coding agent that can run scripts, curl, and read GA4 through Google's analytics-mcp server.

**Evidence strength used below**

- **A** — primary source (vendor documentation or vendor blog) fetched and read during this research.
- **B** — several independent secondary sources agree, or one reputable study; primary not read.
- **C** — single secondary source, vendor marketing, or practitioner blog; treat as directional.
- **K** — from the researcher's prior knowledge of the documentation, not re-fetched today; verify before hard-coding.

Anything marked **PAID** costs money. Contradictions are collected in section 12.

---

## 1. Google Search Console

### 1.1 What the API exposes now

| Surface | State in Nov 2026 | Evidence |
|---|---|---|
| Search Analytics `query` | Dimensions `country, device, page, query, searchAppearance, date, hour`. `type`: `web, image, video, news, discover, googleNews`. Filters: `contains, equals, notContains, notEquals, includingRegex, excludingRegex` (RE2), `and` groups only. `rowLimit` 1–25,000 (default 1,000), `startRow` paging. `dataState`: `final` (default), `all` (fresh, may change), `hourly_all` (with `hour` dimension). Response carries `metadata.first_incomplete_date` / `first_incomplete_hour`. Dates are Pacific Time. | A — https://developers.google.com/webmaster-tools/v1/searchanalytics/query (fetched 2026-11-15) |
| Hourly data | Added to the API April 2025: `hour` dimension + `hourly_all`, up to 10 days back (UI shows 24 h). | A/B — https://developers.google.com/search/blog/2025/04/san-hourly-data |
| Branded / non-branded filter | UI only. Announced 2025-11-20, available to all eligible sites since 2026-03-11. Classification is AI-assisted (catches typos, other languages, unique product names), "may occasionally misidentify". **Only for top-level properties** — not URL-path or subdomain properties — and only with "sufficient volume of queries and impressions". The announcement does not mention the API, and the API reference has no such field. | A — https://developers.google.com/search/blog/2025/11/search-console-branded-filter |
| Query groups | Search Console Insights card (late 2025) clustering similar queries; UI only, no API field seen. Launch date disputed (Oct vs Dec 2025). | B/C — secondary coverage only |
| Generative AI performance reports | Announced 2026-06-03; "rolled out to all websites worldwide" as of 2026-08-31. Separate views for Search (AI Overviews + AI Mode together) and Discover. **Impressions only** — no clicks, CTR, position, and no query dimension. Dimensions: pages, countries, devices (Search only), dates (hourly/daily/weekly/monthly). The data is also still included in the main Performance report, so never add the two. | A — https://developers.google.com/search/blog/2026/06/gen-ai-performance-reports |
| AI Overviews vs AI Mode separable? | **No.** The official post names both as examples of one report; secondary sources confirm no split. One blog claiming separate Search Appearance filters is contradicted by the rest. | A + B |
| Gen-AI report in the API? | **Not found.** Not in the API reference; one developer reports probing six `type` values, all rejected (Aug 2026). Treat as UI/manual-export only. | A (absence in reference) + C — https://chudi.dev/blog/search-console-generative-ai-report |
| `searchAppearance` | Still the only way to see rich-result classes via API. FAQ rich results stopped showing 2026-05-07; the FAQ value was scheduled for deprecation Aug 2026. | A — API reference |
| URL Inspection API | `index.inspect`: 2,000 queries/day and 600/minute **per site** (per-project 10M/day). Returns coverage state, last crawl time, Google-selected canonical, robots/indexing verdicts, rich-result and mobile results. Read-only: it cannot request indexing. | A — https://developers.google.com/webmaster-tools/limits |
| Search Analytics quotas | 1,200 QPM per site and per user; 30M QPD / 40,000 QPM per project; plus unpublished short-term (10 min) and long-term (1 day) "load" quotas — grouping/filtering by `page` + `query` over long ranges is the expensive shape. | A — same page |
| Sitemaps API | `sitemaps.list / get / submit / delete`; returns `lastSubmitted`, `lastDownloaded`, `errors`, `warnings`, `isPending`, per-type `submitted` counts. The `indexed` count has been unreliable/absent for years — do not build a KPI on it. | K |
| Indexing API | Officially only for `JobPosting` and `BroadcastEvent` pages. Not a tool for ordinary pages. | K |
| Bulk export | BigQuery bulk data export (daily, no row cap, includes anonymized-query aggregates as a flagged row). Free to set up; BigQuery sandbox/free tier easily covers sites this small. Only starts collecting from the day it is enabled. | K |

### 1.2 Limits that matter for a small site

- **Data delay.** `final` data is typically 2–3 days behind; `dataState: all` returns fresher, still-changing data; hourly data has a few hours' lag. Practical rule: a daily script should read `final` for day D-3 and overwrite the last 3 days on every run. (B/K — the 2–3 day figure is ubiquitous but was not re-read on a Google page today.)
- **Retention.** 16 months. Anything older exists only if you stored it. This is the single strongest reason to snapshot from day one. (K)
- **Row limits.** 25,000 rows per request (A). Total retrievable per day and search type is capped at Google's "top rows" (commonly quoted 50,000) (B). Irrelevant at this size.
- **Anonymized queries.** Rare queries are withheld for privacy and appear in totals only when you do *not* group by query. Ahrefs' study found about 46% of clicks belong to hidden queries on average, with huge per-site variance; small sites with long-tail traffic are hit hardest. (B — https://ahrefs.com/blog/gsc-anonymized-queries/ ) **Consequence: always take totals from a query with no `query` dimension; use query-level rows only for ranking, never for sums.**
- **Aggregation.** By-property counts one impression per query per site; by-page counts per URL. Grouping or filtering by `page` forces by-page. Totals therefore differ by request shape — fix one shape per KPI and never mix. (A)
- **Position.** Average of the topmost position, impression-weighted, only for searches where the site appeared at all. See section 5.

### 1.3 Domain vs URL-prefix properties

- A **Domain property** (`sc-domain:example.com`, DNS TXT verification) covers every subdomain and protocol. A **URL-prefix property** (`https://www.example.com/`) covers only that prefix. (K)
- For a studio with a main domain plus product subdomains, verify **one Domain property per registrable domain** (needed for the branded filter, which only works on top-level properties — A) **and** add URL-prefix properties for each subdomain you want to read in isolation. Subdomain data can also be isolated inside the Domain property with a `page` regex filter.
- API `siteUrl` must be URL-encoded: `sc-domain%3Aexample.com` or `https%3A%2F%2Fwww.example.com%2F`.

### 1.4 Service-account auth (free)

1. Google Cloud project → enable "Google Search Console API".
2. Create a service account, download the JSON key (store outside every repo).
3. In Search Console → Settings → Users and permissions, add the service account's email as a user. "Restricted" is enough for Search Analytics and sitemaps read; URL Inspection needs Full or Owner in practice (K — verify), and sitemap submit needs Full.
4. Scope: `https://www.googleapis.com/auth/webmasters.readonly` (or `.../webmasters` for sitemap submit).

Known trap (K): a service account can be added as a user of a Domain property like any other account, but it cannot *verify* one unless you use the Site Verification API; verify with your human account first, then add the service account.

### 1.5 Minimal call shapes

```bash
# token from a service-account key (gcloud is the shortest path)
TOKEN=$(gcloud auth print-access-token --scopes=https://www.googleapis.com/auth/webmasters.readonly)
SITE='sc-domain%3Aexample.com'

# totals per day (no query dimension = includes anonymized queries)
curl -s -X POST "https://www.googleapis.com/webmasters/v3/sites/$SITE/searchAnalytics/query" \
  -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' -d '{
  "startDate":"2026-10-01","endDate":"2026-10-28",
  "dimensions":["date"],"type":"web","dataState":"final"}'

# non-branded by hand: exclude a brand regex (RE2, case-insensitive)
... -d '{"startDate":"2026-10-01","endDate":"2026-10-28","dimensions":["query"],
  "dimensionFilterGroups":[{"filters":[{"dimension":"query","operator":"excludingRegex",
  "expression":"(?i)brand|brnd|product ?name"}]}],"rowLimit":25000}'

# fresh hourly (last days), for a post-deploy sanity check
... -d '{"startDate":"2026-11-13","endDate":"2026-11-15","dimensions":["hour"],"dataState":"hourly_all"}'

# URL inspection
curl -s -X POST 'https://searchconsole.googleapis.com/v1/urlInspection/index:inspect' \
  -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"inspectionUrl":"https://www.example.com/page/","siteUrl":"sc-domain:example.com"}'
# read: inspectionResult.indexStatusResult.{verdict,coverageState,lastCrawlTime,googleCanonical,userCanonical,robotsTxtState,indexingState}

# sitemaps
curl -s -H "Authorization: Bearer $TOKEN" "https://www.googleapis.com/webmasters/v3/sites/$SITE/sitemaps"
```

Python equivalent: `google-auth` + `googleapiclient.discovery.build("searchconsole","v1",credentials=...)` → `.searchanalytics().query(siteUrl=..., body=...)`, `.urlInspection().index().inspect(body=...)`, `.sitemaps().list(siteUrl=...)`. (K)

**Brand split without the UI filter:** because the branded filter is not in the API, compute it yourself with a per-site brand regex (brand, product names, common typos, transliterations). Caveat: the anonymized share cannot be split, so report three numbers — branded, non-branded, hidden.

---

## 2. Bing Webmaster Tools

| Item | State | Evidence |
|---|---|---|
| API protocol | SOAP and POX/HTTP endpoints were announced as retired on 2026-08-31; the JSON endpoint remains: `https://ssl.bing.com/webmaster/api.svc/json/<Method>?apikey=<KEY>`. Responses are wrapped in a `d` node. | B — https://www.seroundtable.com/bing-webmaster-tools-soap-pox-apis-retire-41805.html (quotes the Microsoft notice); primary page not read |
| Auth | API key generated in Bing Webmaster Tools → Settings → API access (one key per user, all verified sites); OAuth 2.0 also offered. | K |
| Useful methods | `GetQueryStats`, `GetPageStats`, `GetRankAndTrafficStats`, `GetQueryPageStats`, `GetCrawlStats`, `GetCrawlIssues`, `GetUrlInfo`, `GetUrlSubmissionQuota`, `SubmitUrl`, `SubmitUrlBatch`, `GetFeeds`/`SubmitFeed` (sitemaps). All take `siteUrl`. | K + C (method list in third-party docs) |
| URL submission quota | Per-site, variable (site age/impressions); check with `GetUrlSubmissionQuota`. | B |
| IndexNow | `POST https://api.indexnow.org/indexnow` with `{"host","key","keyLocation","urlList":[...]}` — up to 10,000 URLs per request. Key file at the site root, `text/plain`, body = the key, 200 with no redirect. Consumed by Bing, Yandex, Naver, Seznam, Yep. **Google does not consume IndexNow.** | B/K |
| AI Performance report | **Public preview since 2026-02-10.** Free for any verified site. Covers citations in Microsoft Copilot, AI summaries in Bing, and "select partner integrations". Metrics: Total Citations, Average Cited Pages (daily unique pages cited), Grounding Queries (a *sample* of the retrieval phrases the AI used — not the user's prompt), page-level citation counts, trend over time. No placement, no clicks. | A — https://blogs.bing.com/webmaster/February-2026/Introducing-AI-Performance-in-Bing-Webmaster-Tools-Public-Preview |
| June 2026 additions | 2026-06-16, preview: **Intents** (informational/commercial/navigational/…), **Topics** (clusters), **Citation Share** (your % of all citations shown for a grounding query; no competitor names), **Compare** (period over period). | A — https://blogs.bing.com/search/June-2026/New-AI-Visibility-Insights-in-Bing-Webmaster-Tools-Intents-Topics-Citation-Share-Compare |
| API for AI Performance | **None documented.** Neither official post mentions an API or export; third-party guides say CSV/Excel export from the UI only. | A (absence) + C |

Minimal shapes:

```bash
curl -s "https://ssl.bing.com/webmaster/api.svc/json/GetQueryStats?siteUrl=https%3A%2F%2Fwww.example.com%2F&apikey=$BING_KEY"
curl -s "https://ssl.bing.com/webmaster/api.svc/json/GetUrlSubmissionQuota?siteUrl=https%3A%2F%2Fwww.example.com%2F&apikey=$BING_KEY"
curl -s -X POST 'https://api.indexnow.org/indexnow' -H 'Content-Type: application/json; charset=utf-8' \
  -d '{"host":"www.example.com","key":"<key>","keyLocation":"https://www.example.com/<key>.txt","urlList":["https://www.example.com/new-page/"]}'
```

Why Bing matters more than its search share: ChatGPT search and Copilot both lean on Bing's index, so "indexed in Bing" is a precondition for citations there (B/K), and the AI Performance report is currently the only free first-party citation count with query-level data anywhere. Its weakness for a tiny site is volume: expect zeros or single digits, and remember grounding queries are sampled.

---

## 3. Measuring AI visibility for free or cheap

Four independent signals, each incomplete. Use all four and never present one as "AI visibility".

### 3.1 GA4 referrals from assistants

- **Native channel.** GA4 added an "AI Assistant" channel to the Default Channel Group on 2026-05-13 (medium reported as `ai-assistant`). The list of recognized sources is not fully published; secondary sources disagree on whether Claude and Perplexity are included, and it excludes Google's own AI Overviews/AI Mode (those clicks are plain Google organic). (B — https://www.searchenginejournal.com/google-analytics-adds-ai-assistant-as-default-channel-group/574974/ ; list contents C)
- **Therefore keep your own regex**, matched on *source only* (do not require medium = referral — ChatGPT appends `utm_source=chatgpt.com` with no medium, which GA4 can file as Unassigned) (B/C):

```
(?i)(chatgpt\.com|chat\.openai\.com|openai\.com|perplexity\.ai|claude\.ai|anthropic\.com|gemini\.google\.com|copilot\.microsoft\.com|copilot\.com|bing\.com/chat|you\.com|phind\.com|meta\.ai|chat\.mistral\.ai|deepseek\.com|grok\.com|x\.ai|duckduckgo\.com/aichat|kagi\.com)
```

  Through analytics-mcp `run_report`: dimensions `sessionSource`, `sessionMedium`, `landingPagePlusQueryString`, metrics `sessions`, `engagedSessions`, `keyEvents`; filter `sessionSource` `PARTIAL_REGEXP` with the pattern above. Also pull `sessionDefaultChannelGroup = AI Assistant` and report both, so drift between Google's list and yours is visible.
- **Undercount is large and structural.** Mobile assistant apps often send no referrer; one vendor dataset (Feb 2026, 446k visits) puts 70.6% of AI-origin traffic in Direct by default; a reference table estimates ChatGPT's mobile apps near 100% dark, Gemini's ~91%, Perplexity's ~30%. ChatGPT's UTM tagging has broken at least once for about a week. (C — https://www.searchpilot.com/resources/blog/how-does-ai-traffic-show-up-in-analytics , https://clickport.io/blog/chatgpt-direct-traffic-ga4 ) Treat GA4 AI sessions as a **floor**, and watch Direct landings on deep pages as a weak proxy.
- **Google AI Overviews / AI Mode clicks are not separable in GA4 at all** — they arrive as google / organic. The only Google-side AI number is impressions in the Search Console gen-AI report (section 1.1).

### 3.2 Edge/server logs: AI crawlers and user-triggered fetchers

Three classes, which mean different things (B — e.g. https://momenticmarketing.com/blog/ai-search-crawlers-bots , Vercel's verified-bot directory A):

| Class | Examples | What a hit means |
|---|---|---|
| Training crawlers | `GPTBot`, `ClaudeBot`, `CCBot`, `Meta-ExternalAgent`, `Applebot-Extended`/`Google-Extended` (robots tokens, not separate fetchers) | Content may enter training. Not a visibility signal. |
| Search/index crawlers | `OAI-SearchBot`, `Claude-SearchBot`, `PerplexityBot`, `MistralAI-Index`, `bingbot`, `Googlebot` | The page is eligible to be retrieved. **Leading indicator** (like crawl coverage). |
| User-triggered fetchers | `ChatGPT-User`, `Claude-User`, `Perplexity-User`, `MistralAI-User`, `Meta-ExternalFetcher`, `DuckAssistBot`, `Gemini-Deep-Research`, `Google-Agent` | **A real person's question caused this fetch.** The closest free thing to an "AI impression". Often ignore robots.txt. |

User agents are spoofable; verify against vendor-published IP ranges or rely on a platform's verification.

**What Vercel offers (per plan):**

| Capability | Hobby | Pro | Notes | Evidence |
|---|---|---|---|---|
| AI Bots managed ruleset, action **Log** (or Deny), crawlers and assistants separately | yes, free | yes, free | Off ("Allow") by default. Vercel maintains the bot list. CLI: `vercel firewall rules edit ai-bots ...`. | A — https://vercel.com/docs/bot-management |
| Firewall → Traffic page: filter by rule, group by **User Agent**, **Request Path**, IP, ASN, country | yes | yes | Window is the past day / hour / live 10 minutes — no long history. | A — https://vercel.com/docs/vercel-firewall/firewall-observability |
| Firewall REST: `GET /v1/security/firewall/events/summary` (aggregate counts by filter) | listed | listed | Exists in the REST reference; fields and plan gating not read. | A (existence only) |
| Runtime logs (`vercel logs`, dashboard) with Request User Agent | 1 hour retention | 1 day | **30 days only with Observability Plus (PAID).** Static requests appear only when served from cache; "to get all static logs check Log Drains". CLI default: last 100 entries, 30 minutes. | A — https://vercel.com/docs/logs/runtime |
| Observability: verified-bot badges on Edge Requests | view | view | Querying `bot name / bot category / bot verified` needs **Observability Plus (PAID**, ~$1.20 per 1M events — C). | A — https://vercel.com/changelog/view-and-query-bot-verification-data-in-vercel-observability |
| Drains (logs incl. static, to any HTTPS endpoint) | no | yes | **PAID usage: $0.50 per GB** of uncompressed JSON. For eight tiny static sites this is cents per month, but needs an endpoint to receive and store. | A — https://vercel.com/docs/drains |
| Web Analytics drain / public Web Analytics API | — | — | Exists (changelog title seen); not investigated. | A (existence only) |

Zero-budget recipe on Pro, in order of effort:

1. Turn on the AI Bots ruleset in **Log** mode on every project (free, 2 minutes each). Once a day, read Firewall → Traffic grouped by user agent, or call the firewall summary endpoint, and store counts by bot class and path. The one-day window means a missed day is lost — accept gaps or automate.
2. If daily polling is too fragile, add one **log drain** to a tiny receiver (a single function writing counters to the key-value store already in use) that keeps only `{date, host, path, bot}` for a UA allow-list and discards everything else. Cost: drain volume at $0.50/GB plus function invocations — expected well under $1/month at this size, but it is not zero. No personal data needs to be stored (drop IPs).
3. Do not buy Observability Plus for this.

### 3.3 Manual prompt panel — reproducible, via APIs

The only way to observe *mentions* and *citations* directly without a paid tracker.

**Design**

- Fixed prompt set per site, versioned in git: 15–30 prompts in three groups — (a) category/problem prompts with no brand ("best way to X on Mac"), (b) comparison prompts naming competitors, (c) branded sanity prompts ("what is <product>"). Never edit a prompt in place; retire and add with dates.
- Run each prompt **3–5 times per engine** per cycle: answers are non-deterministic, so the KPI is a *rate* (share of runs where the brand is mentioned / a site URL is cited), not a yes/no. With 25 prompts × 4 runs = 100 observations per engine, a rate has roughly ±10 points of noise at 50% and ±6 at 10% — report it that way.
- Fix and record: model id, tool version, `user_location`, language, date, raw JSON response. Store raw responses so the parser can be re-run.
- Extract per run: brand mentioned in text (regex), own domain in citations (list of URLs), position of first own citation, competitor domains cited.
- Cadence: monthly; plus an extra run two to three weeks after a significant content change.

**APIs with web search (prices as of Nov 2026)**

| Engine | Call shape | Search fee | Evidence |
|---|---|---|---|
| OpenAI | `POST https://api.openai.com/v1/responses` `{"model":"<model>","tools":[{"type":"web_search"}],"input":"<prompt>"}` → citations in `output[].content[].annotations[]` (`url_citation`) | **$10 per 1,000 calls** + search content tokens at model rates (older "preview" tool on non-reasoning models: $25/1k, tokens free) | A — https://developers.openai.com/api/docs/pricing ; shape K |
| Anthropic | `POST https://api.anthropic.com/v1/messages` with `"tools":[{"type":"web_search_20250305","name":"web_search","max_uses":3,"user_location":{...}}]` → `web_search_tool_result` blocks + `citations[]` (`url`, `title`, `cited_text`); count in `usage.server_tool_use.web_search_requests` | **$10 per 1,000 searches** + tokens (results count as input) | A — https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-search-tool |
| Google Gemini | `POST .../v1beta/models/<model>:generateContent` with `"tools":[{"google_search":{}}]` → `candidates[].groundingMetadata.groundingChunks[].web.uri` and `webSearchQueries` | Gemini 3+: **5,000 free search requests/month**, then **$14 per 1,000**, billed per search query (a prompt can trigger several). 2.5 models: $35/1k grounded prompts after 1,500 free/day. | A — https://aistudio.google.com/docs/pricing ; shape K |
| Perplexity | `POST https://api.perplexity.ai/chat/completions` `{"model":"sonar","messages":[...]}` → `citations` / `search_results` | Sonar: ~$1/M tokens + **$5–12 per 1,000 requests** by search context size; Sonar Pro $3/$15 per M + $6–14/1k. Separate Search API: $5/1k. | Search API price A (https://docs.perplexity.ai/docs/getting-started/pricing.md); Sonar figures B/C |

**Cost of a realistic panel.** 8 sites × 25 prompts × 4 runs × 4 engines = 3,200 runs/month. Search fees ≈ $10–14 per 1,000 → roughly $35–45, plus tokens (cheapest models: a few dollars). **PAID, about $40–60/month for all eight sites**; one flagship site only is about $5–8/month; Gemini alone can be free within the 5,000-request allowance. A sensible near-zero configuration: full panel for two priority sites, Gemini-only for the rest.

**Validity caveats — state them in every report**

- API answers are not the consumer product: different system prompts, retrieval depth, personalization, memory, and model routing. An API citation rate is an *index of retrievability*, not what users see. (B/K)
- None of these reproduces Google AI Overviews / AI Mode. Gemini grounding uses Google Search but is a different surface. AI Overviews can only be sampled by hand in a clean browser profile, or bought from a SERP API (**PAID**).
- One secondary source says Perplexity's Sonar chat-completions endpoint was to be supported only until 2026-09-27 in favour of an "Agent API" (C). **Unverified and already past — check before writing the script.**
- A browser-driven manual run (logged-out, fixed location, screenshots) is a valid zero-cost fallback for 10 prompts per month; it just does not scale and is less repeatable.

### 3.4 Paid trackers — what is being skipped (all PAID)

Prices are from third-party comparison pages (June–September 2026) that disagree with each other; none was confirmed on a vendor page today. Evidence C throughout.

| Tool | Entry price (reported) | Notes |
|---|---|---|
| Otterly.ai | ~$29/mo (then $189, $489) | Cheapest credible entry; about 15 prompts at the base tier. |
| Peec AI | ~€70–85 / ~$95 per month | Sources disagree on the figure. |
| Profound | ~$99/mo billed annually, $399 next tier; enterprise $499+ | Annual-only reported. |
| Semrush AI Visibility Toolkit | ~$99/mo per domain as an add-on; "Semrush One" ~$199/mo | Per-domain pricing is hostile to eight sites. |
| Ahrefs Brand Radar | $199/mo on one Ahrefs page vs $398–699/mo on another | Unresolved conflict; sold separately from the core suite. |
| Scrunch and others | lowest cost per prompt in one comparison | Not checked. |

Source for the table: https://gracker.ai/blog/ai-visibility-tools-pricing-compared-2026 and https://detailed.com/ai-visibility-tools-pricing/ (C). Effective cost per tracked prompt at entry tiers is reported around $1–4 per prompt per month; the DIY panel above costs roughly $0.05–0.10 per prompt-run. What the paid tools add is scraping of the real consumer UIs (including AI Overviews), competitor share-of-voice dashboards, and history. For sites with near-zero AI citations, that is not worth buying yet.

---

## 4. Privacy constraints and what they do to the numbers

- **Ad/tracker blocking.** Roughly 30% of internet users run a blocker (GWI 2025, quoted second-hand — C). For developer audiences the share that blocks Google Analytics is far higher: the well-known 2021 Plausible test found 58% of Hacker News visitors blocked GA (B, old); 2026 vendor posts quote 50–60% for developer-heavy audiences (C). **For a developer-facing studio assume GA4 sees roughly half of human visits**, and that the missing half is not random (more technical, more desktop, more Firefox/Brave).
- **Consent Mode.** In Basic mode nothing is collected without consent; in Advanced mode cookieless pings are sent and Google *models* the gap, but modelling requires volume thresholds a small site will not meet (K). EU consent rates vary widely (a 2026 benchmark quoted at ~75% Western-Europe average, 40–54% in Germany — C). A June 2026 change made Consent Mode the single control for Ads data collected via GA4 (C). Net: on a small site with a consent banner, unconsented traffic is simply missing.
- **What this means for KPIs.** GA4 is fit for *ratios and trends on the same population* (conversion rate, AI-referral share, landing-page mix), not for absolute visitor counts. Absolute demand should come from sources not affected by blockers: Search Console clicks (server-side at Google), edge logs, store-side numbers.
- **Cookieless alternatives.**
  - A first-party, counters-only endpoint on the same domain (no IP, no cookie, no identifier) is blocked far less and needs no consent in most readings; the cost is no sessions and no user-level paths. Good for page views, outbound store clicks, and a source bucket from `utm_source`/referrer host.
  - Edge-log counting (section 3.2) is immune to blockers and sees bots; needs bot filtering to count humans.
  - Hosted privacy analytics (Plausible, Fathom, etc.) — **PAID**, roughly $9–15/month at entry; self-hosted Plausible/Umami is free but needs a server. Vercel Web Analytics: Hobby includes 50k events/month (A — https://vercel.com/docs/plans/hobby ); on Pro the documentation is internally inconsistent about included events (see section 12), so treat it as PAID until checked.
- **Calibration trick.** For one week, compare three counts of the same pages: GA4 `page_view`, first-party counter, and edge-log human requests. The ratio is your site-specific undercount factor; re-measure quarterly. Search Console clicks vs GA4 Google-organic sessions is a second, permanent calibration ratio — track it monthly, and treat a sudden change as a tracking fault, not a traffic change.

---

## 5. Which KPIs mean something for a small site

| KPI | Verdict | Why / how to use |
|---|---|---|
| **Indexed coverage** — share of sitemap URLs with URL-Inspection verdict PASS | **Core, leading.** | Binary, controllable, responds in days. Target 100% of pages that deserve indexing. A page dropping out is the highest-value alert there is. |
| **Canonical agreement** — `googleCanonical == userCanonical` | Core hygiene. | Multi-language clusters and cross-domain product pages make this the commonest silent failure. |
| **Impressions (web, total)** | Core, leading — with care. | First thing to move after content changes. Inflated by rank-100 appearances and by AI surfaces; keep the request shape fixed. Note that the removal of Google's `&num=100` parameter in September 2025 cut reported impressions for many sites without any real change (B/K) — do not compare across that date. |
| **Non-branded impressions and clicks** | **The primary exposure KPI.** | Measures discovery by people who did not already know the brand. Compute with your own brand regex; report "hidden" separately. |
| **Branded impressions** (trend) | Meaningful, lagging. | Proxy for awareness created anywhere (launch posts, AI answers, word of mouth). In the AI era this is where un-clickable exposure shows up. Noisy when the brand name is a common word. |
| **Clicks** | Core, lagging. | The real outcome of search, but small-number noise dominates (section 8). Read as 28-day sums. |
| **Queries/pages with ≥1 impression; pages with ≥1 click** | Good breadth indicators. | Count-of-things metrics are more stable than sums at low volume and show whether new pages are being picked up. |
| **"Striking distance" count** — queries at position 5–20 with ≥N impressions | Useful work queue, not a KPI. | Feeds the "act" step. |
| **Average position (site-wide)** | **Vanity / misleading.** | It is impression-weighted, so ranking for *new* queries at position 40 makes the average worse while the site is improving. Use only per query (or per fixed query set) and with an impression floor. |
| **CTR (site-wide)** | Misleading. | Mix-driven; and AI Overviews depress it independently of anything you do. Use per query vs an expected-CTR band. |
| **Share of voice (classic rank-tracker)** | Skip. | Needs a paid rank tracker and a stable keyword universe; over-engineered here. A free substitute: impression share on a *fixed* query set = your impressions ÷ (the set's impressions when you rank top-3), or simply count of tracked queries in top 10. |
| **AI citation rate / mention rate (prompt panel)** | Meaningful as a *rate with error bars*. | Single yes/no checks are vanity. |
| **Bing AI Performance citations** | Meaningful where non-zero. | Free, first-party, has grounding queries. Sampled; Microsoft surfaces only. |
| **Google gen-AI impressions** | Watch, do not target yet. | No queries, no clicks, AIO and AI Mode merged, manual export. |
| **AI user-fetcher hits (`ChatGPT-User`, `Claude-User`, `Perplexity-User`)** | Meaningful, leading. | Real questions touching your pages; blocker-proof. |
| **AI referral sessions (GA4)** | Meaningful as a floor. | Heavily undercounted; watch trend and landing pages. |
| **Store-badge clicks (key event)** | **The primary conversion KPI.** | The last thing the site controls. Segment by source (organic / AI / referral / direct). |
| **Store-side downloads attributed to the web** | Outcome KPI, lagging. | App Store Connect "Web Referrer" source and campaign links (`pt`/`ct` parameters); Play Console acquisition by UTM (`referrer=utm_source%3D...`). (K) |
| **Referring domains** | Slow, useful quarterly. | Free sources: Search Console Links export (manual), Bing Webmaster backlinks, Ahrefs Webmaster Tools (free for verified sites). |
| Domain Authority/Rating, total backlinks, "SEO score", Lighthouse SEO score, bounce rate, total sessions, total keywords ranked | **Vanity.** | Not actionable, third-party estimates, or pass/fail hygiene dressed up as progress. Core Web Vitals are a pass/fail gate, not a growth KPI. |

---

## 6. How professionals set targets and forecasts for a low-authority site

### 6.1 The honest premises

- **Time to effect** (B — agency consensus; K for mechanics; no primary data):
  - Discovery and indexing of a new page on a healthy small site: days to about two weeks; longer without internal links or a sitemap entry.
  - Title/snippet rewrites: visible within days of recrawl; CTR effect readable after 2–4 weeks at these volumes.
  - Ranking movement from on-page changes: 2–8 weeks.
  - New content on a low-authority domain reaching stable positions for long-tail queries: roughly 4–12 weeks; competitive head terms 6–12+ months, often never without links.
  - Links/mentions: 1–3 months to show.
  - AI answer engines: retrieval-based citations can change within days of indexing (they search live); anything dependent on model training takes a model release cycle.
- **CTR curves are no longer stable.** Ahrefs' updated study (300k keywords, Dec 2023 → Dec 2025) models roughly a 58% lower position-1 CTR when an AI Overview is present (earlier study: 34.5%); Seer's 2026 update reports organic CTR about 61% lower on AIO queries, with brands *cited* in the overview getting meaningfully higher CTR than uncited ones (+35% in one summary, about +120% in another). A Quebec SME dataset reports only about 8% lower. (B for direction, C for exact figures — https://ahrefs.com/blog/ai-overviews-reduce-clicks-update , secondary coverage of Seer.) Position-1 benchmarks themselves range from ~27% to ~40% across studies. **Do not forecast clicks from a published CTR curve. Build your own from your own Search Console rows** (median CTR by position bucket, branded and non-branded separately), and accept that it shifts.
- At this scale, a forecast is a range, not a number.

### 6.2 Methods that work at low volume

1. **Baseline + growth rate (the default).** Baseline = the last 28 complete days (or 3×28 if the site is older), per KPI. Target = baseline × (1 + g)^n per 28-day period. For young, low-authority sites starting from tiny bases, professionals quote 10–20% month-over-month on impressions as ambitious-but-plausible while the base is small, decaying toward low single digits as it grows (C/K — no rigorous source; calibrate against your own history after three periods and replace g with your trailing median).
2. **Bottom-up opportunity sizing (for non-branded).** For each query already showing impressions at position 5–30: potential clicks = impressions × (your own CTR at the target position − current CTR). Sum the top 20; discount by 50–70% for realism. This gives a ceiling for "improve what exists". New pages get no forecast until they have 28 days of data — only an input commitment.
3. **Input targets where outputs are too noisy.** Pages published, pages refreshed, pages indexed, internal links added, sites submitted to Bing. These are fully controllable and are the correct target type for the first 8–12 weeks of any initiative.
4. **Three scenarios.** Conservative = flat trend continues; expected = trailing median growth; stretch = expected + the bottom-up sum. Commit to "expected", report against all three.

### 6.3 Leading vs lagging

| Stage | Indicator | Typical lag after a change |
|---|---|---|
| Leading | deploy verified, sitemap lists the URL, robots allows it | minutes |
| Leading | crawled (last crawl time moves), search-bot hits in edge logs | hours–days |
| Leading | indexed (inspection PASS), canonical correct | days–2 weeks |
| Leading | impressions > 0 for the page; number of distinct queries | 1–4 weeks |
| Mid | position on the page's target queries; non-branded impressions | 2–8 weeks |
| Lagging | clicks; AI citations; AI user-fetcher hits | 4–12 weeks |
| Lagging | store-badge clicks, downloads, branded search growth | 8–16+ weeks |

### 6.4 OKR-style examples (sized for a small site)

- **O: The product site is found by people who do not know the brand.**
  - KR1: 100% of sitemap URLs indexed with matching canonical (now 86%) by end of period 1.
  - KR2: Non-branded impressions per 28 days from 1,200 to 2,000 by end of period 3 (≈ +18%/period).
  - KR3: Pages with at least one non-branded click per 28 days from 4 to 9.
  - KR4: Store-badge clicks from organic + AI sources from 22 to 35 per 28 days.
- **O: Assistants can find and cite the product.**
  - KR1: All sites verified in Bing Webmaster Tools, sitemaps submitted, IndexNow ping on every deploy.
  - KR2: Citation rate on the fixed 25-prompt panel from 4% to 12% of runs (≥100 runs per engine).
  - KR3: User-triggered AI fetcher hits > 0 on at least five distinct pages per 28 days.

### 6.5 Missed, or too early? A decision rule

Classify each target at each review as one of four states:

1. **Too early** — the elapsed time since the last relevant change is shorter than the lag in 6.3 for that indicator, *and* the upstream leading indicators are green. Action: none; re-check at the lag date. Never re-work a page that is still inside its window.
2. **Blocked** — a leading indicator is red (not indexed, wrong canonical, deploy stale, no impressions after 4 weeks). The lagging target cannot be met regardless of time. Action: fix the blocker now; reset the clock.
3. **Missed** — the window has passed, leading indicators are green, the 28-day value is below target **and** below the noise band (section 8), for **two consecutive periods**. Action: diagnose (wrong query target, intent mismatch, outranked, AI Overview absorbing clicks, title/snippet) and choose one intervention.
4. **Met / on track** — within or above the band.

Add a fifth, explicit outcome: **target was wrong.** If the forecast was built from a CTR or growth assumption that the first three periods disprove, restate the target once, record why, and do not restate again that quarter.

---

## 7. Alerting and regression detection

**Daily — hard failures only (binary checks; noise-free by construction)**

- Every domain returns 200 on the home page and one deep page; no unexpected redirect.
- `robots.txt` is reachable, has no `Disallow: /`, and still lists the sitemap; the sitemap parses and its URL count has not dropped by more than a set amount.
- No `noindex` (meta or `X-Robots-Tag`) on a sample of indexable pages; canonical tags point at self.
- Deployed commit matches expectation (the stuck-deploy case).
- AI/bot log snapshot stored (because retention is one day).

**Weekly**

- URL Inspection sweep of all sitemap URLs (eight small sites are far below the 2,000/day/site quota): any page that changed from PASS to not-indexed, or whose Google-selected canonical changed.
- Search Console 7-day vs previous 7-day and vs the same week four weeks earlier: impressions, non-branded impressions, clicks — flagged only outside the noise band.
- New queries appearing (first impressions), pages that lost all impressions.
- Sitemap status (errors, last downloaded).
- Bing: crawl issues, URL submission quota, IndexNow responses from the week's deploys.

**Monthly (28-day periods, not calendar months)**

- Full scorecard (section 9), targets review with the rule in 6.5.
- Prompt panel run; Bing AI Performance and Google gen-AI report exports (manual, UI-only).
- GA4: AI referral sessions, store-badge key events by source, calibration ratios.
- Own CTR-by-position table refresh.

**Quarterly**

- Re-measure the analytics undercount factor; refresh brand regex and the AI-source regex and bot list; referring domains; re-validate every item in the "Volatile" list (d).

---

## 8. Statistical noise in small numbers, and seasonality

- **Counts behave like Poisson.** A true rate of N events per period has a standard deviation of about √N. So:

  | Observed count | Approx. 95% band | Relative |
  |---|---|---|
  | 10 | 4–17 | ±60% |
  | 30 | 19–41 | ±37% |
  | 100 | 80–120 | ±20% |
  | 400 | 360–440 | ±10% |
  | 1,000 | 940–1,060 | ±6% |

  A site with 30 clicks a week cannot distinguish a 30% change from nothing. (Standard statistics.)
- **Rules that follow.**
  - Never alert on daily clicks. Use 7-day sums for detection and 28-day sums for judgment.
  - Compare two counts A and B with z = (A − B) / √(A + B); flag only when |z| > 2 (roughly 95%), and call a *regression* only at |z| > 3 or two consecutive flagged periods. With eight sites × several metrics × weekly checks, a 95% rule will throw false alarms most weeks — hence the stricter bar.
  - Search data is over-dispersed (one query or one day can dominate): before flagging, check whether the change is concentrated in a single query/page/day; if so, report it as that item, not as a site trend.
  - Prefer the largest-count metric available as the detector (impressions over clicks), and count-of-things metrics (pages with impressions) for breadth.
  - For rates (CTR, citation rate) use a binomial interval: ±1.96·√(p(1−p)/n). CTR on 200 impressions at 5% is 5% ±3 points — do not interpret.
  - Below roughly 20 events per period, do not report a percentage change at all; report the two raw numbers.
- **Seasonality and calendar effects.**
  - Day-of-week pattern is strong for developer/productivity tools (weekday peaks). Always compare whole weeks; 28-day periods contain exactly four of each weekday, which is why they beat calendar months.
  - Annual: late-December trough, summer dip, back-to-work bumps; for apps, platform events (OS releases, developer conferences, store feature slots) and for religious-calendar apps, the holiday cycle. With under two years of data, year-over-year is the only defensible seasonal adjustment; with under 12 months, annotate known events and avoid declaring trends across them.
  - External shocks to annotate: Google core/spam updates, reporting changes (the Sept 2025 `num=100` impressions drop; the June–Aug 2026 gen-AI reporting rollout), GA4 channel changes (May 2026 AI Assistant channel), consent banner changes, ChatGPT UTM outages. Keep an `annotations` file next to the data (GA4 also has property annotations, readable through analytics-mcp).
  - Search Console dates are Pacific Time; GA4 uses the property time zone. Align before joining.

---

## 9. Reporting format: the monthly SEO scorecard

Practitioner consensus (K/B): one page, fixed order, same shape every period, numbers before narrative, and every number carries its comparison and its status. Recommended layout:

1. **Header** — site, period (28 days, dates), data freshness per source, annotations that fall in the period.
2. **Verdict line** — one sentence: on track / blocked / missed, and the single most important action.
3. **Scorecard table** — one row per KPI: current · previous period · same period last year (if any) · target · z-score or band · status (Too early / Blocked / On track / Missed / Met). Grouped: Health → Exposure → AI visibility → Engagement → Conversion.
4. **Movers** — top 5 queries and pages up and down (by impressions and by clicks), new queries, lost pages.
5. **AI section** — prompt-panel rates with n and band per engine; Bing citations and top grounding queries; Google gen-AI impressions; AI fetcher hits by page; GA4 AI sessions (labelled "floor").
6. **Actions** — what was done last period and whether its window has elapsed; what will be done next, each tied to a KPI and a re-check date.
7. **Caveats** — known undercounts and any definition change this period.

Rules: never show average position site-wide; never show a percentage on a base under 20; never mix by-page and by-property totals; store the machine-readable snapshot (JSON/CSV) beside the rendered report so periods can be recomputed when definitions change; for eight sites add a one-screen roll-up (one row per site, five columns: indexed %, non-branded impressions, clicks, store clicks, status).

---

## 10. (a) Proposed KPI set and target-setting procedure

**KPI set (per site, per 28-day period)**

| Tier | KPI | Source | Target type |
|---|---|---|---|
| Health (gate) | Indexed share of sitemap URLs; canonical agreement; daily hard checks green | URL Inspection API, curl | Fixed: 100% / 0 failures |
| Exposure (primary) | **Non-branded impressions** | Search Analytics API + brand regex | Growth from baseline |
| Exposure | Total impressions; pages with ≥1 impression; distinct non-branded queries | Search Analytics API | Growth / count |
| Exposure | Branded impressions (trend only) | same | Watch, no target for first two quarters |
| Exposure (Bing) | Bing impressions/clicks; pages indexed | Bing JSON API | Watch |
| AI visibility | Prompt-panel citation rate and mention rate per engine (with n) | API panel | Rate target after two baseline runs |
| AI visibility | User-triggered AI fetcher hits; distinct pages fetched | Vercel firewall log / drain | Growth, once non-zero |
| AI visibility | Bing AI citations; Google gen-AI impressions | manual UI export | Watch |
| Engagement | Clicks (Google web); pages with ≥1 non-branded click | Search Analytics API | Growth, wide band |
| Engagement | AI referral sessions (floor) | GA4 via analytics-mcp | Watch |
| Conversion (primary) | **Store-badge clicks**, by source group | GA4 key event and/or first-party counter | Growth from baseline |
| Outcome | Web-attributed downloads | store consoles (manual or their APIs) | Watch quarterly |

**The exposure target** is a single number per site: *non-branded impressions per 28 days*, with *indexed share = 100%* as a precondition and *store-badge clicks* as the outcome it must eventually move.

**Procedure**

1. **Instrument first.** Verify Domain + URL-prefix properties, add the service account, verify Bing, enable the AI Bots ruleset in Log mode, define the store-click key event, write the brand regex. Start snapshots immediately — history cannot be back-filled beyond 16 months (and not at all for logs).
2. **Baseline.** Take the last 28 complete days (ending D-3). If history exists, also the trailing three periods to get a median growth rate and its spread.
3. **Classify the site's stage** from the baseline: *pre-traction* (< 500 non-branded impressions / 28 d), *emerging* (500–10,000), *established* (> 10,000). (Thresholds are a proposal — K — tune after a quarter.)
4. **Choose the target type by stage.**
   - Pre-traction: only input targets (pages indexed, pages published/refreshed) and a threshold target ("first 500 non-branded impressions"). No growth-rate targets — the noise band is wider than any plausible growth.
   - Emerging: growth target = baseline × (1 + g)³ over three periods, g = own trailing median, else 15% as a starting assumption; cross-check against the bottom-up opportunity sum (6.2 #2).
   - Established: growth target from own history, plus per-query-set position/CTR targets.
5. **Write each target with its window and band**: value, date, the indicator's lag (6.3), and the noise band (section 8) below which a miss counts.
6. **Review every period with the four-state rule (6.5).** Only a *Missed* or *Blocked* state triggers work. Each action is logged with the KPI it targets and its re-check date = action date + lag.
7. **Action ladder when missed** (cheapest first): fix indexing/canonical → improve title/snippet on high-impression low-CTR queries → strengthen pages at position 5–20 (content, internal links) → publish for query gaps seen in Search Console and Bing grounding queries → earn links/mentions → reconsider the target.
8. **Restate targets once per quarter at most**, with a written reason.

---

## 11. (b) Proposed measurement cadence

| Cadence | Check | Source / endpoint | Stored | Alert when |
|---|---|---|---|---|
| Every deploy | Live page matches repo; sitemap contains new URLs; IndexNow ping | curl; `POST api.indexnow.org/indexnow` | deploy log | non-200, missing URL, IndexNow non-200/202 |
| Daily | Uptime, robots.txt, sitemap parse + URL count, noindex/canonical sample | curl | pass/fail row | any failure |
| Daily | AI/bot hits by class and path | Vercel firewall traffic/summary or drain receiver | counters | (store only) |
| Daily | Search Console snapshot for D-3 (re-write last 3 days): totals by date; by page; by query | `searchAnalytics/query` | append-only CSV/JSON per site | (store only) |
| Weekly | URL Inspection sweep of sitemap URLs | `urlInspection/index:inspect` | status per URL | PASS → not PASS; canonical changed |
| Weekly | 7d vs prev 7d vs 4 weeks ago: impressions, non-branded impressions, clicks | stored snapshots | — | \|z\| > 3, or > 2 twice running |
| Weekly | Sitemap status; Bing crawl issues and quota | `sitemaps.list`; Bing `GetCrawlIssues`, `GetUrlSubmissionQuota` | status | errors > 0 |
| 28-day | Scorecard + target review | all snapshots; GA4 `run_report` | report + JSON | state = Missed/Blocked |
| 28-day | Prompt panel | OpenAI / Anthropic / Gemini / Perplexity | raw responses + parsed rates | rate drop outside binomial band |
| 28-day | Bing AI Performance, Google gen-AI report | manual UI export (no API) | CSV | — |
| 28-day | GA4: AI sessions, store-click key events by source, GSC-clicks ÷ GA4-organic ratio | analytics-mcp | values | ratio shifts > 25% (tracking fault) |
| Quarterly | Undercount calibration; regex and bot-list refresh; referring domains; volatile-list re-check | mixed | notes | — |
| Yearly | Year-over-year review; seasonality notes | snapshots | — | — |

---

## 12. Contradictions and unresolved points

| Topic | Conflict | Resolution used here |
|---|---|---|
| AIO vs AI Mode in Search Console | One blog says separate Search Appearance filters; Google's post and most sources say one combined view | Combined; not separable (A) |
| Gen-AI report rollout date | "Aug 11" (one developer) vs "Aug 31" (Google's own note) | Aug 31, 2026 (A) |
| GA4 AI Assistant source list | "ChatGPT, Gemini, Claude" vs "ChatGPT, Gemini, DeepSeek, Copilot, Grok" | Unknown; keep own regex |
| AI Overviews CTR impact | −58% (Ahrefs, modelled), −61% (Seer), −78% raw (aggregator), −8% (Quebec SMEs); non-AIO keywords also lost about half their CTR over two years | Direction certain, magnitude not; use own data |
| Seer "cited brands" uplift | +35% vs +120% organic CTR | Unverified; primary not read |
| Vercel runtime log retention on Pro | Runtime-logs page: 1 day (30 with Observability Plus); a third-party analysis says another Vercel page lists 30 days for Pro | 1 day, per the page fetched (A) |
| Vercel Web Analytics on Pro | Changelog: 100k events included; current limits table: "None" | Unknown; check dashboard |
| Vercel drains price | $0.50/GB (current docs) vs older "$10 per 20 GB" / "$10 per 5 GB" | $0.50/GB (A) |
| Ahrefs Brand Radar price | $199/mo vs $398–699/mo on different Ahrefs pages | Unknown |
| Peec AI price | €70 / €85 / $95 | Unknown |
| Perplexity Sonar | Request fee ranges differ by source; a deprecation date (2026-09-27) for chat-completions is claimed by one source | Verify on docs before coding |
| Query groups launch | Oct 28 vs Dec 2025 | Immaterial |
| Bing API protocols retired | "SOAP and POX" (two) vs three protocols | JSON survives either way |

**Requires payment (summary):** Vercel Observability Plus; Vercel Drains (usage, cents at this scale); hosted privacy analytics; all AI visibility trackers; SERP APIs for AI Overviews; the API prompt panel (about $5–60/month depending on scope; Gemini can be free within 5,000 searches/month); any rank tracker. **Free:** Search Console and its API, BigQuery bulk export at this volume, Bing Webmaster Tools and API, IndexNow, Bing AI Performance, GA4 and its Data API, Vercel AI Bots ruleset in Log mode and the Firewall traffic view.

---

## 13. (c) Scripts worth writing

| # | Script | Does | Endpoints / inputs |
|---|---|---|---|
| 1 | `gsc_snapshot` | Daily pull for D-3 (rewrite last 3 days) per property: totals by date; by page; by query; by query+page for top rows; by country/device weekly. Stores append-only files. | `POST https://www.googleapis.com/webmasters/v3/sites/{siteUrl}/searchAnalytics/query` (scope `webmasters.readonly`) |
| 2 | `gsc_brand_split` | Applies the per-site brand regex to stored query rows; outputs branded / non-branded / hidden (totals − sum of rows). | local data from #1 (or `excludingRegex`/`includingRegex` filters on the same endpoint) |
| 3 | `index_sweep` | Reads each sitemap, inspects every URL, diffs against last run; reports verdict/canonical changes. | sitemap XML via curl; `POST https://searchconsole.googleapis.com/v1/urlInspection/index:inspect` (2,000/day/site) |
| 4 | `sitemap_status` | Lists sitemaps with errors/warnings/lastDownloaded; optionally re-submits. | `GET/PUT https://www.googleapis.com/webmasters/v3/sites/{siteUrl}/sitemaps[/{feedpath}]` |
| 5 | `health_check` | Daily curl checks: status codes, robots.txt, `X-Robots-Tag`, meta robots, canonical, hreflang reciprocity, sitemap URL count. | curl only |
| 6 | `bing_snapshot` | Weekly Bing queries/pages/traffic, crawl issues, submission quota. | `https://ssl.bing.com/webmaster/api.svc/json/{GetQueryStats,GetPageStats,GetRankAndTrafficStats,GetCrawlIssues,GetUrlSubmissionQuota}?siteUrl=&apikey=` |
| 7 | `indexnow_ping` | On deploy, submits changed URLs. | `POST https://api.indexnow.org/indexnow` |
| 8 | `ga4_ai_and_conversions` | 28-day report: sessions and key events by source group (AI regex, native AI Assistant channel, organic, direct, referral); store-click events by landing page; GSC÷GA4 calibration ratio. | analytics-mcp `run_report` (GA4 Data API `properties/{id}:runReport`); `list_property_annotations` |
| 9 | `ai_bot_log` | Daily: AI crawler / search-bot / user-fetcher hits by host and path. | Vercel: AI Bots ruleset (Log) + `GET https://api.vercel.com/v1/security/firewall/events/summary` (shape to be confirmed) or `vercel logs --query ... --since 24h`; or a drain receiver (`log` schema v1) |
| 10 | `prompt_panel` | Monthly: runs the versioned prompt set N times per engine, saves raw JSON, parses mentions and cited domains, outputs rates with binomial bands. | OpenAI `POST /v1/responses` (`web_search`); Anthropic `POST /v1/messages` (`web_search_20250305`); Gemini `:generateContent` (`google_search`); Perplexity `POST /chat/completions` (`sonar`) |
| 11 | `ctr_curve` | Builds own median CTR by position bucket (branded vs non-branded) from stored rows; produces the striking-distance list and bottom-up opportunity sum. | local data from #1 |
| 12 | `regression_check` | Weekly z-tests on 7-day sums vs prior and vs 4 weeks back; concentration check; emits only flagged items. | local data |
| 13 | `targets_review` | Applies the four-state rule to each target using lags and bands; lists actions due for re-check. | local data + a `targets.json` and `actions.json` per site |
| 14 | `scorecard` | Renders the 28-day scorecard and the eight-site roll-up from stored JSON. | local data |
| 15 | `manual_import` | Ingests the UI-only CSV exports (Bing AI Performance, Google gen-AI report, branded filter) into the same store. | files dropped in a folder |

Shared pieces: one auth helper (service-account token), one store layout (`<site>/<source>/<YYYY-MM-DD>.json`), one `annotations` file, one config per site (property ids, brand regex, sitemap URLs, prompt set, targets).

---

## 14. (d) Volatile — re-check every quarter

1. **Search Console API surface**: whether the branded filter, query groups, or the generative-AI report gain API/BigQuery fields; whether AI Overviews and AI Mode become separable; `searchAppearance` value changes.
2. **Search Console gen-AI report** contents (queries? clicks?) and the announced opt-out control for AI features.
3. **GA4 "AI Assistant" channel**: its source list and medium value; whether Claude/Perplexity are included; ChatGPT's `utm_source` behaviour.
4. **AI user agents and IP ranges**: new fetchers, renamed bots, robots.txt behaviour of user-triggered agents.
5. **Bing**: AI Performance leaving preview, an API or scheduled export for it, JSON API method changes after the SOAP/POX retirement.
6. **Vercel**: log retention per plan, drains price, Observability Plus price and what it gates, AI Bots ruleset behaviour, firewall REST endpoints, Web Analytics included events.
7. **Model-API search pricing and tool names**: OpenAI web search price and tool type; Anthropic tool version strings; Gemini grounding free allowance and price; Perplexity Sonar availability and fees.
8. **Paid tracker prices** (in case one becomes cheap enough to replace the DIY panel).
9. **CTR benchmarks under AI Overviews** — rebuild the own-data curve; re-read the latest Ahrefs/Seer updates.
10. **Analytics undercount factor** — blocker share and consent rate for each site; Consent Mode rules.
11. **Reporting-definition changes** at Google (impression counting, data freshness, retention) and core-update dates for annotations.
12. **The stage thresholds and default growth rate** in the target procedure — replace assumptions with the site's own trailing history.

---

## 15. Could not verify

- Google's own page for the 2–3 day data delay and the 50,000-rows-per-day cap (figures are standard but came from memory and secondary sources today).
- The official GA4 help text and source list for the AI Assistant channel.
- Microsoft's own page announcing the SOAP/POX retirement and the current JSON method reference.
- Any API or export automation for Bing AI Performance or Google's gen-AI report (only absence of evidence).
- Vendor pricing pages for every paid tracker; Perplexity Sonar per-request fees and the claimed endpoint deprecation.
- The response fields and plan gating of Vercel's firewall summary endpoint; whether `vercel logs` exposes firewall-logged static requests with user agent; Web Analytics inclusion on Pro.
- Primary Ahrefs and Seer reports (numbers taken from secondary coverage).
- Any rigorous source for "normal" month-over-month growth on low-authority sites — none exists in what was found; the 10–20% figure is practitioner convention.
- Permission level needed by a service account for URL Inspection (Full vs Restricted).
