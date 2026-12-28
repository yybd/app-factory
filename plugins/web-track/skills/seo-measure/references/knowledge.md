# What is known — search and AI answers, as of 2026-11-15

The distilled state of the evidence. Every rule here came from six research reports
written on that day, which carry the sources, their dates and the contradictions; they
are kept in this skill's source repository, under `docs/research/seo/`, and are not part
of an installed copy. **This file is dated on purpose**: the facts most likely to have moved
are listed in [volatile.json](volatile.json), and `scripts/volatile.py due` says which
are overdue for a re-check. When a re-check changes a fact, change it here, with the
date, and add the line to [../LESSONS.md](../LESSONS.md).

Evidence grades used below: **[official]** a vendor's own documentation or statement ·
**[controlled]** an experiment with a control · **[correlation]** a dataset study, almost
always published by a company that sells tooling · **[practice]** practitioner consensus,
no data. Treat every percentage as a direction, never a multiplier.

---

## 1. The picture

An AI answer engine is a retrieval system attached to a language model. It decides
whether to search, rewrites the prompt into one or more search queries (*fan-out*),
pulls a result list from an index, usually sees only a title, a URL and about 200
characters per result, opens a few pages in full, and cites a small subset.

So being cited requires, **in this order**: the right bot can fetch the page → the page
is in that engine's index → it ranks for the *fan-out query* (not the user's prompt) →
its title and opening text answer that query → if opened, the answer is in the served
HTML. Almost everything that measurably helps is ordinary SEO plus clear, front-loaded,
factual writing. Almost everything sold as "GEO-specific" has an official denial, a null
controlled result, or both (§6).

**There is no single "AI ranking".** Each engine leans on a different index:

| engine | index it retrieves from | overlap with Google's top 10 |
|---|---|---|
| Google AI Overviews, AI Mode | Google | 17–43% depending on the study; mostly *different* URLs from each other |
| ChatGPT search | its own index (built only by `OAI-SearchBot`) plus scraped Google results, by plan and mode | about 7–10% |
| Perplexity | its own, close to Google's ordering | about 65% |
| Claude | Brave Search | unclear |
| Copilot | Bing | — |

Consequence: measure per engine, and be present in **each** index — Google Search
Console, Bing Webmaster Tools, and a manual `site:` check in Brave.

## 2. Access — binary, and first

Get this wrong and nothing else in this file matters. `../../web-seo/scripts/access_check.py` tests it
from outside.

- **Three classes of bot, separately controllable.** *Training* (`GPTBot`, `ClaudeBot`,
  `CCBot`; `Google-Extended` and `Applebot-Extended` are robots tokens, not fetchers) —
  blocking these costs nothing in search and feeds neither search index. *Search index*
  (`OAI-SearchBot`, `Claude-SearchBot`, `PerplexityBot`, `Bingbot`, `Googlebot`) —
  blocking one removes the site from that engine's answers. *User-triggered fetch*
  (`ChatGPT-User`, `Claude-User`, `Perplexity-User`) — a real person's question caused
  the request; a page that is opened is the page that gets cited. [official]
- **A site that wants to be found allows all three classes.** Blocking training bots is
  a values decision, not an SEO one; for a product that wants models to know it exists,
  allowing them is the rational default.
- **The edge can undo the repo's `robots.txt` silently.** A CDN or host bot-protection
  layer can prepend disallow rules, challenge non-browser clients, or block "agent"
  traffic by default. Cloudflare changed its controls three times in fifteen months
  (three switches — Search, Training, Agent — since 2026-07; new presets and migrated
  legacy settings since 2026-09-15; a legacy "Block" now also stops Googlebot and
  Bingbot). **Check from outside, never from the dashboard.** [official]
- **No AI crawler except Google's and Apple's runs JavaScript.** Every word that matters
  must be in the served HTML — including text a script types in, tabs fetched lazily,
  and content injected from JSON at runtime. JSON-LD inside `<script>` is not extracted
  by these fetchers. [controlled, several]
- **No `nosnippet`, `max-snippet:0`, `noarchive` on a page you want cited.** Snippet
  eligibility is Google's stated entry ticket to its AI features, and Bing documents the
  same for Copilot. [official]

## 3. Classic search — what still holds, what is gone

