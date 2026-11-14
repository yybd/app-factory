# State of classic Google (and Bing) SEO — as of 2026-11-15

Scope: a small indie software studio's static sites (portfolio, per-app product pages on subdomains and own domains, bilingual EN/HE developer blog, open-source project pages, privacy policies; static HTML on Vercel; languages on separate URLs with hreflang).

## How to read the evidence labels

- **[OFFICIAL]** — Google/Microsoft documentation, blog post, status dashboard, or a named Googler quoted on Google's own podcast. Fetched this session unless marked otherwise.
- **[STUDY]** — a data study with a stated sample. Vendor studies have a commercial interest; treat magnitudes as ranges.
- **[PRACTITIONER]** — SEO-trade analysis or opinion. Often secondary reporting of a study I could not open.
- **[PRIOR]** — from my own knowledge (pre-mid-2026), not re-fetched this session. Stable facts, but re-verify before quoting.
- **[UNVERIFIED]** — appeared only in low-quality secondary sources; do not build rules on it.

A general warning that shaped this report: 2026 search results on SEO topics are saturated with AI-written agency blogs that invent specifics (e.g. "INP tightens to 150 ms", "LCP tightened to 2.0 s", "Google confirmed INP as a primary ranking signal on 18 March 2026"). None of those is on any Google page I could open. The skill should cite Google's changelog (`developers.google.com/search/updates`) and the Search Status Dashboard as ground truth, and treat everything else as commentary.

---

## 1. Timeline: what happened 2025–2026

### 1.1 Ranking updates — Search Status Dashboard [OFFICIAL]

Source: https://status.search.google.com/products/rGHU1u87FJnkP6W2GwMi/history (fetched 2026-11-15)

| Update | Start | Duration |
|---|---|---|
| March 2025 core | 13 Mar 2025 | 13d 21h |
| June 2025 core | 30 Jun 2025 | 16d 18h |
| August 2025 spam | 26 Aug 2025 | 26d 15h |
| December 2025 core | 11 Dec 2025 | 18d 2h |
| February 2026 **Discover** core update | 5 Feb 2026 | 21d 17h |
| March 2026 spam | 24 Mar 2026 | 19h 30m |
| March 2026 core | 27 Mar 2026 | 12d 4h |
| May 2026 core | 21 May 2026 | 11d 21h |
| June 2026 spam | 24 Jun 2026 | 2d 1h |
| August 2026 spam | 18 Aug 2026 | 2d 16h |
| September 2026 spam | 24 Sep 2026 | 13d 16h |
| **November 2026 core** | **10 Nov 2026** | **still rolling out** (up to ~2 weeks → ~24 Nov) |

Observations:
- 2026 already has three core updates plus a Discover-specific one, and four spam updates — a faster cadence than 2025 (three core, one spam). [OFFICIAL data, my inference on cadence]
- **A core update is in progress right now.** Any ranking/traffic reading taken between 10 Nov and roughly one week after completion is unreliable. Google's own guidance: wait for the rollout to end, then compare against the week before it started. [OFFICIAL] https://developers.google.com/search/docs/appearance/core-updates
- Google added (9 Dec 2025) a section saying it also ships **smaller, unannounced core updates** continuously, so improvements can be picked up without waiting for a named update; but systems may need "several months" to confirm an improvement. [OFFICIAL] same URL.

### 1.2 What the updates rewarded / punished

Google publishes no targeting detail for core updates (dashboard notice only; no companion blog posts for March/May/November 2026). Everything below is third-party visibility-index analysis. [PRACTITIONER, built on Sistrix / Amsive / SE Ranking tool data]

- **December 2025 core:** specialists gained over generalists (Sistrix UK, ~400 shifted domains); Wikipedia, big health publishers, Quora, Stack Overflow lost visibility; thin SEO-first content lost. Source: https://www.amsive.com/insights/seo/googles-december-2025-core-update-winners-losers-analysis/ and secondary recaps (Dec 2025–Jan 2026).
- **March 2026 core:** an "aggregator-shift" — first-party/official sites (brand home pages, .gov, NIH/FDA) gained; aggregators, directories, comparison sites and dictionaries/reference sites lost (JustWatch −24%, Indeed −18%, ZipRecruiter −21.6% per Amsive; Wiktionary/Collins/Britannica down per Sistrix UK). SE Ranking: 79.5% of top-3 URLs changed position. Source (secondary roll-up): https://www.digitalapplied.com/blog/may-vs-march-2026-core-updates-pattern-comparison (May 2026). Note: Sistrix and Amsive **disagree on Reddit and Instagram** direction (different geographies/units).
- **May 2026 core:** same direction per secondary reports — aggregators/middlemen and "thin AI content" down, niche experts with first-hand content up; results for small sites mixed ("the update doesn't reward you for being small"). Sources contradict each other on small-site outcomes (German agency: brands gained, small interchangeable sites lost; SEOZoom Italy: an SMB portal was the top grower). https://www.seozoom.com/blog/may-2026-update-analysis-the-new-gap-between-presence-and-weight/
- **2026 spam updates:** short (≤3 days) except September (13.7 days). Trade blogs say content-level spam (scaled content, scraping, cloaking, thin affiliate) was the target and link spam was not; they disagree on whether September included site-reputation and expired-domain abuse. [UNVERIFIED — no Google statement on targets found]
- **November 2026 core:** no reliable winner/loser data yet.

Decision-relevant reading for this studio: the consistent direction across three updates is **"the original source beats the intermediary"** and **"specialist beats generalist"**. A studio writing about its own apps, its own open-source tools and its own build experience is on the favoured side of that — provided pages are not generic. That is an inference from tool data, not a Google statement.

### 1.3 Documentation and policy changes (Google changelog) [OFFICIAL]

Source: https://developers.google.com/search/updates (fetched 2026-11-15). Items relevant to a small static site:

