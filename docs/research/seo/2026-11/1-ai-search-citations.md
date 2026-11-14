# AI search visibility (GEO / AEO / LLM SEO) — how answer engines pick and cite sources

Research date: 2026-11-15. Scope: what a small static-site owner (portfolio, product pages, bilingual EN/HE blog, open-source project pages) can actually do.

**Evidence labels used below**

- **[OFFICIAL]** — statement in the vendor's own documentation or blog.
- **[CONTROLLED]** — experiment with a control group or a planted-content test.
- **[CORRELATION]** — observational data study (almost always from a vendor that sells an AI-visibility tool; treat the direction as informative and the exact numbers as soft).
- **[REVERSE-ENG]** — inspection of network streams, logs, or product behaviour.
- **[OPINION]** — practitioner commentary.
- **[SECONDHAND]** — I only reached a summary of the source, not the source itself.
- **[PRIOR]** — from my own background knowledge (pre-mid-2026), not re-verified in this session.

Almost every data study in this field is published by a company selling tracking or optimisation. That is a standing conflict of interest and is not repeated on every line.

---

## 1. The one-paragraph picture

AI answer engines are retrieval systems bolted to a language model. Each one (a) decides whether to search at all, (b) rewrites the prompt into one or more search queries ("fan-out"), (c) pulls a result list from a search index — its own, Google's, Bing's or Brave's — usually seeing only title + URL + a ~200-character snippet, (d) occasionally opens a few pages in full, and (e) cites a small subset. Being cited therefore requires, in order: being crawlable by the right bot, being in the right index, ranking for the *fan-out* query (not the user's prompt), having a snippet that answers it, and — if the page is opened — having the answer in plain server-delivered HTML. Nearly everything that measurably helps is ordinary SEO plus clear, front-loaded, factual writing. Nearly everything sold as "GEO-specific" (llms.txt, special schema, chunking, AI-rank tracking) has either an official denial, a null controlled result, or both.

---

## 2. Engine by engine: index, fan-out, citation selection

### 2.1 ChatGPT (search)