**Still enforced** (the mechanical half is `web-seo`'s audit; the list for a new site is
in [build-checklist.md](../../content-planner/references/build-checklist.md)): indexable 200 pages, one self-referencing
canonical, complete reciprocal hreflang with `x-default`, a truthful `lang`, a unique
title that matches the `h1`, a per-host sitemap whose `lastmod` is the content's real
last change (never the build time — Google trusts `lastmod` only where it is
consistently accurate, and ignores `priority` and `changefreq`), valid structured data
that matches the visible page, `og:image` (which now also feeds Google's thumbnail
choice), Core Web Vitals inside the lab budget. [official]

**Changed in 2025–2026:**

- **Core updates favour the primary, specialised source** and demote aggregators and
  generic content. That is third-party tool data, not a Google statement — but it agrees
  with Google's own word for the lever it names most important in AI search:
  *non-commodity content*, meaning what comes from your own knowledge and experience and
  could not be produced by a model from what others already wrote. [official for the
  term; correlation for the update direction]
- **"Crawled — currently not indexed" at scale is sometimes a verdict on the whole
  site**, not a technical fault. Google's own staff: when its systems doubt a site's
  quality they crawl less and index less, and there is no technical issue to fix.
  Consequence: every weak page lowers the odds of the strong ones, so *fewer, better
  pages* is a free lever, and asking for indexing again is not. [official speaker]
- **AI Overviews roughly halve clicks** on the queries where they appear (measured
  drops between a third and three fifths at position one; one small dataset says 8%).
  Informational queries are hit hardest; navigational, transactional and long-tail the
  least. Consequence: a click is no longer the only prize — see
  [targets.md](targets.md). [correlation]
- **Never judge rankings during a core update's rollout.** Check Google's status page
  before any reading; three core and four spam updates ran in 2026 up to November.
- **Rich results retired:** FAQ (2026-05-07), HowTo, sitelinks search box, and several
  more. `SoftwareApplication` still produces one, but only with a genuine rating or
  review. Never add markup for a retired result. [official]
- **Google's spam policy now names "attempting to manipulate generative AI responses".**
  Scaled content abuse covers a page per query variant or per fan-out query, and bulk
  unreviewed AI pages or translations — whatever tool made them. AI-assisted writing as
  such is allowed; Google's own guide tells you to fact-check it by hand. [official]

**Tools that changed:** Search Console has a generative-AI report (impressions only —
no queries, no clicks, AI Overviews and AI Mode merged, no API found); a branded-query
filter (UI only, top-level properties only, so a script needs its own brand pattern).
Bing Webmaster Tools has an AI Performance report that gives more than Google's:
citations, cited pages, a sample of *grounding queries*, citation share. IndexNow
reaches Bing, Yandex, Naver, Seznam and Yep — not Google, and there is no evidence
OpenAI consumes it; do it for Bing and Copilot.

## 4. Writing that gets retrieved and cited

Ranked by the strength of the evidence, strongest first.

1. **Retrieval beats formatting.** The largest measured driver of being cited is ranking
   for the query or its sub-queries. On-page structure is second-order. [controlled +
   correlation]
2. **Evidence beats style.** Named sources, real numbers, quotations and concrete
   specifics (price, version, limits) were the strongest tested interventions;
   formatting-only edits had little effect; keyword stuffing was negative. Confident,
   consistent statements beat hedged or self-contradicting ones. [controlled] The
   often-quoted "+40%" came from an old model with fixed retrieval and erodes under
   competition — so use real evidence because it is true and useful, never sprinkle it.
3. **The opening carries the page.** ChatGPT's index passes the title whole and a
   passage that starts at the `h1`; the meta description is often not read at all. About
   44% of ChatGPT's citations come from the first 30% of a page. So: one `h1`, and the
   ~200 characters after it are a self-contained statement of what the page is and the
   answer it gives. Product facts — price, platforms, version, requirements, licence —
   in the first third, in plain text. [correlation, reverse-engineering]
4. **Front-load, but do not fragment.** One coherent article whose sections each open
   with their own answer. Google says outright not to cut content into bite-size chunks
   for models; the citation data says front-loaded passages win. Both are satisfied by
   self-contained sections inside a normal article. [official vs correlation — an open
   contradiction, resolved this way]
5. **Length does not matter; focus does.** No relationship between word count and
   citation; focused pages did marginally better than very long ones. Never set a word
   target. [correlation, official]