- 12 Jun 2025 → 9 Sep 2025: retirement of book actions, course info, estimated salary, ClaimReview, learning video, special announcement, vehicle listing markup.
- 5 Nov 2025: practice problem deprecated (removed Jan 2026); **Dataset markup clarified as used only by Dataset Search**.
- 15–18 Dec 2025: JavaScript notes — `noindex` on JS pages, canonicalization for JS, JS not executed on non-200 responses. (Static HTML sidesteps all three.)
- 30 Jan 2026: **Preferred sources** documentation for site owners; 30 Apr 2026 available in all Search languages; 27 May 2026 extended to AI Overviews and AI Mode; 20 Aug 2026 a custom interactive button.
- 3 Feb 2026: Googlebot file-size limits moved/updated in crawler docs.
- 2 Mar 2026: image best practices — **Google uses both schema.org markup and `og:image` to choose the preferred thumbnail image.**
- 24 Mar 2026: robots meta tag note about processing outside `<head>`.
- 13 Apr 2026: new spam policy — **back button hijacking**. 14/23 Apr 2026: spam reports may lead to manual action.
- 20 Apr 2026: "read more" deep links in snippets documented.
- 8 May 2026: **FAQ rich results deprecated effective 7 May 2026**; 15 Jun 2026 FAQ documentation removed.
- 15 May 2026: **new guide to optimizing for generative AI features**; spam policies explicitly apply to generative AI responses.
- 5 Jun 2026: guidance on third-party SEO tools and advice.
- 15 Jun 2026: note that **Search does not use llms.txt**.
- 17 Jun 2026: Change of Address tool for all subdomain variants.
- 1 Jul 2026: AMP viewer/cache/signed-exchange references removed.
- 10 Jul 2026: canonicalization troubleshooting — re-evaluation timing clarified.
- 24 Jul 2026: review snippet guideline on fake / undisclosed incentivized reviews.
- 28 Aug 2026: favicon formats listed explicitly; site reputation policy enforcement changed in the EEA.
- 16 Sep 2026: guide for a Search profile badge.
- 1 Oct 2026: generative-AI content guide updated with Quality Rater Guidelines material.
- 21 Oct 2026: "control what you share" docs expanded — robots meta, `data-nosnippet`, `X-Robots-Tag`, and the **Search generative AI control**.
- 23 Oct 2026: hyphen vs underscore in URLs clarified.
- 26 Oct 2026: user-generated spam guide updated.
- 12 Nov 2026: new page on identifying Google Search traffic via the HTTP Referer.

---

## 2. Policy status