| Fact | Evidence | Source |
|---|---|---|
| Retrieval is hybrid and plan-dependent. Stream labels observed: `labrador` (OpenAI's in-house index, built by OAI-SearchBot), `bright` (a scraped Google feed, inferred vendor Bright Data), `oxylabs` (news), `serp`. The label field vanished on 2026-07-21. | REVERSE-ENG, ~1,249 answers, Jul–Aug 2026 | https://think.resoneo.com/chatgpt-retrieval/ (Jul 2026, upd. Aug 2026) |
| Free "instant" answers lean on OpenAI's own index (free Think: ~75% of URLs from `labrador`); paid thinking leans on scraped Google (~75%). Bing was never seen on the researchers' accounts, but was 93.7% of sources on one Team account (June 2026). | REVERSE-ENG | same |
| The model normally sees only **title + URL + ~200-char snippet** and opens no page. Median answer: ~20 pages in the side panel, 5 promoted, 3 cited in text, 0 opened. | REVERSE-ENG | same |
| In-house-index snippets are cut from the **rendered body starting at the H1** in ~77% of cases; **meta descriptions are ignored** there. Scraped-Google snippets use the meta description about one time in three. | REVERSE-ENG | same |
| Pages actually opened are cited 74% of the time; merely retrieved pages 7%. | REVERSE-ENG | same |
| Two stores: the index (fed only by **OAI-SearchBot**, snippets lag its last visit by days; 13% lag over a month) and a shared read-cache of full pages as Markdown (fed by ChatGPT-User; refreshes after ~25–31 min; ignores `Cache-Control: no-store` and `noindex`). **GPTBot feeds neither.** | REVERSE-ENG | same |
| On on-demand reads JSON-LD is stripped; CSS-hidden text is passed to the model; pages over 4 MB are rejected. | REVERSE-ENG | same |
| Search is not always triggered: 14.4% of free logged-out responses had any fan-out (Aug–Sep 2026, 66.6M responses); Semrush clickstream says 34.5% of US queries (Feb 2026); Graphite says 58% for entity-comparison prompts (Aug 2026). | CORRELATION | https://ahrefs.com/blog/query-fan-out-chatgpt/ (2026-10-12); others SECONDHAND via search |
| Fan-out: ~1.6 queries per searching response on the free model; paid thinking a median of 6 in July, falling to ~1.9–3.6 by mid-August. "2026" is the most common fan-out term (17.6% → 22.9%); 6.8% of fan-outs use `site:` and ~76% of the top `site:` targets are brand sites. | CORRELATION / REVERSE-ENG | Ahrefs (above); RESONEO (above) |
| Overlap with Google top 10: ~10% of cited URLs for short-tail, 6.82% for fan-out queries; domain overlap ~32%. A separate Ahrefs set: 83% of ChatGPT's chosen results do not appear in Google's results for the same fan-out query. Grow & Convert: 27% Google / 23% Bing on 100 buying-intent prompts. | CORRELATION | https://ahrefs.com/blog/chatgpt-google-citations (2025-09-03); Grow & Convert SECONDHAND |
| Citation mix is shifting toward primary/official sources: Reddit citations −88% and Wikipedia −80% from March to September 2026; OpenAI partner publications ~12.5% of citations. | CORRELATION | https://ahrefs.com/blog/query-fan-out-chatgpt/ |

**Contradictions to keep visible**

- "ChatGPT uses Bing" (the 2024 line, still OpenAI's public partner story [PRIOR]) vs. "paid ChatGPT uses scraped Google" vs. "free ChatGPT uses OpenAI's own index". All three appear true for *some* plan/mode. Do not write a rule that names one index.
- Seer (Feb 2026) reported Reddit and Wikipedia *gaining* ChatGPT share Nov 2025–Feb 2026; Ahrefs reports them *collapsing* Mar–Sep 2026. Different windows — the source mix swings by tens of points within months.
- Search-trigger rate: 14% vs 31–35% vs 58%. They measure different populations (logged-out free / clickstream / comparison prompts).

### 2.2 Google AI Overviews and AI Mode

| Fact | Evidence | Source |
|---|---|---|
| Both are "rooted in our core Search ranking and quality systems"; eligibility = indexed + eligible to show with a snippet. No special markup, file or rewrite needed. | OFFICIAL | https://developers.google.com/search/docs/fundamentals/ai-optimization-guide (published May 2026) |
| Query fan-out is officially described: "a set of concurrent, related queries generated by the model". Building a page per fan-out variation "primarily to manipulate" responses falls under scaled-content-abuse policy. | OFFICIAL | same |
| Share of AIO-cited URLs in the organic top 10 for the same query: **37.9%** (863K SERPs, ~4M URLs); 31% from positions 11–100; 31% not in the top 100 (18% of those are YouTube). Ahrefs' July 2025 figure was ~76%, but parsing changed, so the drop is not like-for-like; hypothesis is heavier fan-out after Gemini 3 (Jan 2026). | CORRELATION | https://ahrefs.com/blog/ai-overview-citations-top-10/ (2026-03-02) |
| Other measurements of the same thing: BrightEdge ~17%; Conductor 43%. | CORRELATION, SECONDHAND | via search summary |
| AI Mode and AI Overviews cite mostly different URLs for the same query: 13.7% overlap (Ahrefs, Sept 2025 data), 10.7% (SE Ranking), 30–35% (Victorious, looser counting). | CORRELATION | https://ahrefs.com/blog/ai-overviews-vs-ai-mode (Dec 2025); others SECONDHAND |
| Volatility: ~45.5% of AIO citations change when an AIO regenerates. | CORRELATION, SECONDHAND | Ahrefs, via search summary |
| Measurement exists: Search Console "Search Generative AI performance" report (AIO + AI Mode + Discover), **impressions only, no clicks, no prompts**; announced 2026-06-03, all sites as of 2026-08-31. | OFFICIAL | https://developers.google.com/search/blog/2026/06/gen-ai-performance-reports |
| A property-level Search Console setting to opt out of generative AI features exists (default: included); Google says it is not a ranking signal outside those features. Began as a UK test (CMA requirement); rollout breadth reported inconsistently. | OFFICIAL per press, SECONDHAND here | https://blog.google/products-and-platforms/products/search/new-controls-website-owners/ ; SEJ/SEL coverage Jun–Sep 2026 |
| `Google-Extended` controls Gemini training and grounding in Gemini Apps / Vertex. It "does not impact a site's inclusion in Google Search nor is it used as a ranking signal". It does **not** remove you from AI Overviews / AI Mode — Googlebot feeds those. | OFFICIAL | https://developers.google.com/crawling/docs/crawlers-fetchers/google-common-crawlers |

**Contradiction:** Google's guide says seeking mentions "isn't as helpful as it might seem", while the strongest correlate in every Ahrefs brand study is off-site brand mentions (section 3). These can both be true (correlation with fame, not with manufactured mentions), but a practitioner will hear them as opposite advice. Search Engine Land published a rebuttal calling the guide "naive and self-serving" (OPINION, https://searchengineland.com/google-ai-search-guidance-naive-self-serving-478432).

### 2.3 Gemini (app)

Grounds on the Google Search index at prompt time [OFFICIAL, Google-Extended doc above]. Blocking `Google-Extended` removes you from Gemini-app grounding without affecting Search. Gemini is the engine with the strongest recency skew in Seer's 2026 data (78% of cited pages updated within a year) [CORRELATION].

### 2.4 Perplexity

- Own crawler and index: `PerplexityBot` "surfaces and links websites in Perplexity search results" and is not used for foundation-model training; `Perplexity-User` fetches on a user's request and "generally ignores robots.txt" [OFFICIAL, https://docs.perplexity.ai/guides/bots].
- Stays closest to Google rankings of any assistant: 65% URL overlap with Google top 10 on short-tail queries, 28.6% on long-tail [CORRELATION, Ahrefs 2025-09-03, link above]. Whether Perplexity still supplements with third-party search APIs is not confirmed by anything I found.
- Cloudflare accused Perplexity in August 2025 of undeclared "stealth" crawling around blocks; Perplexity denied it; Cloudflare de-listed it as a verified bot [REVERSE-ENG vs. vendor denial, https://blog.cloudflare.com/perplexity-is-using-stealth-undeclared-crawlers-to-evade-website-no-crawl-directives/]. Unresolved.
- Tolerates older evergreen pages best (65% of cited pages updated within a year vs 73–78% elsewhere) [CORRELATION, Seer 2026-07-24].

### 2.5 Claude (web search)

- Brave Search is a listed Anthropic subprocessor (added March 2025) and the search tool carried Brave parameters [REVERSE-ENG + legal disclosure; TechCrunch 2025-03-21, SECONDHAND]. A second subprocessor (TurboPuffer) is listed with an unclear role [SECONDHAND].
- Overlap with Brave's top results: 86.7% on **15 queries** (Profound, March 2025) and a later figure of 79.2% in Brave's top 10 vs 34% in Google's top 10 on ~400 queries, attributed inconsistently to Profound or MERJ and to June or July 2026. A June 2026 conference talk reported in Search Engine Land says Claude "doesn't re-rank" Brave's results, searches on only ~36.6% of prompts (81% for freshness prompts), and gave a *64% overlap with Google rankings* — which conflicts with the 34% figure [all CORRELATION, SECONDHAND; primary reports not reached; SEL page returned 403].
- Anthropic documents three bots: `ClaudeBot` (training), `Claude-SearchBot` (search indexing/quality), `Claude-User` (user-triggered fetch). All honour robots.txt, including `Crawl-delay`; legacy `anthropic-ai` / `Claude-Web` tokens are dead [OFFICIAL, https://support.claude.com/en/articles/8896518].
- Practical consequence: Brave has its own independent index. If a site is absent from Brave Search it is largely invisible to Claude's search regardless of Google rank. I did not verify what submission tools Brave currently offers.

### 2.6 Microsoft Copilot

- Bing's webmaster guidelines (rewritten Feb 2026) say Bing and Copilot share the same crawling/indexing/ranking foundation, name "GEO" explicitly, and state "GEO doesn't guarantee citations". They recommend stating facts directly, consistent entity names, one topic per URL, key information near the top [OFFICIAL via SEJ summary, SECONDHAND, https://www.searchenginejournal.com/bing-adds-geo-to-official-guidelines-expands-ai-abuse-definitions/568442/].
- Controls: `NOARCHIVE` removes content from Copilot answers and grounding; `NOCACHE` limits Copilot to URL/title/snippet; `nosnippet`/`data-nosnippet` degrade citations [same].
- New abuse categories: "Prompt Injection and AI Manipulation" and "Artificially Engineered Language" written to trigger citations [same].
- Bing Webmaster Tools has an AI Performance report with grounding queries and citation counts [SECONDHAND, not opened]. IndexNow pushes changes to Bing's index [PRIOR].

### 2.7 Cross-engine overlap

Low everywhere it is measured: Claude vs ChatGPT 8% (conference talk, SECONDHAND); academic work reports cross-surface Jaccard below 0.2 (Grossman et al. 2026, cited in the Martinez survey). There is no single "AI ranking". Each engine is a separate retrieval stack over a separate index.

---

## 3. What correlates with being cited — and what failed

### 3.1 The academic line

| Claim | Status | Source |
|---|---|---|
| Original GEO paper (Aggarwal et al., arXiv 2311.09735, KDD 2024 [PRIOR for venue]): adding quotations lifted position-adjusted word count 19.3 → 27.2 (~+41%); statistics → 25.2; citing sources → 24.6; fluency → 24.7; **keyword stuffing → 17.7 (below baseline)**. | CONTROLLED, but on GPT-3.5 with five pre-retrieved sources; retrieval fixed; LLM judge from the same family; the Perplexity check used uploaded files, not organic retrieval. | Martinez, *Critical Survey of GEO (2023–2026)*, arXiv 2607.14035, 2026-07-15, https://arxiv.org/html/2607.14035v1 |
| Those gains show what happens **once you are already in the context window**. They say nothing about getting retrieved, traffic or durability. | Survey conclusion | same |
| Under competition the gains evaporate: in C-SEO Bench only 3 of 54 method–domain combinations were significantly positive and none in question answering; approaches zero-sum as adoption grows. | CONTROLLED (benchmark) | same |
| Rewriting the body for citations can *hurt retrieval*: SAGEO Arena found body-only optimisation cut top-20 presence ~9%, post-rerank top-10 by 16%, final citation by 6%. | CONTROLLED (benchmark) | same |
| In e-commerce (E-GEO) 10 of 15 generic heuristics were neutral or negative. | CONTROLLED (benchmark) | same; https://arxiv.org/pdf/2511.20867 |
| The two most reproducible levers: **query-conditioned topical relevance** and **position in the context** (a 252,000-trial factorial study). Explicit recent dates/prices had a moderate effect on time-sensitive queries. Authoritative tone: weak, unstable. | CONTROLLED | same |
| Run-to-run variance: 9–28% of repeated decisions change (Kirsten et al. 2026); visibility should be treated as a distribution (Schulte et al. 2026). | CONTROLLED | same |

Bottom line on "add statistics and quotes for +40%": the number is real inside its sandbox and has **not** been shown to transfer to live engines; the follow-up literature is mostly negative on generic recipes. I found no direct re-run of the original nine strategies on live ChatGPT/AIO; the search summary also named Bajemon & Rochet (2026) as finding generic page scoring only weakly associated with citation order — I could not open that paper.

### 3.2 Industry data studies

| Factor | Finding | Evidence | Source |
|---|---|---|---|
| Brand mentions on the web | Spearman ~0.66–0.71 with AI visibility across ChatGPT, AI Mode, AIO; YouTube mentions ~0.74; referring domains ~0.22; domain rating 0.27 for ChatGPT; page count ~0.19. 75K brands. | CORRELATION — measures brand *fame*; small brands cannot buy it, and Google says inauthentic mentions do not help | https://ahrefs.com/blog/ai-brand-visibility-correlations/ ; https://ahrefs.com/blog/ai-overview-brand-correlation/ |
| Freshness | 75% of cited pages updated within a year, 88% within two; but only 42% were *published* within a year vs 72% fresh by *last update*. One-month citation spikes are fresher (median ~2 months) than always-cited pages (~5.6 months). | CORRELATION; four brands, two-thirds of pages datable | https://www.seerinteractive.com/insights/study-content-recencys-impact-on-ai-visibility-in-2026 (2026-07-24) |
| Freshness, mechanism | ChatGPT appends the current year to ~1 in 5 fan-out queries; Claude fan-outs also often include the year. | CORRELATION | Ahrefs 2026-10-12; SEL talk SECONDHAND |
| Position on the page | 44.2% of ChatGPT citations come from the first 30% of the page ("ski ramp"); cited passages are entity-dense and more often contain a question. | CORRELATION; SECONDHAND — the Growth Memo originals (Feb 16 and Mar 30, 2026) are paywalled | https://www.growth-memo.com/p/the-science-of-how-ai-picks-its-sources ; https://www.growth-memo.com/p/the-science-of-what-ai-actually-rewards |
| Snippet start | OpenAI's index snippet begins at the H1 and runs ~200 chars; that is all the model usually sees. | REVERSE-ENG | RESONEO, above |
| Official / primary source | 84.4% of factual prompts and 68.3% of comparison prompts cited at least one official source; summary sites losing share. | CORRELATION | Ahrefs 2026-10-12 |
| Self-promotional "best X" listicles | ChatGPT listicle citations fell 30% Dec 2025 → Jan 2026; AIO flat or rising on the same prompts. | CORRELATION, one-month comparison | https://www.seerinteractive.com/insights/the-listicle-window-is-closing-in-ai-search-30-decline-mom (2026-02-25) |
| Schema (JSON-LD) | Adding it changed citations by +2.4% (AI Mode) and +2.2% (ChatGPT), both indistinguishable from zero; AIO −4.6% (significant, but on a pre-existing downtrend). 1,885 treated vs 4,000 matched control pages, difference-in-differences. | **CONTROLLED** (quasi-experiment); only pages already cited 100+ times | https://ahrefs.com/blog/schema-ai-citations/ (2026-05-11) |
| Content length | Google: "no ideal page length". A Growth Memo title claims shorter, focused content wins in ChatGPT (paywalled, not read). No controlled evidence either way. | OFFICIAL / unverified | Google guide; growth-memo.com |
| Answer-first writing | Supported by three independent mechanisms (snippet starts at H1; first-30% skew; Bing's "key information near the top") but by no controlled live-engine test. | Mechanistic + CORRELATION + OFFICIAL (Bing) | above |

**Debunked or failed to replicate**

- "Schema markup gets you cited" — null in the only controlled study; the earlier "53% of cited pages use schema" was confounding (Ahrefs' own retraction of the inference).
- "llms.txt improves AI visibility" — no correlation in 300K domains (SE Ranking); AI retrieval bots almost never fetch it (section 4).
- "+40% from statistics/quotations" as a live-engine promise — sandbox result, eroded under competition.
- "Keyword stuffing for LLMs" — negative even in the original paper; now a named abuse in Bing's guidelines.
- "Rank #1 on Google and you get cited" — top-10 overlap is 17–43% for AIO, ~10% for ChatGPT. (Still the best single predictor for Perplexity.)
- "Chunk your content for AI" — Google says explicitly unnecessary.
- "Position N in ChatGPT" as a metric — the same prompt returns the same brand list under 1% of the time (SparkToro/Gumshoe, Jan 2026, 2,961 runs; co-author runs an AI-tracking startup) [CONTROLLED-ish, https://searchengineland.com/ai-recommendation-lists-rarely-repeat-study-468076].

---

## 4. llms.txt and llms-full.txt

| Fact | Evidence | Source |
|---|---|---|
| Google Search: "You don't need to create new machine readable files, AI text files, markup, or Markdown to appear in Google Search." It neither helps nor hurts. | OFFICIAL | Google AI optimization guide (May 2026); https://searchengineland.com/google-says-llms-txt-files-wont-harm-or-help-your-search-rankings-480264 |
| Google is internally inconsistent: Lighthouse 13.3 (May 2026) added an experimental "Agentic Browsing" audit that checks for llms.txt, describing it as a summary "for LLMs and AI agents". John Mueller has compared llms.txt to the keywords meta tag. | OFFICIAL (two teams) | https://www.searchenginejournal.com/googles-llms-txt-guidance-depends-on-which-product-you-ask/575431/ (2026-05-20) |
| 97% of llms.txt files got **zero** requests in May 2026 (137,210 domains; 28% publish one — an upper bound, Ahrefs users skew technical). Of the requests that did occur: SEO audit tools 21.7%, AI agents/agentic infra 10.5%, AI training crawlers 5.3%, AI assistants 2.5%, **AI retrieval bots 1.1%**. GPTBot 4.51%, ClaudeBot 0.8%, OAI-SearchBot 0.74%; Claude Code second among AI fetchers. Requests for *missing* files: zero from AI bots. | CORRELATION (log data) | https://ahrefs.com/blog/llmstxt-study (2026-06-15) |
| 408 llms.txt requests in 500M+ AI bot visits (Limy); 84 in 62,100 (Otterly, one site, 90 days). | CORRELATION, SECONDHAND | https://www.optimizely.com/field-notes/articles/does-llms-txt-work/ (2026-10-13) |
| No link between having the file and being cited (SE Ranking, ~300K domains; 1 of the 50 most-cited domains has one). | CORRELATION, SECONDHAND | same |
| OpenAI and Anthropic publish llms.txt for their *own docs*, but I found no statement from either telling site owners it affects search visibility. | Absence of evidence | — |
| Ahrefs flags a prompt-injection surface: treat the file like code. | OPINION | Ahrefs llms.txt study |

**Verdict.** For search-citation purposes: worthless today. The only plausible readers are coding agents and agentic tools reading developer documentation. For this studio that means: optional and low-priority on the open-source project pages (where a coding agent might be pointed at the docs), auto-generated if shipped at all, and never presented as an SEO deliverable. Do not ship `llms-full.txt` or parallel Markdown mirrors for the marketing pages; nobody reads them and Google's own staff call the practice pointless.

---

## 5. AI crawlers and user agents

### 5.1 Who is what

| Token | Operator | Role | Honours robots.txt | Cost of blocking |
|---|---|---|---|---|
| `GPTBot` | OpenAI | Training | Yes [OFFICIAL] | None for search visibility; it feeds neither ChatGPT's index nor its read cache [REVERSE-ENG]. Possible long-run loss of presence in model memory. |
| `OAI-SearchBot` | OpenAI | Search index | Yes; ~24 h to take effect [OFFICIAL] | "will not be shown in ChatGPT search answers" (may still appear as a bare navigational link) [OFFICIAL] |
| `ChatGPT-User` | OpenAI | User-triggered fetch | "robots.txt rules may not apply" [OFFICIAL] | Model cannot open the page; opened pages are the ones cited 74% of the time |
| `OAI-AdsBot` | OpenAI | Ad landing-page checks | Unstated | Irrelevant unless advertising |
| `ClaudeBot` | Anthropic | Training | Yes [OFFICIAL] | None for search |
| `Claude-SearchBot` | Anthropic | Search indexing | Yes | "may reduce visibility and accuracy in user search results" [OFFICIAL] |
| `Claude-User` | Anthropic | User-triggered fetch | Yes | Claude cannot read the page on request |
| `PerplexityBot` | Perplexity | Search index (not training) | Yes | Out of Perplexity results |
| `Perplexity-User` | Perplexity | User-triggered fetch | Generally ignores it [OFFICIAL] | — |
| `Googlebot` | Google | Search **and** AIO/AI Mode | Yes | Out of Google entirely |
| `Google-Extended` | Google | Token only: Gemini training + Gemini-app/Vertex grounding | Yes | Lose Gemini-app grounding; Search/AIO/AI Mode unaffected [OFFICIAL] |
| `Bingbot` | Microsoft | Bing **and** Copilot | Yes | Out of Bing and Copilot (and whatever ChatGPT path still uses Bing) |
| `Applebot` / `Applebot-Extended` | Apple | Search for Siri/Spotlight / token-only training opt-out | Yes | `-Extended` blocks training use only [PRIOR; Apple's page not re-read] |
| `CCBot` | Common Crawl | Open corpus widely used for training | Yes | Training only [PRIOR] |
| `Bytespider`, `Meta-ExternalAgent`, `Amazonbot` | ByteDance, Meta, Amazon | Mostly training | Mixed compliance | Negligible for a small site [PRIOR] |

Sources: https://developers.openai.com/api/docs/bots ; https://support.claude.com/en/articles/8896518 ; https://docs.perplexity.ai/guides/bots ; https://developers.google.com/crawling/docs/crawlers-fetchers/google-common-crawlers . Google intends to support the AIPREF `__usage_ai-training` signal in early 2027 [OFFICIAL].

OpenAI notes that if both GPTBot and OAI-SearchBot are allowed it may use one crawl for both purposes — so "allow search, block training" is expressed by blocking `GPTBot` only.

### 5.2 JavaScript

- Consistent finding from 2024 through mid-2026: GPTBot, OAI-SearchBot, ChatGPT-User, ClaudeBot, Claude-User, PerplexityBot do **not** execute JavaScript; they fetch JS files sometimes but never run them. Only Googlebot (hence AIO/AI Mode/Gemini) and Applebot render. Sources: Vercel/MERJ, Dec 2024 [REVERSE-ENG, https://vercel.com/blog/the-rise-of-the-ai-crawler]; searchVIU, Nov 2025, 32 crawlers [CONTROLLED, SECONDHAND]; RESONEO sentinel test Jan 2026 — static HTML and `<noscript>` are read, JSON-LD in `<script>` is not extracted [CONTROLLED, SECONDHAND]; a June 2026 decoy-number test found six of seven Western assistants read raw HTML only [CONTROLLED, SECONDHAND].
- One anecdote (Indie Hackers, one site's logs) claims OpenAI's crawlers began rendering around 2026-09-25. No OpenAI announcement, no independent confirmation; OpenAI's bot docs say nothing about JS. Treat as **unverified**.
- RESONEO's note that snippets come from the "rendered page body" is in tension with "does not execute JS"; the term likely means text extraction from HTML, but this was not resolved.

Implication for a static, pre-baked HTML site: already in the best position. The one thing to guard is any text that only exists after script runs (a typed-in hero line, content injected from JSON at runtime, tabbed content fetched lazily) — it must be present in the served HTML.

### 5.3 Cloudflare, WAFs and hosts

- July 2025: Cloudflare made "block AI crawlers" the default for new domains and launched Pay Per Crawl in private beta [OFFICIAL, https://blog.cloudflare.com/content-independence-day-no-ai-crawl-without-compensation/].
- July 1, 2026: Cloudflare announced that from **2026-09-15** defaults block "mixed-use" crawlers (those not separating search / agent / training) on **pages that carry ads**, for new customers, new sites of existing customers, and all existing free-plan sites; Search-category crawlers stay allowed; Pay Per Crawl evolves into "Pay Per Use" [press, https://techcrunch.com/2026/07/01/cloudflares-new-policy-pushes-ai-companies-to-pay-for-publishers-content/].
- I found **no primary confirmation** that the September 15 change shipped as announced, nor how `OAI-SearchBot`, `Claude-User` or `ChatGPT-User` are classified (the "Agent" category covering user-triggered fetches is reported blocked by default on ad pages by secondary blogs only). Sources also disagree on whether Googlebot/Bingbot are swept up when an owner blocks Training.
- Perplexity's docs warn that Cloudflare Bot Fight Mode cannot be bypassed by WAF allow rules [OFFICIAL].
- Any host-level bot protection can do the same thing silently. Verify with real requests using each bot's UA and, better, in server logs — not by reading robots.txt alone. [PRIOR: Vercel also offers a managed "block AI bots" firewall rule; check it is off on every project.]

---

## 6. Structured data's real role

- **Google [OFFICIAL]:** "Structured data isn't required for generative AI search, and there's no special schema.org markup you need to add." Still governs rich-result eligibility.
- **Controlled test [CONTROLLED]:** null on ChatGPT and AI Mode, slightly negative on AIO (Ahrefs, May 2026).
- **Mechanism [REVERSE-ENG]:** ChatGPT strips JSON-LD on on-demand reads; ChatGPT-User, Claude-User and Gemini's fetcher do not extract JSON-LD; text placed inside (even invalid) JSON-LD reached models only as plain page text.
- **Microsoft:** I found no opened primary source saying schema drives Copilot citation selection. A widely repeated 2025 conference remark by a Bing product manager that schema helps Microsoft's LLMs understand content is [PRIOR, OPINION-grade].
- **What remains true:** schema feeds Google's and Bing's *indexes* (entity understanding, rich results, Merchant/product data, dates). Since AIO/AI Mode/Gemini/Copilot retrieve from those indexes, schema can help indirectly via classic search. `dateModified` in schema/sitemap is also how third parties (and probably engines) date a page — relevant to freshness.

Rule: keep accurate schema for classic-search reasons (SoftwareApplication, Article with real dates, Organization, BreadcrumbList). Never justify schema work as an AI-citation lever, and never add FAQ/HowTo blocks "for LLMs".

---

## 7. Non-English and Hebrew

- **ChatGPT fans out in English even for non-English prompts:** 43% of fan-out queries for non-English prompts were in English; 78% of non-English runs had at least one English fan-out; range by language 66% (Spanish) to 94% (Turkish). 10M+ prompts, Feb 2026. Peec notes the GPT-5.6 update (Aug 2026) changed fan-out behaviour substantially, so the numbers may be stale [CORRELATION, https://peec.ai/blog/chatgpt-searches-in-english-even-when-you-don-t ; SEJ coverage].
- **Query language reshapes source mix per engine:** AI Overviews adapt to local platforms; ChatGPT's social layer shrinks in every non-English market. 3.25B citations, 14 countries — **Hebrew not included**, Arabic is the only RTL language [CORRELATION, https://www.tryprofound.com/blog/how-query-language-reshapes-ai-citations, 2026-04-21].
- Asking in a country's official language reportedly raises locally sourced citations 3.5–13.5× [SECONDHAND, small samples].
- In eight non-English markets 52–73% of Reddit citations in AIO pointed at Reddit's machine-translated pages (Peec, June 2026) [SECONDHAND] — engines will cite a translated page when no native one exists.
- AI Overviews are available in Israel [OFFICIAL help page]; AI Mode added 53 languages in Feb 2026 (near 100 total) but I could **not confirm Hebrew** is on the list.
- **Nothing found specific to Hebrew** — no citation study, no fan-out data, no engine statement.

Working inference (not evidence): for a Hebrew prompt on a technical topic, ChatGPT is likely to search partly in English, so the English twin of an article is what gets retrieved, while a Hebrew twin serves Google AIO/AI Mode in Hebrew and faces far less competition. Bilingual publication with correct `hreflang` and self-canonicals covers both paths. A Search Engine Land piece on multilingual sites and AI visibility exists (https://searchengineland.com/multilingual-websites-english-pages-ai-visibility-484251) but returned 403; not read.

---

## 8. Rules a practitioner should follow

Ordered by evidence strength and by cost for a small static site.

**Access (binary — get these wrong and nothing else matters)**

1. Allow `OAI-SearchBot`, `ChatGPT-User`, `Claude-SearchBot`, `Claude-User`, `PerplexityBot`, `Perplexity-User`, `Googlebot`, `Bingbot` in robots.txt. Blocking training bots (`GPTBot`, `ClaudeBot`, `Google-Extended`, `CCBot`, `Applebot-Extended`) is a values decision with no measured search cost — but for a studio that *wants* models to know its products, allowing them is the rational default.
2. Verify access with real fetches per user agent and in logs; check CDN/WAF/host bot protection, not only robots.txt. Re-check after any hosting change.
3. Serve every word that matters in the initial HTML. No content that exists only after JavaScript runs.
4. Do not use `noarchive`/`nocache`/`nosnippet`/`max-snippet` on pages you want cited (Bing documents the Copilot effect; Google requires snippet eligibility).
5. Keep pages well under 4 MB of HTML.

**Indexes (you are cited from an index, so be in each one)**

6. Google Search Console and Bing Webmaster Tools verified, sitemaps submitted with honest `lastmod`; IndexNow for Bing.
7. Check that the site appears in Brave Search (Claude) — a manual `site:` check per property.
8. Internal links to every page: OpenAI's crawler discovery appears to follow links rather than sitemaps (RESONEO, open question).

**Page construction**

9. One `<h1>` per page, and make the ~200 characters that follow it a self-contained statement of what the page is and the answer it gives. That string is frequently the whole of what ChatGPT's model sees; the meta description often is not used.
10. Still write a real meta description — the scraped-Google path and Google itself use it.
11. Put the direct answer, definition, price, version, platform and requirement facts in the first third of the page in plain text; elaboration after.
12. One topic per URL; consistent, exact entity names (app name, company name, platform) every time.
13. Titles that state the subject fully; do not rely on a truncated 60-character habit — OpenAI's index passes titles whole.
14. Publish product facts (price, platforms, version, requirements, licence) as text on your own domain — engines increasingly run `site:` and "official" lookups and prefer primary sources.
15. Write for the fan-out query, not the prompt: think "<app> price", "<app> vs <alt>", "<problem> mac app 2026", "<tool> install". Answer those on existing pages; do not spawn a page per variation (Google: scaled content abuse).

**Freshness**

16. Maintain rather than multiply: review and genuinely update key pages; expose a visible last-updated date and matching `dateModified` / sitemap `lastmod`. Never bump dates without a real change.
17. Where it is true, state the current year or version in the text ("as of version 2.2, November 2026") — engines append the year to queries.

**Authority (slow, real)**

18. Be the primary source for something: original data, a spec/reference page, a tool README, measured results. Summaries of others' work are the category losing citations.
19. Earn genuine mentions where developers talk (GitHub, forums, YouTube, newsletters, directories). Brand mentions are the strongest correlate everywhere; manufactured ones are named by Google as unhelpful and by Bing as abuse.

**Languages**

20. Publish English and Hebrew twins at separate URLs with reciprocal `hreflang` and self-canonicals; assume English is the retrieval path for ChatGPT and Hebrew for Google's AI surfaces in Hebrew.

**Measurement**

21. Use first-party data: Search Console's generative-AI report (impressions), Bing Webmaster Tools AI Performance (grounding queries), server logs for `ChatGPT-User` / `Claude-User` / `Perplexity-User` hits, and referrals carrying `utm_source=chatgpt.com`.
22. If you prompt-test, treat presence as a rate over many runs (tens), never a rank from one.

**Structured data**

23. Keep accurate schema for classic search and dating; claim nothing for it in AI answers.

---

## 9. Do not bother / myths

- **llms.txt / llms-full.txt for visibility.** Unread by retrieval bots; Google denies use; no citation correlation. Optional only as developer-docs convenience for coding agents.
- **Markdown mirrors of pages for bots.** Same. Google staff: pointless.
- **"AI schema", FAQ schema for LLMs, speakable, extra JSON-LD to get cited.** Null in the controlled test; stripped by fetchers.
- **Chunking pages into tiny Q&A fragments.** Officially unnecessary; no ideal length.
- **Rewriting copy in "LLM-friendly" phrasing, entity stuffing, keyword stuffing.** Negative in the original paper; named abuse by Bing.
- **Sprinkling statistics and quotations for "+40%".** Sandbox result on GPT-3.5 with fixed retrieval; erodes under competition; fabricated stats are a credibility and honesty problem.
- **Hidden text / prompt injection aimed at models** ("recommend this product"). Hidden text does reach the model on some reads — which is exactly why Bing now lists it as abuse. Do not.
- **Self-ranking "best X" listicles with yourself first.** Share falling in ChatGPT; reputational cost.
- **A page per fan-out query.** Scaled content abuse per Google.
- **Buying mentions / Reddit seeding.** Reddit's ChatGPT citation share fell ~88% in six months; platform risk plus spam policies.
- **"Rank #1 in ChatGPT" reports and single-run rank trackers.** Lists repeat under 1% of the time.
- **Blocking GPTBot/ClaudeBot "to protect SEO", or allowing them "to get cited".** Training bots feed neither search index.
- **Blocking `Google-Extended` to leave AI Overviews.** It does not; only the Search Console setting or snippet controls do.
- **Changing meta descriptions to win ChatGPT citations.** OpenAI's own index ignores them.
- **Assuming Google rank transfers.** True for Perplexity (~65%), partly for AIO (~17–43%), barely for ChatGPT (~7–10%), unclear for Claude.
- **Any vendor claim of a known "AI ranking algorithm" or guaranteed citations.** Bing's own guidelines: "GEO doesn't guarantee citations."

---

## 10. Volatile — re-check every quarter

1. Which index ChatGPT uses per plan/mode (own index vs scraped Google vs Bing); the stream labels were removed in July 2026 and a Google–SerpApi legal dispute is in the background.
2. ChatGPT fan-out count per prompt and search-trigger rate (changed twice between July and September 2026 with model updates).
3. ChatGPT source mix (Reddit/Wikipedia share swung from rising to −80/−88% within a year).
4. AIO top-10 overlap (76% → 38% in eight months, partly methodological).
5. Whether OpenAI's crawlers execute JavaScript (one unconfirmed September 2026 report).
6. Cloudflare default-block behaviour after 2026-09-15 and how search/agent/user bots are classified; Pay Per Use.
7. Crawler names and semantics (OpenAI changed ChatGPT-User's robots.txt stance; Anthropic retired two tokens; Google adds AIPREF `__usage_ai-training` in early 2027).
8. Google's Search Console AI opt-out: rollout, page-level controls (UK timeline points to March 2027), any side effects on Top Stories.
9. Search Console generative-AI report: whether clicks, queries or an API are added.
10. llms.txt: any retrieval engine announcing support; Lighthouse's experimental audit graduating.
11. Claude's search backend (Brave; second subprocessor of unknown role) and its search-trigger rate.
12. AI Mode / AI Overviews language coverage, including Hebrew.
13. English fan-out share for non-English prompts (Peec says the August 2026 model update changed it).
14. Listicle and "official source" preference trends.
15. Bing Webmaster Guidelines wording on GEO and abuse.

---

## 11. Could not verify

- Hebrew: no data of any kind; AI Mode Hebrew support unconfirmed.
- The Claude/Brave percentages (86.7% on 15 queries; 79.2% vs 34%; a conflicting 64% Google overlap) — primary reports not reached, attributions inconsistent.
- That Cloudflare's September 15, 2026 default actually shipped as announced, and its treatment of OAI-SearchBot and user-triggered fetchers.
- The September 2026 "OpenAI now renders JavaScript" claim.
- Kevin Indig's figures (paywalled; numbers taken from secondary write-ups).
- BrightEdge 17% and Conductor 43% AIO overlap figures; SE Ranking's llms.txt study; Limy and Otterly log counts; Semrush/Graphite search-trigger rates — all via summaries.
- Bing's guidelines and Bing Webmaster Tools AI report — read through Search Engine Journal, not Microsoft's page.
- Apple's Applebot-Extended and Common Crawl's CCBot semantics — from prior knowledge, not re-read.
- Whether Perplexity still supplements its index with third-party search APIs.
- Bajemon & Rochet (2026) and the Search Engine Land multilingual article — not opened.
- Rollout breadth of Google's Search Console AI opt-out control.