6. **Freshness is a gate for AI engines.** A recent, visible, *real* date was decisive
   in the controlled test; roughly three quarters of cited pages had been updated within
   a year — mostly old pages refreshed, not new ones. Maintain rather than multiply, and
   never bump a date without a real change. [controlled + correlation]
7. **Engines look for the official source.** ChatGPT's fan-out queries increasingly add
   the year, "official", "price", "review", and aim `site:` searches at the brand's own
   domain. Publish first-party facts as text on your own site. [correlation]
8. **Headings that match real queries help a little**; tables and lists help only when
   the content is tabular; 4–10 subheadings in order is hygiene. [correlation, weak]

## 5. Outside the site

- **Brand mentions track AI visibility far more than links do** (mentions on YouTube the
  most, then mentions across the web; domain authority and page count barely). This is
  correlation on established brands — nobody has measured a brand the size of a one-
  person studio. [correlation]
- **For app recommendations the store listing is the main cited source** — in one
  ChatGPT-only study almost half of all cited sources were App Store and Google Play
  pages, read from their public web versions. An app's long description is therefore a
  web page a retrieval system quotes. [correlation, one engine]
- **No platform is stable.** Reddit's share of ChatGPT citations collapsed twice in
  twelve months; YouTube leads Google's AI surfaces but fell in ChatGPT. Never build the
  plan on one third-party platform.
- **Self-promotional "best X" lists** still get cited, send the recommendation to a
  competitor more often than not, and sit squarely inside the new spam wording. Never.
- **Cross-posting:** Google does not recommend relying on a cross-domain canonical for
  syndicated copies. Publish on the site, wait until it is indexed, then post the copy
  with a link to the original.
- **Coding agents choose developer tools from GitHub and docs.** GitHub is the most
  fetched domain; the README is the landing page. Two of the main coding agents ask for
  `Accept: text/markdown`. See [agents.md](../../web-seo/references/agents.md).

## 6. Do not spend time on these

| the idea | why not |
|---|---|
| `llms.txt` for visibility | 97% of such files received no request at all in a 137k-domain log study; Google says Search does not use it. Only use: a generated file for coding agents and doc tools ([agents.md](../../web-seo/references/agents.md)) |
| Schema "to get cited" | The one matched-control study found no uplift; AI fetchers do not extract JSON-LD. Keep accurate schema for classic rich results and dating; claim nothing more for it |
| Chunking pages into Q&A fragments, "LLM-friendly" rewrites, entity stuffing | Officially unnecessary; stuffing tested negative |
| A page per fan-out query or keyword variant | Scaled content abuse |
| "Rank #1 in ChatGPT", single-run rank trackers | The same list of brands repeats in under 1% of runs. Presence is a *rate* over many runs |
| Blocking or allowing `GPTBot`/`ClaudeBot` "for SEO" | Training bots feed neither search index |
| Rewriting meta descriptions to win ChatGPT | Its own index does not read them. Still write one — Google and the scraped-Google path use it |
| FAQ / HowTo markup, sitemap `priority`, AMP, meta keywords, third-party "SEO scores" | Retired or ignored |
| Agent "standards" with no consumer: A2A cards, NLWeb, agents.json, agentic-commerce protocols, WebMCP on a content site, readiness scores as a goal | Drafts, previews or one vendor's proposal |
| Hidden text or instructions aimed at models | Reaches the model on some reads — which is why it is now named abuse |
| Buying mentions, links, directory submissions, seeding forums | Policy, platform risk, and the platforms move |

## 7. What nobody knows — measure it here

- **Hebrew.** Not one of six research passes found a measured study of Hebrew queries in
  AI answers, Hebrew keyword demand, or how well Google normalises Hebrew prefixes. What
  is measured for *non-English generally*: ChatGPT ran 43% of its fan-out queries in
  English for non-English prompts, while Google's AI surfaces cite local-language
  sources. Working rule until our own data says otherwise: English is the retrieval path
  for ChatGPT and the canonical research language; Hebrew serves Hebrew Google and
  Hebrew readers; each Hebrew query is tested live, never assumed from a translation.
- **Small brands.** Every correlation study sampled established brands.
- **What "normal growth" is** for a low-authority site. The 10–20% a month in
  circulation is convention; replace it with the site's own trailing history as soon as
  there are three periods ([../calibration.json](../calibration.json)).

Whatever a run of this skill learns about any of the three goes into
[../LESSONS.md](../LESSONS.md) — it is the only source there is.