### 2.1 Helpful content system
Folded into the core ranking systems in March 2024; there is no separate "helpful content update" any more, and no site-wide HCU classifier to "recover from" as a distinct thing. Helpfulness is assessed by core systems at multiple levels. [PRIOR — Google's March 2024 core update announcement; not re-fetched]. The 2025–2026 dashboard confirms no helpful-content-named update has run since. [OFFICIAL, by absence]

### 2.2 AI-generated content — what is allowed, what gets hit [OFFICIAL]
Source: https://developers.google.com/search/docs/fundamentals/using-gen-ai-content (updated 1 Oct 2026)

- Allowed and described as useful: AI for research and "to add structure to original content."
- Violation: "using generative AI tools or other similar tools to generate many pages without adding value for users."
- Required practice: "It is critical to manually factcheck and review all AI-generated content for accuracy" — and the review "also applies to metadata" (titles, meta descriptions, structured data, alt text).
- Quality Rater Guidelines 4.6.5 (scaled content abuse) and 4.6.6 ("main content created with little to no effort, little to no originality, and little to no added value") are now referenced from the guide; rater ratings "don't directly influence ranking."
- Disclosure: "consider adding information on how your content was created" — recommended, not required, for web pages.

Mueller, Search Off the Record, 16 Jul 2026 (quotes as transcribed by a secondary source, not checked against audio): "That's not to say that all AI-generated content is bad"; the failure mode is content where "Anyone could have written this. This tells me nothing." https://www.digitalapplied.com/blog/google-crawled-not-indexed-ai-content-quality-signal-2026 [OFFICIAL speaker, PRACTITIONER transcription]

**Practical rule for the skill:** the test is not authorship method but (a) scale-without-value and (b) differentiation. AI-assisted articles on the studio's own tools, reviewed by a human, are inside policy. AI-translated language variants are inside policy only if a person can vouch for them — Google removed (11 Jun 2025) its old advice to block auto-translated pages via robots.txt, which softens the old position but does not exempt bulk translation from scaled-content abuse. [OFFICIAL for the removal; my inference on implication]

### 2.3 Scaled content abuse [OFFICIAL]
Source: https://developers.google.com/search/essentials/spam-policies — "when many pages are generated for the primary purpose of manipulating search rankings." Examples include AI-generated pages without added value, stitched content, and "Creating multiple sites with the intent of hiding the scaled nature of the content."

The May 2026 AI guide adds a new explicit example: do not generate "large numbers of pages for query variations or fan-out queries." https://developers.google.com/search/docs/fundamentals/ai-optimization-guide

Risk for this studio: localized product-site clusters (5+ languages × several pages × several apps) and a "one reference page per query variation" strategy. Each language variant must be a real translation of a real page; do not spin per-keyword variants.

### 2.4 Site reputation abuse [OFFICIAL]
Applies when **third-party** content is published on a host mainly to exploit the host's ranking signals. Not relevant to a studio publishing its own content on its own domains. Change: from 30 Aug 2026 manual actions under this policy do not apply to users inside the EEA. https://developers.google.com/search/blog/2026/08/update-site-reputation-policy

### 2.5 E-E-A-T in practice for a small publisher
E-E-A-T is a rater concept, not a single ranking factor [PRIOR]. What can be enforced mechanically:
- Named author with a real profile page on every article; `Person`/`ProfilePage` markup; consistent `Organization` identity (name, logo, `sameAs` to GitHub, app-store developer pages, social). [OFFICIAL that these types exist — gallery lists Organization and Profile page; https://developers.google.com/search/docs/appearance/structured-data/search-gallery]
- First-hand evidence in the content itself: real numbers, screenshots, code, repo links. The AI guide's first recommendation is "non-commodity content" from a first-hand point of view: "Create the content yourself based on what you know about the topic." [OFFICIAL]
- Core-update winner analyses repeatedly cite clear bylines, author background, transparent ownership. [PRACTITIONER]

### 2.6 Third-party SEO tools and "GEO/AEO" advice [OFFICIAL]
"Google doesn't evaluate or endorse third-party SEO tools." Advice about AEO/GEO should be checked against Google's generative-AI guidance. https://developers.google.com/search/docs/fundamentals/do-i-need-seo (guidance added 5 Jun 2026). The skill should not enforce any third-party "SEO score."

### 2.7 What Google says you do NOT need for AI features [OFFICIAL]
https://developers.google.com/search/docs/fundamentals/ai-optimization-guide (15 May 2026, llms.txt note 15 Jun 2026):
- "You don't need to create new machine readable files, AI text files, markup, or Markdown to appear in Google Search." llms.txt is ignored — neither helps nor harms.
- "There's no requirement to break your content into tiny pieces" (no chunking).
- "You don't need to write in a specific way just for generative AI search."
- "Structured data isn't required for generative AI search, and there's no special schema.org markup you need to add."
- Requirement that does exist: the page must be indexed and **eligible to show a snippet**.

**Contradiction to flag:** Microsoft's Bing guidance for AI citations recommends "clear headings, tables, and FAQ sections" and IndexNow (https://blogs.bing.com/webmaster/February-2026/Introducing-AI-Performance-in-Bing-Webmaster-Tools-Public-Preview). Google says no special formatting is needed. These are compatible in practice — well-structured HTML satisfies both — but FAQ *markup* now earns nothing on Google.

---

## 3. Indexing reality for small / new sites

- **"Crawled – currently not indexed" at scale is sometimes a site-quality verdict, not a technical fault.** Mueller, Search Off the Record 16 Jul 2026: if systems "are seriously worried about the quality of a website … we'll probably crawl a lot less, we'll index a lot less"; "It's not that you need to fix this technical issue"; "you almost need to take a step back and think about the quality overall." He answered "Sometimes" when asked how often the status is a quality sign. [OFFICIAL speaker via secondary transcription] https://www.digitalapplied.com/blog/google-crawled-not-indexed-ai-content-quality-signal-2026
- Earlier consistent statements: a technically sound site that is "barely getting indexed" often means "our systems aren't convinced about the site overall" (Mueller, ~2025, via https://www.seroundtable.com/google-sites-barely-indexed-39769.html). [OFFICIAL speaker via trade press]
- **Sitemaps:** Search Off the Record ep. 114 "Do sitemaps still matter?" (1 Oct 2026), via https://ppc.land/google-may-skip-sitemaps-on-sites-it-deems-low-quality/ — Mueller: "smaller websites probably don't need a sitemap because we can just crawl them", "There's no harm in having a sitemap file if your site is small"; crawl demand "is very often based on the perceived quality of a website"; a "Couldn't fetch" status can be Google not prioritising the fetch rather than a broken file. [OFFICIAL speaker via trade press]
- **lastmod:** Google docs — "Google uses the `<lastmod>` value if it's consistently and verifiably" accurate; it "should reflect the date and time of the last significant update"; "Google ignores `<priority>` and `<changefreq>`." https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap [OFFICIAL]. Mueller (ep. 114) describes a "love-hate relationship" because many sites get it wrong; unreliable dates are ignored, not penalised. A build that stamps every URL with the build time is the classic way to lose lastmod trust — derive it from the content's real last change (git log of the source file).
- **Sitemap ping endpoint:** deprecated June 2023; submission is via Search Console, the API, or a `Sitemap:` line in robots.txt. [PRIOR for the deprecation; current doc lists only those methods — OFFICIAL]
- **Search Console false alarm:** a short-lived reporting bug in September 2026 showed pages as "Crawled – currently not indexed"; Mueller called it a "short blip". Before reacting to a spike, check the trade press for a reporting bug. [PRACTITIONER, seroundtable Sep 2026, seen only via search snippet]
- **Internal linking:** no Google number exists. What is documented: Google finds pages by links, and footer/header links are not discounted versus in-content links (Mueller, via SEJ https://www.searchenginejournal.com/are-internal-links-in-header-and-footer-treated-differently/441993/). Practitioner consensus: every indexable page reachable from a hub in ≤3 clicks, with descriptive anchor text, and no orphan pages. [PRACTITIONER]
- **No numeric indexing threshold** has ever been published. A "pause publishing if >20–30% of new URLs stay unindexed" heuristic circulates; it is one blogger's rule. [UNVERIFIED]

### IndexNow
- Participants per indexnow.org (as reported Oct 2026): Bing, Yandex, Naver, Seznam.cz, Yep, plus Amazon listed as an endpoint. **Google does not participate** and its documentation does not mention the protocol. [PRACTITIONER reporting of indexnow.org; consistent across sources]
- Microsoft explicitly recommends IndexNow so that AI answers use the current version of a page. [OFFICIAL — Bing blog, Feb 2026]
- Adoption figures ("80M sites, 5B URLs/day") are unsourced. [UNVERIFIED]
- **Does ChatGPT benefit via Bing? Contested, and the newer evidence says "much less than assumed."**
  - Older: Seer Interactive (Feb 2025) — 87% overlap between ChatGPT Search citations and Bing top results. [STUDY, via secondary]
  - Newer: analyses published by Search Engine Land in Aug 2026 (O. de Segonzac, 1,200 answers / 88,000 results; RESONEO) report OpenAI running its own index ("Labrador") fed by `OAI-SearchBot`, with ~1.5% overlap with Bing's top 20; a June 2026 log study still found Deep Research using Bing. [STUDY via secondary reporting — I could not open the SEL originals]
  - OpenAI's documented requirement is only that `OAI-SearchBot` is not blocked. No evidence that OpenAI consumes IndexNow. [OFFICIAL per secondary citation of OpenAI docs]
  - **Conclusion:** implement IndexNow because it is free and gives Bing/Copilot/DuckDuckGo/Yandex freshness; do not justify it by ChatGPT.

---

## 4. Technical baseline

### 4.1 Canonical
Self-referencing absolute canonical on every indexable page; one canonical per language variant (each language is its own canonical — never canonicalize a translation to English). Canonical is a hint; contradictions between canonical, hreflang, sitemap and internal links are what break it. [OFFICIAL in general — https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls, PRIOR, not re-fetched; 10 Jul 2026 changelog clarified re-evaluation timing]. Vercel specifics to check: `cleanUrls` and trailing-slash consistency, www vs apex redirect, and `*.vercel.app` preview/production aliases staying out of the index.

### 4.2 hreflang [OFFICIAL]
https://developers.google.com/search/docs/specialty/international/localized-versions
- "If two pages don't both point to each other, the tags will be ignored." Reciprocity is mandatory.
- "Each language version must list itself as well as all other language versions."
- "Alternate URLs must be fully-qualified, including the transport method."
- `x-default` "is used when no other language/region matches" — set it to the English root version.
- ISO 639-1 language, optional ISO 3166-1 Alpha-2 region; region alone is invalid. Hebrew is `he` (not `iw`).
- HTML tags, HTTP headers and sitemap annotations "are equivalent"; use one.
- "Google doesn't use hreflang or the HTML lang attribute to detect the language of a page" — it reads the content. So the visible text must actually be in the declared language (no half-translated pages).
- Alternates may live on different domains (relevant for product sites on their own domains).

Mechanical check worth automating: for every page, the hreflang set is identical across all members of the cluster, every target returns 200, is indexable, and is self-canonical.

### 4.3 Titles and meta descriptions
- Title rewriting: 76% of titles altered in a Q1 2025 sample of 24,886 results (J. McAlpin); 61.6% in Zyppy's 80,959-title study (2022). Lowest rewrite band 51–60 characters; rewrite rate falls sharply when `<title>` and `<h1>` match closely. [STUDY, seen only via secondary summaries — https://blckalpaca.at/en/knowledge-base/seo-geo/on-page-seo/title-tags-2026-google-rewrites-76-how-to-prevent-it]
- Google confirmed a small test of AI-generated headline rewrites in March 2026. [PRACTITIONER reporting; not on a Google page I opened]
- Meta descriptions: ~63% rewritten (Ahrefs, 20,000 keywords, **2020**); 68–71% (Portent). No 2025–2026 study found. https://ahrefs.com/blog/meta-description-study/ [STUDY, old]
- Implication: write them anyway (they are the fallback and the social/AI preview source), keep `<title>` ≈ `<h1>`, unique per page, 50–60 characters, brand at the end. Do not spend effort A/B-polishing descriptions.

### 4.4 Structured data — what still produces a rich result in November 2026 [OFFICIAL]
Gallery (https://developers.google.com/search/docs/appearance/structured-data/search-gallery, fetched 2026-11-15) lists 25 features: Article, Breadcrumb, Carousel, Course list, Dataset, Discussion forum, Education Q&A, Employer aggregate rating, Event, Image metadata, Job posting, Local business, Math solver, Movie, Organization, Product, Profile page, Q&A, Recipe, Review snippet, **Software app**, Speakable, Subscription and paywalled content, Vacation rental, Video.

Retired:
| Type | When | Evidence |
|---|---|---|
| HowTo rich results | Sep 2023 | [PRIOR] https://developers.google.com/search/blog/2023/08/howto-faq-changes |
| Sitelinks search box | Nov 2024 | [PRIOR] https://developers.google.com/search/blog/2024/10/sitelinks-search-box |
| Book actions, Course info, ClaimReview, Estimated salary, Learning video, Special announcement, Vehicle listing | announced 12 Jun 2025, docs removed 9 Sep 2025 | [OFFICIAL] changelog |
| Practice problem | deprecated 5 Nov 2025, removed Jan 2026 | [OFFICIAL] changelog |
| **FAQ** | **7 May 2026**; docs removed 15 Jun 2026 | [OFFICIAL] changelog |
| Dataset | not retired, but "used only by Dataset Search" | [OFFICIAL] changelog 5 Nov 2025 |

Per type, for this studio:
- **Organization** (home page of each property): name, url, logo, `sameAs`. Feeds site name / knowledge panel. Enforce.
- **BreadcrumbList**: still listed. Note Google removed the breadcrumb from the *mobile* visible URL in Jan 2025 (https://developers.google.com/search/blog/2025/01/simplifying-breadcrumbs) [PRIOR for detail]; desktop still shows it. Cheap, enforce.
- **Article / BlogPosting**: headline, image, datePublished, dateModified, author (Person with url). Enforce on blog.
- **Person / ProfilePage**: for the author page. Worth doing.
- **SoftwareApplication** — important constraint [OFFICIAL] https://developers.google.com/search/docs/appearance/structured-data/software-app: required are `name`, `offers.price` (0 if free) **and** "A rating or review of the app. You must include one of" `aggregateRating` or `review`. Without a genuine rating the page is not eligible for the rich result. A new 24 Jul 2026 guideline targets fake and undisclosed incentivized reviews. So: emit `SoftwareApplication` with rating only where a real, visible, verifiable rating exists (e.g. the store rating shown on the page and kept current); otherwise emit it without rating for entity clarity and accept no rich result. Never invent a rating. Whether mirroring an App Store rating satisfies Google's review-snippet rules is **not verified** — check the review snippet guidelines before enforcing.
- **VideoObject**: listed; `creator`/`author` added 24 Sep 2026. Use on pages with a demo clip that is the main content.
- **FAQPage / HowTo**: no Google rich result. Harmless to keep, pointless to add for Google.
- Open-source project pages: `SoftwareSourceCode` is valid schema.org but is **not** a Google rich-result type (not in the gallery). Optional.

### 4.5 Core Web Vitals [OFFICIAL]
"Core Web Vitals are used by our ranking systems"; good scores do not guarantee top placement; other page-experience aspects "don't directly help your website rank higher." https://developers.google.com/search/docs/appearance/page-experience
- Thresholds: LCP ≤ 2.5 s, INP ≤ 200 ms, CLS ≤ 0.1 at p75. INP replaced FID in March 2024. [PRIOR — web.dev; multiple 2026 sources agree thresholds are unchanged]
- Claims of tightened thresholds in 2026 (INP 150 ms, LCP 2.0 s) are **not supported** by any Google source found. [UNVERIFIED — treat as false]
- A small static site on a CDN passes by default; the realistic failure modes are unsized images (CLS), a heavy hero image/video (LCP), web-font swap, and third-party scripts (INP). Low-traffic sites have no CrUX field data at all, so lab checks (Lighthouse) are the only available signal.

### 4.6 Images and OG
- Google uses schema.org image markup **and `og:image`** to pick the preferred thumbnail (changelog 2 Mar 2026). [OFFICIAL] So `og:image` is now a search-appearance input, not only a social one.
- AVIF and WebP are supported formats in Google Search/Images (AVIF since 2024). [PRIOR]
- Alt text: descriptive, human-reviewed (the AI-content guide explicitly includes alt text in what must be reviewed). [OFFICIAL]
- Favicon: supported formats now listed explicitly (28 Aug 2026). [OFFICIAL]
- OG/Twitter card completeness per page and per language (`og:locale`, absolute image URL, 1200×630) — standard practice. [PRACTITIONER]

### 4.7 Robots / AI controls [OFFICIAL]
- **Search generative AI control** (Search Console → Settings): property-level switch that excludes a site from AI Overviews, AI Mode and generative Discover features without affecting classic results; default is *included*. Google began honouring it 17 Jun 2026; reports and control rolled out to all sites by 31 Aug 2026. Driven by a UK CMA conduct requirement; page-level controls reportedly due March 2027 and click/CTR data for publishers from December 2026. Sources: changelog 21 Oct 2026 [OFFICIAL]; details via https://www.searchenginejournal.com/what-opting-out-of-googles-ai-search-features-means-now/584321/ (1 Aug 2026) [PRACTITIONER reporting of Google help page]. For a small studio: **stay included** — AI surfaces are citation and brand exposure with nothing to protect.
- `Google-Extended` controls Gemini training/grounding, not Search. A shared IETF AIPREF training-preference token in robots.txt is planned for support in 2027. https://developers.google.com/search/blog/2026/10/ai-training-control [OFFICIAL]
- `nosnippet` / `max-snippet` remove a page from AI features *and* damage the classic snippet — do not use. [OFFICIAL per ai-optimization-guide snippet-eligibility requirement]

---

## 5. Subdomains vs subfolders vs separate domains; cross-linking a network

- Google's stated position: no ranking preference between subdomains and subdirectories (Mueller 2017 video; indexing FAQ). [PRIOR / PRACTITIONER restatement; no new 2026 Google statement found]
- What genuinely differs [OFFICIAL in docs, PRIOR]: each subdomain/domain is a separate site for robots.txt, site name, favicon, and Search Console property. New in 2025–2026: the **branded-queries filter excludes subdomain and URL-path properties** (top-level properties only) — https://developers.google.com/search/blog/2025/11/search-console-branded-filter. Verify a **Domain property** so subdomain product sites roll up.
- Practitioner consensus: subfolders consolidate authority faster; a new subdomain or new domain starts closer to zero and needs its own links. [PRACTITIONER; Backlinko-type correlation studies, vendor]
- Core-update direction (first-party/brand sites up) arguably favours a real product domain that *is* the entity for a navigational query (app name → app site). [my inference]
- **Recommendation for the skill:** do not relitigate the architecture per page. Rule of thumb: content meant to earn links and build the studio's authority (blog, reference pages, open-source pages) lives in subfolders of the main domain; a product gets its own domain/subdomain only when it has (or is expected to have) its own navigational demand. Each separate host must be treated as a separate site with its own Organization/WebSite identity, sitemap, robots.txt, Search Console and Bing verification.

### Cross-linking own sites without looking like a link scheme
- Spam policy [OFFICIAL]: link spam includes "Excessive link exchanges … or partner pages exclusively for the sake of cross-linking" and "Widely distributed links in the footers or templates of various sites" and keyword-rich links in distributed widgets. The page says nothing specific about a publisher's own properties. https://developers.google.com/search/essentials/spam-policies
- Mueller (older hangout, via https://iloveseo.com/seo/footer-links-to-multiple-sites-are-just-fine-so-long-as-the-sites-are-significantly-different/): footer links among one's own sites are fine "as long as these are significantly different sites"; "hundreds of sites" starts to look like doorway sites; 5–10 was his conversational comfort range. [OFFICIAL speaker, old, secondary]
- Safe pattern: branded or URL anchor text ("by <studio>", app name) rather than keyword anchors; a visible "more from this studio" block rather than hidden links; links placed where a user would want them (product site → privacy policy and studio home; studio catalog → product site). Eight properties, clearly different products, one owner, disclosed — inside the stated tolerance. Do not add `nofollow` to your own properties. [my synthesis]

---

## 6. Click-through collapse from AI Overviews

### Measured impact
| Source | Date | Method | Finding | Strength |
|---|---|---|---|---|
| Pew Research | Jul 2025 (data Mar 2025) | 900 US adults' real browsing, 68,879 searches | click on a result in 8% of visits with an AI summary vs 15% without; ~1% click a cited source; session ends 26% vs 16% | STUDY (independent) |
| Pew authors, arXiv 2608.04831 | 5 Aug 2026 | same panel, mixed-effects regression | clicks to cited sources ~1% of AIO page visits; AIO associated with fewer clicks and more session endings after controls. https://arxiv.org/abs/2608.04831 | STUDY (independent) |
| Ahrefs | 4 Feb 2026 | 300k keywords, aggregated GSC desktop CTR, Dec 2023 vs Dec 2025 | position-1 CTR on AIO keywords 0.073 → 0.016; ~58% below the no-AIO forecast (was 34.5% in the Apr 2025 run); −50.8% at pos. 2 to −19.4% at pos. 10. https://ahrefs.com/blog/ai-overviews-reduce-clicks-update | STUDY (vendor; correlational) |
| Agarwal & Sen working paper | 2026 | randomized experiment, 1,065 US desktop users | −39.8% outbound organic clicks when an overview shown | STUDY (experimental; seen via secondary) |
| Sistrix (DE) | Feb 2026 | — | position-1 CTR ~27% → ~11% with AIO | STUDY (vendor; via secondary) |
| SparkToro / Similarweb | Jan–Apr 2026 | US panel | 68% of Google searches end without an external click (60% in 2024); AI Mode only ~0.34% of searches | STUDY (via secondary) |
| Meta-review of 8 studies | 2026 | — | median −43%, range −15.5% to −61% | PRACTITIONER |

Note the Ahrefs baseline: **informational position-1 CTR without an AIO also halved** (0.076 → 0.039) in two years. The decline is not only AIO.

### Which queries still send clicks
- AIO trigger mix has broadened: Semrush reports informational share of AIO triggers fell from 91% (Jan 2025) to 57% (Oct 2025) as commercial (18.6%), transactional (13.9%) and navigational (10.3%) triggers grew. [STUDY via secondary — https://www.semrush.com/blog/ai-seo-statistics/]. So "commercial queries are safe" is weakening.
- Other trackers' trigger rates differ widely and are not comparable. [UNVERIFIED]
- No study found that isolates navigational/branded or long-tail click behaviour for small sites. The following is reasoning plus practitioner consensus, **not measured**:
  - **Navigational / branded** (app name, "<app> privacy policy", "<app> download") — the user wants the site; the AIO cannot substitute.
  - **Tool / action intent** — a page that *does* something (a calculator, a size/spec reference people keep open, a download, a repo).
  - **Comparison and "alternative to"** — still clicked when the user must evaluate, though AIOs increasingly answer these.
  - **Deep long-tail technical problems** — error strings, specific how-to with code; AIOs answer many, but developers click through for the code and the caveats.
  - **Lost:** definitional and short-answer informational content.

### What a small site should target instead
1. Own every branded/navigational query for every app name and for the studio name (title, Organization markup, site name, product domain, store links). This is the traffic AIOs cannot take.
2. Pages with a reason to visit: tools, reference tables, downloadable/open-source artefacts.
3. First-hand build write-ups (the AI guide's "non-commodity content") — these also get cited.
4. Measure impressions and citations, not only clicks: GSC generative-AI report (impressions only) and Bing AI Performance (citations, grounding queries).

---

## 7. Search Console and Bing Webmaster Tools changes

### Google Search Console [OFFICIAL — Search Central blog]
| Date | Change | Note for a small site |
|---|---|---|
| Apr 2025 | Search Analytics API supports **hourly data** | https://developers.google.com/search/blog/2025/04/san-hourly-data — useful for post-deploy checks |
| Jun 2025 | New Search Console Insights report; AI Mode counted in Performance totals (16 Jun 2025 changelog) | AI Mode traffic is inside "web" totals, not separable there |
| Oct 2025 | **Query groups** in Insights (AI-clustered) | "only to properties with a large volume of queries" — likely absent for small sites |
| Nov 2025 | **Branded queries filter** (AI-classified); available to all eligible sites 11 Mar 2026 | Top-level properties only; needs "sufficient volume"; API support not stated |
| Nov 2025 | Custom chart **annotations** | Use to log deploys, core updates |
| Dec 2025 | AI-powered report configuration (natural-language filters); weekly/monthly views; social channels | — |
| 3 Jun 2026 | **Generative AI performance reports** (AI Overviews + AI Mode + generative Discover): **impressions only**, by page/country/device/date incl. hourly; rolled out to all sites 31 Aug 2026 | No clicks, no queries, AIO and AI Mode combined; API availability not stated. https://developers.google.com/search/blog/2026/06/gen-ai-performance-reports |
| Jun–Aug 2026 | **Search generative AI control** in Settings | see §4.7 |
| Jul 2026 | **Platform properties** (Instagram, TikTok, X, YouTube) globally | Worth adding the studio's YouTube/X for demo clips. https://developers.google.com/search/blog/2026/07/platform-properties-social-video-guide |
| 24 Sep 2026 | **Web multimodal** search type (Lens, Circle to Search, image upload) in Performance and Gen-AI reports | Relevant if app screenshots/icons are searched by image |
| 12 Nov 2026 | Doc: identify Search traffic via Referer — origin-only (`https://www.google.com/` or local domain; Android app `android-app://com.google.android.googlequicksearchbox/...`); **does not cover AI Mode/AI Overviews** | https://developers.google.com/search/docs/monitor-debug/identify-google-search-traffic (URL from secondary source, not opened) |
| Jan 2026 | Structured-data reports for retired types removed from GSC and API | — |

Pending (UK CMA timeline, via SEJ): click/CTR data for AI features from Dec 2026; page-level AI controls Mar 2027. [PRACTITIONER reporting]

### Bing Webmaster Tools [OFFICIAL — Bing blogs]
- **AI Performance** (public preview 10 Feb 2026): total citations, average cited pages, **grounding queries (a sample)**, per-URL citations, trends. Surfaces: Microsoft Copilot, AI summaries in Bing, "select partner integrations". **ChatGPT is not named.** https://blogs.bing.com/webmaster/February-2026/Introducing-AI-Performance-in-Bing-Webmaster-Tools-Public-Preview
- 16 Jun 2026: added **Intents, Topics, Citation Share, Compare** (preview). https://blogs.bing.com/search/2026/6/New-AI-Visibility-Insights-in-Bing-Webmaster-Tools-Intents-Topics-Citation-Share-Compare/ (title seen; body not opened; confirmed by Search Engine Land headline). One source dates Topics to Oct 2026 — conflict, June is better supported.
- Bing currently gives more AI-visibility detail (queries, citation share) than Google (impressions only). The grounding-query list is the best free look at how AI systems phrase retrieval for the studio's topics.

---

## 8. Hebrew-language SEO

Solid, source-backed information is thin. What can be stated:

- **Mechanics are fully covered by standard rules [OFFICIAL]:** `lang="he" dir="rtl"`, hreflang `he`, separate URL, self-canonical, and — because "Google doesn't use hreflang or the HTML lang attribute to detect the language" — the page body must be genuinely Hebrew.
- **Morphology:** Hebrew attaches prefixes (ה, ב, ל, מ, ש, ו, כ) to words and inflects heavily; an academic source (Bar-Ilan) describes tens of millions of surface forms. Israeli practitioners say Google now equates common variants ("קידום אתרים" / "קידום האתר"). I found **no Google statement and no data study** on how well Google normalises Hebrew prefixes in 2026. [PRACTITIONER — https://sgo.co.il/seo-israel-2026/; academic — https://is.biu.ac.il/sites/is/files/Margalit_e.pdf]
- **Practical consequences (practitioner, reasonable):**
  - Keyword tools under-report Hebrew volume because variants are split; use Search Console queries and Google Trends as the primary source.
  - Use the natural form in the title/H1, and let variants occur naturally in the text; do not stuff prefixed variants.
  - Developers in Israel search technical terms in English and mixed Hebrew–English; keep product names, API names and error strings in Latin script inside Hebrew text.
  - Spelling variants (ktiv male/haser, transliterations of English terms such as "אפליקציה"/"יישום") are real query splits — pick the more common one for the title and use the other in the body.
- **Competition:** Hebrew developer content is far sparser than English, so indexation and ranking for long-tail technical Hebrew queries is easier — but total volume is small. [PRACTITIONER, unquantified]
- Claims that `.co.il` ranks "5–8% better" or that machine translation is "penalised" are unsourced. [UNVERIFIED]
- Slugs: no Google guidance prefers Latin over Hebrew slugs; Hebrew slugs percent-encode when shared. Keeping the same Latin slug under `/he/` is a defensible convenience choice, not an SEO rule. [my inference]

---

## 9. Zero-budget levers that actually move a small site

Ordered by expected return; evidence is mostly practitioner consensus plus the official direction described above.

1. **Own the navigational query for every product.** Exact app name in `<title>`/H1, Organization + WebSite identity, store listing "website" field pointing to the product page, consistent name everywhere. [PRACTITIONER + update direction]
2. **Links from places the studio already controls or legitimately appears:** GitHub repo "website" field and README, App Store / Play developer and marketing URLs, package registries, author bios on cross-posts (dev.to/Medium with `rel=canonical` back to the site). These are the only reliably free links. [PRACTITIONER]
3. **One citable asset per product domain** — a reference page or free tool answering a question the buyers already search. It earns links and AI citations where a product page does not. [PRACTITIONER; consistent with Google's "non-commodity content" guidance]
4. **First-hand articles with real numbers** — the content class both core updates and AI citation favour. [OFFICIAL direction + PRACTITIONER]
5. **Internal linking discipline:** every article links to the relevant product/project page and back; hubs list everything; no orphans. Free and under full control. [PRACTITIONER]
6. **Verify everything once:** GSC Domain property per registrable domain, Bing Webmaster Tools (import from GSC), IndexNow key + ping on deploy. [OFFICIAL for Bing's recommendation]
7. **Annotate and measure:** GSC annotations for deploys and core updates; read the gen-AI impressions report and Bing grounding queries monthly. [OFFICIAL features]
8. **Preferred sources button** on the blog (Google feature, all languages since Apr 2026, extended to AI Overviews/AI Mode May 2026) — costs nothing; realistic effect for a tiny audience is small. [OFFICIAL feature; effect UNVERIFIED]
9. **Do not publish filler.** Since index selection is partly a site-level quality judgment (§3), every weak page lowers the odds for the strong ones. Fewer, better pages is a free lever. [OFFICIAL speaker statements]

---

# Enforce always

Mechanical, cheap, backed by official documentation. Fail the build or the audit on these.

1. **Indexability:** 200 status, no stray `noindex`, not blocked in robots.txt, snippet-eligible (no `nosnippet`/`max-snippet:0`). Snippet eligibility is also the entry ticket to AI features. [OFFICIAL]
2. **Canonical:** one absolute, self-referencing canonical per page; each language variant canonical to itself; host/trailing-slash form identical in canonical, sitemap, hreflang and internal links. [OFFICIAL]
3. **hreflang:** complete, reciprocal, self-inclusive, absolute URLs, valid codes (`he`, not `iw`), `x-default` → English root; identical set on every member of a cluster; every target 200 + indexable. One method only. [OFFICIAL]
4. **Language truthfulness:** `lang`/`dir` set, and the body really is in that language. [OFFICIAL]
5. **Title + H1:** unique per page, title ≈ H1, ~50–60 characters, real app/brand name present. Meta description unique and human-reviewed. [STUDY for the rewrite-reduction effect]
6. **Sitemap per host,** listed in robots.txt, only canonical indexable URLs, `lastmod` from the content's real last significant change (never build time); no `priority`/`changefreq`. [OFFICIAL]
7. **Structured data that is valid and true:** Organization (home), BreadcrumbList, Article/BlogPosting with author Person, SoftwareApplication on app pages — **with rating only when a genuine, visible one exists**. Markup must match visible content. [OFFICIAL]
8. **No retired markup as a goal:** never add FAQPage/HowTo/sitelinks-searchbox markup for Google's sake. [OFFICIAL]
9. **`og:image` + `og:title` + `og:description` + `og:url` + `og:locale`** on every page, absolute URLs — `og:image` now also feeds Google's thumbnail choice. [OFFICIAL]
10. **Images:** explicit width/height, AVIF/WebP, meaningful alt text reviewed by a person. [OFFICIAL for alt review; PRIOR for formats]
11. **Core Web Vitals lab budget:** LCP ≤ 2.5 s, CLS ≤ 0.1, INP ≤ 200 ms (lab proxy: TBT). [OFFICIAL]
12. **No scaled-content patterns:** no per-keyword page variants, no unreviewed bulk AI pages or translations, no fan-out query pages. [OFFICIAL]
13. **Human review of all AI-assisted text including metadata.** [OFFICIAL]
14. **Cross-property links use brand/URL anchors,** are visible, and are few. [OFFICIAL policy + Mueller]
15. **Don't judge during a core-update rollout** (one is running until ~24 Nov 2026) — and annotate it in GSC. [OFFICIAL]
16. **Preview/alias hosts out of the index** (`*.vercel.app`): noindex or canonical to production. [PRACTITIONER, standard]

# Worth doing

1. IndexNow key + ping changed URLs on deploy (Bing, Yandex, Naver, Seznam, Yep; feeds Copilot). [OFFICIAL — Microsoft]
2. Bing Webmaster Tools verification for every host; read AI Performance (citations, grounding queries, citation share). [OFFICIAL]
3. GSC **Domain properties**, so subdomain sites roll up and the branded filter can apply; add platform properties for YouTube/X. [OFFICIAL]
4. Monthly read of the GSC generative-AI report alongside clicks; treat impressions-up/clicks-flat as the expected shape. [OFFICIAL feature]
5. Author/profile page with Person/ProfilePage markup and `sameAs`; consistent Organization identity across all eight properties. [OFFICIAL types; PRACTITIONER for effect]
6. One reference page or free tool per product domain. [PRACTITIONER]
7. Hub-and-spoke internal links: article ↔ project page ↔ product page; no orphans. [PRACTITIONER]
8. Keep the Search generative AI control at its default (included); do not block `OAI-SearchBot`. [OFFICIAL / secondary]
9. Prune or merge weak pages rather than letting them sit as "crawled – not indexed". Google says delete only as a last resort; improve first. [OFFICIAL]
10. Preferred sources button on the blog. [OFFICIAL feature]
11. VideoObject on pages whose main content is a demo clip. [OFFICIAL]
12. Hebrew: decide title wording from Search Console queries and Trends, not from keyword tools. [PRACTITIONER]
13. Use GSC annotations for every deploy that changes templates. [OFFICIAL feature]

# Dead / do not bother

1. **FAQ rich results** (ended 7 May 2026), **HowTo** (2023), **sitelinks search box** (Nov 2024), plus the seven types retired in 2025 and practice problem (Jan 2026). [OFFICIAL]
2. **llms.txt / "AI text files" / Markdown mirrors for Google** — "Search doesn't use llms.txt." Harmless, useless for Google. (Other AI services may read them; that is outside this report's angle.) [OFFICIAL]
3. **Chunking / rewriting content "for AI"**, special AI schema. [OFFICIAL]
4. **Sitemap `priority` and `changefreq`; the sitemap ping endpoint.** [OFFICIAL / PRIOR]
5. **"Recovering from the helpful content update"** as a distinct exercise — the system no longer exists separately. [PRIOR]
6. **Meta keywords; keyword density; exact-match-domain tricks.** [PRIOR]
7. **Third-party "SEO scores"** as a pass/fail gate. [OFFICIAL]
8. **AMP.** Viewer/cache references removed from docs 1 Jul 2026. [OFFICIAL]
9. **Chasing ChatGPT via Bing/IndexNow** as the stated reason — the dependency is now disputed. [STUDY, secondary]
10. **Meta-description polishing for ranking** — ~60–70% are rewritten. [STUDY, old]
11. **Requesting indexing repeatedly / paid "indexing services"** for pages Google declined on quality grounds. [OFFICIAL speaker direction]
12. **Tightened CWV thresholds rumours** (INP 150 ms, LCP 2.0 s). [UNVERIFIED — no Google source]
13. **Buying or exchanging links; widget/footer link distribution across unrelated sites.** [OFFICIAL]
14. **A sitemap as a fix for a 30-page site that is not being indexed** — Mueller: small sites "probably don't need a sitemap". Keep one (it is free and Bing uses it), but it will not fix selection. [OFFICIAL speaker]

# Volatile — re-check every quarter

| Item | Why it moves | Where to check |
|---|---|---|
| Core/spam update calendar; November 2026 core outcome | 3 core + 1 Discover + 4 spam updates in 2026 so far; one in progress | https://status.search.google.com/products/rGHU1u87FJnkP6W2GwMi/history |
| Structured-data gallery | 9+ types retired in 18 months; Google says more "simplification" continues | https://developers.google.com/search/docs/appearance/structured-data/search-gallery and https://developers.google.com/search/updates |
| SoftwareApplication requirements and review-snippet rules | rating requirement + new fake-review guideline (Jul 2026) | software-app doc; review snippet doc |
| GSC generative-AI report metrics | Google promised "additional metrics over time"; CMA timeline says click/CTR data Dec 2026 | Search Central blog |
| Search generative AI control; page-level AI controls | page-level due ~Mar 2027 (CMA) | Search Console help; SEJ |
| AIPREF shared robots.txt training token | Google support targeted for 2027 | https://developers.google.com/search/blog/2026/10/ai-training-control |
| AI Overview coverage and CTR impact | −34.5% (Apr 2025) → −58% (Dec 2025) in the same vendor's series; trigger mix broadening to commercial/navigational | Ahrefs, Semrush, Pew, Sistrix |
| AI Mode share of searches | ~0.34% early 2026; any default-on change would alter everything | Similarweb/SparkToro; Google I/O announcements |
| ChatGPT's retrieval sources (own index vs Bing vs Google) | reversed within 18 months | Search Engine Land; OpenAI crawler docs |
| Bing AI Performance features | four features added four months after launch | https://blogs.bing.com/webmaster |
| IndexNow participants | Amazon listed as endpoint; Google still out | https://www.indexnow.org |
| Title rewriting incl. AI-generated headline test | test confirmed Mar 2026, scope unknown | Search Central; trade press |
| Site reputation / spam policy wording | changed Apr and Aug 2026 | https://developers.google.com/search/essentials/spam-policies |
| Branded filter / query groups eligibility | volume thresholds undisclosed; small sites may become eligible | GSC UI |
| Preferred sources | expanding surface by surface | Search Central docs |
| Hebrew handling | no authoritative source; only own GSC data can answer | own Search Console |

---

## Contradictions and unresolved points

1. **Small sites in core updates:** German agency data says brands gained and small sites lost; SEOZoom (Italy) shows an SMB-focused portal as top grower. Likely both true — the axis is specialist/original vs interchangeable, not size.
2. **Reddit/Instagram in March 2026:** Sistrix UK up, Amsive global down.
3. **ChatGPT ↔ Bing:** 87% overlap (Feb 2025) vs ~1.5% (Aug 2026). Different product generations; the later data should win, but I could not open the primary articles.
4. **Bing vs Google on formatting for AI:** Bing recommends FAQ sections and tables; Google says no special formatting or markup is needed.
5. **lastmod:** official doc says it is used when reliable; the podcast episode's own YouTube chapter list reportedly labels it "deprecated", contradicting the discussion. Trust the doc.
6. **AIO CTR magnitude:** −15.5% to −61% across studies; methods differ (per-visit click share vs position-1 CTR vs experiment). Use "roughly halves clicks on affected queries" as the working figure.
7. **September 2026 spam update targets:** blogs disagree; no Google statement.
8. **AI Mode referrer:** blogs conflict (google.com origin referrer vs `noreferrer`); Google's new Referer page does not address AI Mode.
9. **Subdomain vs subfolder:** Google says no preference; practitioners consistently report subfolders perform better. Both can be true (no algorithmic preference, but separate hosts accrue signals separately).

## What I could not verify

- Any Google statement on what the 2026 core/spam updates specifically targeted (none exists publicly, as far as I found).
- The Search Off the Record quotes (16 Jul 2026 and 1 Oct 2026) against the actual audio/transcripts — taken from trade-press transcription.
- The Search Engine Land originals on ChatGPT's index, and the Bing June 2026 blog body (403 / not opened).
- The Google help page for the Search generative AI control (the doc URL I tried returned 404); details are from Search Engine Journal.
- The exact Google Referer documentation page (URL taken from a secondary source).
- Whether the GSC generative-AI report and branded filter are exposed in the API.
- Whether a mirrored App Store / Play rating legitimately satisfies SoftwareApplication's rating requirement.
- Any measured data on Hebrew morphology handling, Hebrew competition levels, or navigational/long-tail click retention under AI Overviews for small sites.
- Meta-description rewrite rates newer than 2020.
- IndexNow adoption numbers.
- Items marked [PRIOR] were not re-fetched this session.
