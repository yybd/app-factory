# 5 — Off-site authority, entity and distribution (state of evidence, 2026-11-15)

Scope: everything outside a site's own pages that decides whether Google and AI answer engines trust, mention and cite a small brand. Audience: a one-person indie software studio (consumer/utility apps on App Store / Google Play / Mac, open-source dev tools on GitHub, a bilingual EN/HE developer blog, about eight small static sites, no ad budget).

## How to read this report

Evidence strength labels used on every claim:

- **A — primary / official**: platform documentation or a first-party statement, read directly in this session.
- **B — large study, read directly**: a named study with stated sample and method, page fetched in this session. Almost all are from vendors that sell SEO/AI-visibility tools, and almost all are correlational.
- **C — secondary**: known only from a search-result summary or third-party coverage; the original was not opened.
- **D — practitioner opinion / anecdote / vendor claim with no visible method.**
- **M — from my own background knowledge, not re-verified in this session.**

Two structural caveats apply to the whole field:

1. **Nearly every number comes from a company selling a tracker.** Different trackers measure different things (share of all citations, share of answers that cite a domain, share of prompts) and disagree by an order of magnitude on the same engine in the same month. Treat rankings as directional and percentages as non-comparable.
2. **The big correlation studies sample established brands** (Ahrefs: domains with DR above 40 and a keyword of 800+ monthly searches). Nothing in them was measured on a studio of this size. Extrapolation downward is an assumption, not a finding.

---

## 1. Brand mentions vs backlinks as drivers of AI visibility

| Claim | Source, date | Strength |
|---|---|---|
| Across 75,000 brands, branded web mentions correlate with AI Overview brand visibility at Spearman 0.664; backlinks at 0.218; branded anchors 0.527; branded search volume 0.392. Top quartile by web mentions averaged 169 AI Overview mentions vs 14 for the next quartile. | Ahrefs, 2025-05-26, https://ahrefs.com/blog/ai-overview-brand-correlation/ | C (search summary), consistent with the follow-up below |
| Follow-up across ChatGPT, AI Mode and AI Overviews: **YouTube mentions ~0.737** (strongest), YouTube mention impressions ~0.717, branded web mentions 0.664 / 0.709 / 0.656, branded anchors 0.511 / 0.628 / 0.527, branded search volume 0.352 / 0.466 / 0.392, Domain Rating 0.266 / 0.285 / 0.326, number of site pages ~0.194. Backlinks, referring domains, URL rating and **Reddit mentions** described as weak. | Ahrefs, 2025-12-12, https://ahrefs.com/blog/ai-brand-visibility-correlations/ | B |
| Only ~12% of URLs cited by AI assistants rank in Google's top 10 for the original prompt; Perplexity is closest to Google (28.6% of its cited URLs in the top 10). | Ahrefs, mid-2025, https://ahrefs.com/blog/ai-search-overlap/ | C |
| "Earned / third-party" sources are ~84% of AI citations across ChatGPT, Claude and Gemini (25M+ links); paid/advertorial 0.3%; journalism ~27% in May 2026, reported down to ~22% by October 2026. | Muck Rack "What Is AI Reading?", May 2026, https://media.muckrack.com/documents/What_Is_AI_Reading__May_2026.pdf ; October figure via https://www.unite.ai/?p=496470 | C. "Earned" is a very broad bucket (includes social, encyclopedias, government, other companies' sites), which critics say inflates it. |

**What this does and does not establish.** It establishes that, among established brands, being talked about across the web tracks AI visibility far better than raw link counts or site size. It does **not** establish causation (Ahrefs says so itself), and a popular brand will naturally have both more mentions and more AI visibility. The practical reading that survives the caveats: a new page on your own site is the weakest lever; a third-party page that names you in context is the stronger one; a linked mention with branded anchor text does both jobs.

**Contradiction to carry forward.** Ahrefs finds *Reddit mentions* weakly correlated with AI visibility, while citation trackers put Reddit at or near the top of cited domains (section 2). Both can be true: Reddit is cited a lot in aggregate, but a brand's Reddit mention count does not predict that brand's visibility. This undercuts "seed Reddit to get into ChatGPT" as a strategy even before the policy problems in section 6.

**Google's own position.** Its AI optimization guide (2026-05-15) says generative features can show "what's being said about products and services across the web", lists chasing inauthentic mentions among tactics that are not as helpful as they seem, says structured data and llms.txt are not required for AI features, and says no third-party tool has access to its internal systems. https://developers.google.com/search/docs/fundamentals/ai-optimization-guide — **A**.

---

## 2. Which third-party domains AI engines cite, per engine, and how it moved

### 2.1 Snapshot (rankings only; percentages across studies are not comparable)

| Engine | Top cited domains | Source, date | Strength |
|---|---|---|---|
| ChatGPT | Wikipedia, Reddit, Forbes, TechRadar, LinkedIn | Peec, 30M sources, US, March 2026, https://docs.peec.ai/research/most-cited-domains-by-engine | B (rankings only, no method on the page) |
| Perplexity | Reddit, YouTube, LinkedIn, Wikipedia, G2 | same | B |
| Google AI Overviews | YouTube, Reddit, Facebook, LinkedIn, Medium | same | B |
| Google AI Mode | YouTube, Reddit, Facebook, LinkedIn, Yelp | same | B |
| Gemini | Reddit, YouTube, Wikipedia, Medium, PCMag/Forbes | same | B |
| Claude, Copilot | not covered by Peec | — | — |

Supporting, weaker data points:

- YouTube is the most-cited domain in AI Overviews in several 2026 trackers: Ahrefs Brand Radar ~20.9% share, up 34% in six months (June 2026); BrightEdge ~29.5%; "Machine Relations Index" 25.2% of 1,274 runs with Reddit 18.2% and LinkedIn 13.4% (2026-11-03). **C** — three different metrics; only the direction agrees.
- LinkedIn: Semrush, 325,000 prompts, Jan–Feb 2026: LinkedIn second among cited domains; in 14.3% of ChatGPT Search answers, 13.5% of AI Mode answers, 5.3% of Perplexity answers; on ChatGPT and AI Mode individual members' posts/articles are ~59% of LinkedIn citations, on Perplexity company pages are ~59%. https://www.semrush.com/blog/linkedin-ai-visibility-study/ — **C**. **Contradicted** by a Meltwater report (August 2026) that recorded zero LinkedIn citations in ChatGPT and Gemini in its own panel and a share under 1%. Unresolved.
- GitHub is in no engine's top five in general-purpose panels (Peec). For coding queries, a vendor (Presenc, June 2026) reports a GitHub repository cited in 28% of Claude answers, 24% of ChatGPT browsing answers, 21% of Perplexity answers; another vendor says Claude cites GitHub, dev.to and Medium more than other models. **D** — no visible method; plausible, unverified.
- Claude and ChatGPT attach source links to a small share of answers at all (reported well under 2% in one 189k-response analysis, Dec 2025–Jan 2026, vs ~15% for Perplexity). **C/D.** Implication: for those two, being *named* matters more than being *linked*, and it is hard to measure.

### 2.2 Shifts in 2025–2026

| Event | Detail | Source | Strength |
|---|---|---|---|
| Sept 2025: Reddit and Wikipedia collapse in ChatGPT | Reddit in ~60% of ChatGPT answers in early August 2025 → ~10% by mid-September; Wikipedia ~55% → under 20%. 230,000+ prompts, 13 weekly snapshots, 2025-07-14 to 2025-10-12. Medium and Forbes gained on ChatGPT; LinkedIn rose steadily; Quora was among the biggest decliners on AI Mode. | Semrush, 2025-11-10, https://www.semrush.com/blog/most-cited-domains-ai/ | B |
| Cause disputed | One analyst attributes it to Google removing the `num=100` parameter (~2025-09-10), which cut what scrapers and some retrieval pipelines could see; Semrush's own analyst says the size of the drop does not fit that explanation alone. Reddit partly recovered within weeks. | https://www.searchenginejournal.com/why-reddits-chatgpt-citation-drop-isnt-fully-explained/534572/ | C |
| Aug 2026: second Reddit drop in ChatGPT | Reddit share of ChatGPT citations 3.8% (July 18–Aug 7) → 0.5% (Aug 14–17), −86%. Same period: −11% in AI Overviews, −31% in AI Mode. Start coincides with a change to ChatGPT Search query fan-out on Aug 8. OpenAI says it sets no fixed visibility level. The data provider itself calls the size provisional. | Semrush citing Promptwatch, 2026-08-26, https://www.semrush.com/blog/reddits-citations-in-chatgpt-fall/ | B (for the report), C (for the underlying data) |
| YouTube rising in Google's AI surfaces | See 2.1. | several | C |
| Journalism share falling | 27% → 22% during 2026. | Muck Rack via Unite.ai | C |

**The lesson that matters more than any single number:** a platform's citation share can fall by 80% in a week because of a retrieval-pipeline change the platform never announces. No off-site plan should depend on one third-party surface. The March 2026 Peec panel still shows Reddit first overall, and the August 2026 Promptwatch panel shows it at 0.5% in ChatGPT; both are honest readings of different instruments at different times.

### 2.3 App-recommendation queries are a different world

AppTweak, 125,000+ ChatGPT responses, 9,489 non-branded app prompts, US, May 2026 (published 2026-09-30): **App Store listing 37.6% of cited sources, Google Play 9.6% (47.5% combined), open web 27%, no source cited 22.6%**. Varies by category (Weather 65.8% store listings; Food & Drink 29.3%). Games get about five times more Reddit and Wikipedia citations than apps. The 27% open web is not split between a developer's own site and aggregators. Store *ranking position* is reported as not being a direct signal. https://www.apptweak.com/en/aso-blog/which-sources-do-ai-search-engines-cite-when-recommending-mobile-apps — **B** (vendor, ChatGPT only, self-described as directional). No equivalent data found for AI Overviews, Perplexity, Gemini or Claude.

For this studio this is the single most relevant finding in the report: for "best app for X" prompts, the store listing text is the largest citation source and it is fully under the developer's control.

---

## 3. Entity building for a small brand

Goal: make it trivial for a machine to conclude that one name, one domain, one set of profiles and one set of products are the same thing. Most of this is done once.

| Action | What the evidence says | Strength |
|---|---|---|
| **One canonical name, used identically everywhere** (site, store developer name, GitHub org, LinkedIn, YouTube, social handles). Same short description, same logo. | No controlled study; it is the precondition for brand mentions being attributed to you at all, and the Ahrefs correlations are all keyed on brand-name matching. | D / reasoning |
| **`Organization` + `Person` JSON-LD on the studio home page with `sameAs`** to every real profile; `SoftwareApplication` / `MobileApplication` on app pages with `author`/`publisher` pointing at the Organization `@id`; article `author` pointing at the Person `@id`. | Google documents Organization markup as helping it disambiguate an organization and feeding knowledge panels (M). Google's 2026 guide says structured data is **not required** for AI features and warns against overfocusing on it (A). Do it because it is cheap and unambiguous, not because it moves AI visibility. | A (limits), M (benefit) |
| **Wikidata** | Notability needs one of: a Wikimedia sitelink; "a clearly identifiable conceptual or material entity" describable with "serious, publicly available references"; or a structural need. https://www.wikidata.org/wiki/Wikidata:Notability — **A**. In practice (community pages and vendor blogs, **D**): self-created company items with only self-published references and no inbound links from other items are regularly deleted as promotional; paid/COI editing must be disclosed. An open-source project with independent coverage has a far better case than the studio itself. **Do not create an item until there are at least two or three independent, non-self-published references.** | A / D |
| **Wikipedia** | Not realistic. Company notability requires significant coverage in multiple independent reliable sources; attempting it early creates a deletion record. | M |
| **Google Knowledge Panel** | No creation path; it appears when Google is confident of the entity, and can be claimed afterwards. Practitioner reports of ~8 weeks after aligning profiles and schema are anecdotes. A Google Business Profile is the usual trigger for local businesses, which a remote software studio is not. Treat a panel as a lagging indicator, not a task. | D |
| **GitHub organization** with verified domain, URL, description, pinned repos; every README links home | Low cost. External links in rendered READMEs carry `rel="nofollow"` (reported by developers who inspected the HTML; not confirmed against GitHub docs in this session) — so the value is entity association, referral traffic and being read by coding assistants, not link equity. | C / D |
| **App Store / Google Play developer page**: developer name identical to the brand; Marketing URL, Support URL and Privacy URL on the studio's own domains | These are the store's own outbound references to the site, and store listings are the top cited source for app prompts (2.3). | B (indirectly) |
| **LinkedIn company page + founder profile** | LinkedIn is in the top five cited domains on four of five engines in the Peec panel, with posts and articles by individuals the majority on ChatGPT and AI Mode (Semrush) — but see the Meltwater contradiction. Free, 30 minutes. | B / C, contested |
| **Crunchbase** | Free basic profile; a common `sameAs` target. No evidence of AI citation value for a studio this size; one small measurement found zero citations to it. | D |
| **YouTube channel** under the brand name | Strongest correlate in the Ahrefs follow-up; top cited domain in Google's AI surfaces. See section 8. | B |
| **Product Hunt** | Entity page plus a launch-day burst. Accounts in 2026 describe saturation and modest results without an existing audience; whether the link is followed is disputed in the sources found. Worth one launch per genuinely new product, with low expectations. | D |
| **AlternativeTo, SaaSHub, G2, Capterra and similar** | **Contradictory.** Pro: every B2B SaaS tool ChatGPT named in one study had Capterra reviews; a 23k-citation analysis reported 3x citation probability for domains with G2/Capterra/Trustpilot profiles; G2 is in Perplexity's top five (Peec). Con: a 172-citation measurement across four software categories found AlternativeTo, Capterra, Crunchbase, SaaSHub, GetApp, Product Hunt, StackShare, TrustRadius and SourceForge cited **zero** times between them; DerivateX found zero G2/Capterra citations across 40 ChatGPT categories; SE Ranking found AlternativeTo and SaaSHub not cited at all in AI Overviews. All vendor or small-sample. | C / D, unresolved |

Verdict on directories for this studio: create the free listing on **AlternativeTo** for each app and tool (it serves human "alternative to X" searches and is a legitimate `sameAs`), skip G2/Capterra (B2B, review-volume driven, irrelevant to consumer utilities), and never pay a "submit to 200 directories" service — Google's spam policy lists low-quality directory links by name (section 6).

---

## 4. Legitimate link and mention earning with zero budget

Ordered roughly by how well each fits a developer who ships real things.

**4.1 Reference / linkable assets on your own domain.** A complete, maintained answer to a question the audience already searches (sizes, formats, limits, a calculation method). Earns citations because citing it saves the citer work. No 2026 study isolates it, but it is the one tactic that fits both Google's "non-commodity content" language (A) and the Ahrefs finding that page count is nearly irrelevant (0.194) while being mentioned is not (B).

**4.2 Open-source READMEs and docs linking home.** Links are probably nofollow (C); value is that coding assistants read repositories, that GitHub is a strong entity anchor, and that repos get mentioned in other people's posts. Each README: one-line description using the brand name, link to the project page on the studio domain, link to the article that explains it.

**4.3 Free tools and original data.** Same mechanism as 4.1. Original numbers are the only content type that journalists and other bloggers must attribute. Evidence: reasoning plus the general earned-media findings; no direct study at this scale. **D**.

**4.4 "Awesome" lists.** One PR per relevant list, following its contribution rules. Sources split on whether they pass link equity (README links reported nofollow); agreed value is targeted traffic, stars and presence in a document that LLMs and humans both read. Low cost. **D**.

**4.5 Journalist-request services — state in 2026.**

- HARO: shut down by Cision (as Connectively) on 2024-12-09; bought and relaunched by Featured on 2025-04-22 as a free email, three times a day. **C**, two sources conflict on whether the purchase was of "HARO" or "Connectively".
- Connectively: a June 2026 company release says it was revived in 2026 and passed 100,000 users. **C** (press release).
- Qwoted has by far the most queries per month, then Featured, then X (#journorequest), per a BuzzStream study of seven platforms. https://buzzstream.com/blog/journalist-request-platform-study/ — **C**.
- Source of Sources (SOS): free, from HARO's original founder. **C**.
- Reality check (M, widely reported): response volume is flooded with AI-written pitches, acceptance rates are low, and requests relevant to an indie app developer are rare. **Budget 15 minutes a week scanning one free digest; answer only where there is first-hand experience.** Do not build a plan on it.

**4.6 Guest posts and podcasts.** A guest article on a real publication with an editorial process is fine. Google lists guest posts "with ranking-passing links or keyword-rich anchor text" as link spam when done as a campaign (A). Rule: brand-name or bare-URL anchor, one link, a publication that has readers. Podcasts: the transcript and show notes produce a named mention plus usually a link; YouTube-hosted episodes count as YouTube mentions.

**4.7 Cross-posting to dev.to / Medium / Hashnode with canonical — help or leak?**

- All three support a canonical pointing at the original (`canonical_url` on dev.to, `originalArticleURL` on Hashnode, Medium via import). **C/D**.
- **Google's position contradicts common practice**: since May 2022/2023 Google no longer recommends cross-domain canonical for syndicated content and recommends that the partner copy be `noindex`; canonical is a hint and the stronger host can still be chosen. https://searchengineland.com/?p=406491 and https://www.searchenginejournal.com/google-issues-statement-about-support-for-cross-domain-canonicals/486255/ — **C** (coverage of official guidance; Google doc not opened here). You cannot set `noindex` on dev.to or Medium.
- No independent data found on how often a cross-post outranks its original. Practitioners report it happening and recommend publishing on the own site first and waiting 1–3 days for indexing. **D**.
- **AI-citation angle changes the calculation.** Medium is in the top five cited domains for AI Overviews and Gemini, and gained on ChatGPT after September 2025 (Peec, Semrush — B). An AI answer that cites the Medium copy still names the author and the tool. So a cross-post "leaks" Google ranking in the worst case but *adds* a mention surface.
- **Recommended resolution:** publish on own site → wait until indexed (check in Search Console) → cross-post with canonical set → make the cross-post's first line a link to the original and its closing line a link to the tool. For flagship pieces whose ranking matters, cross-post an abridged version that links to the full one instead of the whole text. Medium Partner Program earnings require exclusivity (D) — irrelevant here.

**4.8 Hacker News, Reddit, Lobsters — etiquette and what gets you banned.**

- **Hacker News** (A, https://news.ycombinator.com/newsguidelines.html): do not use HN primarily for promotion — own work "part of the time" is fine; do not solicit upvotes, comments or submissions; original titles, no site name, no superlatives; no generated/automated submissions. Show HN (C, from secondary guides quoting the Show HN rules): must be something people can try — not a blog post, landing page, sign-up page or list; be present in the thread. What gets a domain penalised or banned (M, from long-standing moderator statements; not re-verified): voting rings, sockpuppets, an account that only ever submits one domain, booster comments from friends. Posts that link to a GitHub repo with a real README do better than posts that link to a marketing page (D).
- **Reddit**: sitewide spam policy is the floor (repeated or unsolicited actions that harm communities; the same link blasted across subreddits is treated as coordinated spam); the "9:1 / 10%" ratio is a community norm some subreddits adopt, not a fixed sitewide rule; each subreddit sets its own promotion rule, often stricter. **C** (Reddit's own policy pages were not opened). Always: read the sidebar, disclose "I built this", post where self-promotion threads exist, answer questions where your tool is one honest option among several.
- **Lobsters**: invite-only; self-promotion should be a minority of activity, and accounts that mostly submit their own domain get flagged. **M**, not verified this session.
- A skill should encode: one post per community per release, written by the author under their own long-lived account, with disclosure; never ask anyone to upvote; never schedule or automate submissions.

**4.9 Newsletters.** Curated developer and indie-app newsletters accept submissions for free; an inclusion gives a link, a mention in an archived web page, and a traffic burst. No study; the mechanism is the same as any third-party mention. **D**.

---

## 5. Listicles: the clearest case of "works in LLMs" colliding with "being cracked down on"

| Finding | Source, date | Strength |
|---|---|---|
| "Best X" blog lists were 43.8% of source page types across 750 top-of-funnel ChatGPT prompts; higher position on **third-party** lists tracks being recommended; 79.1% of cited lists were updated in 2025; ~35% of cited lists sit on low-authority domains; the brand's own self-promotional list appeared in 34% of software prompts where it was recommended. The author concluded that publishing self-promotional lists had no apparent downside. | Ahrefs, 2025-12-04, https://ahrefs.com/blog/best-lists-research/ | B |
| Self-promotional listicles are ~11% of AI citations in the software-review niche (232k citations, 13k listicles, six engines, Dec 2025–Feb 2026): ChatGPT 3.6%, AI Mode 10.3%, Perplexity 10.4%; stable over 12 weeks, no sign of systemic correction. Peec nonetheless recommends against the tactic. | Peec, March 2026, https://docs.peec.ai/research/self-promotional-listicles | B |
| Seven SaaS sites lost 29–49% of Google visibility from ~2026-01-20, weeks after the December 2025 core update; six of seven carried 10–340 self-ranking listicles — together with scaled AI content, fake date refreshes and misused rating schema. Author states it is correlation, sites anonymised, Google unconfirmed. | Lily Ray, 2026-02-05, https://www.searchenginejournal.com/is-google-finally-cracking-down-on-self-promotional-listicles/566529/ | B (small, unverifiable sample) |
| AI Overviews cited self-promotional listicles 323 times across 80 B2B "best software" queries, and in **69%** of cases did **not** recommend the brand that published the list — the list fed the answer and a competitor got the recommendation. | Lily Ray via Search Engine Land, mid-2026, https://searchengineland.com/google-ai-overviews-cite-self-serving-listicles-recommend-competitors-480573 | C |
| Experiment: 34 self-promotional pages on five domains, 9,886 AI answers, Feb–May 2026. Helped a **new, unknown** brand get mentioned; barely moved an established product. Being cited is not being recommended. | Ahrefs, 2026-07-06, https://ahrefs.com/blog/self-promotional-content-ai-seo-experiment/ | C |
| Counter-evidence on the crackdown: a 5.32M-row study could not attribute the listicle decline in top positions to self-promotion specifically; another report shows vendor listicles gaining 38% median traffic since January. | Growth Memo / ppc.land, 2026 | C |
| Google added "attempting to manipulate generative AI responses in Google Search" to the definition of spam (2026-05-15), and its guide says building pages per fan-out query to manipulate AI responses violates the scaled-content-abuse policy. The June 2026 spam update was the first after that wording. | https://developers.google.com/search/docs/essentials/spam-policies and the AI guide | A (wording), C (enforcement) |

**Synthesis.** The tactic still produces citations in LLMs, most clearly for brands the model knows nothing about. It is also now explicitly inside Google's spam definition in spirit, is associated (not proven) with site-level visibility losses, and often hands the recommendation to a competitor. For a one-person studio the asymmetric bet is obvious: do not publish lists that rank yourself first. The legitimate version is an honest comparison page that states who made it, describes real trade-offs, and says when a competitor is the better choice — and the higher-value version is being included in *someone else's* list.

---

## 6. Risky or against policy

Google's link-spam examples, read directly (A, https://developers.google.com/search/docs/essentials/spam-policies):

- buying or selling links for ranking, including exchanging money, goods, services or **free products** for a link or a post;
- excessive link exchanges and partner pages built only for cross-linking;
- automated link creation;
- requiring a link in terms of service or a contract without letting the other side qualify it;
- paid advertorials, native ads, **guest posts or press releases** with ranking-passing links or keyword-rich anchors;
- low-quality directory or bookmark links; widely distributed footer, template or widget links;
- forum comments or signatures with optimised links.

Paid links are acceptable only with `rel="sponsored"` or `rel="nofollow"`.

Practical consequences for this studio:

| Practice | Status | Note |
|---|---|---|
| Paid links, paid "guest post" placements, paid inclusion in listicles | Violation | 2026 spam updates (March, June, August) reportedly did **not** target link spam specifically (C) — that is a statement about those updates, not permission. |
| Giving a free licence or promo code in exchange for a link or review | Violation as written ("free products") | Giving a reviewer access with no condition attached is fine; conditioning it on a link is not. |
| Reciprocal link rings between indie developers | Violation if "excessive" | A few genuine mutual recommendations are normal. |
| **Footer links across the studio's own eight sites** | Grey: "widely distributed footer links" is on the list | Cross-linking sites you own and disclose as yours is normal; keep it to a brand-name link ("by <studio>"), never keyword anchors. |
| "Powered by" links embedded in widgets or open-source templates | On the list when keyword-rich or mandatory | Brand-name anchor, optional. |
| PBNs, expired-domain networks | Violation; no legitimate version | — |
| Parasite SEO / site reputation abuse (publishing on a strong host mainly to borrow its ranking) | Violation; manual actions outside the EEA, treated as a separate site inside it | Posting your own articles under your own name on Medium/dev.to/LinkedIn is not this. Buying a slot on a news site's "sponsored" subfolder is. |
| Scaled content: one page per query variant or fan-out query | Violation (scaled content abuse), named in the AI guide | — |
| Self-ranking "best X" listicles | Not named, but see section 5 | — |
| Reddit / Quora astroturfing | Against platform rules; increasingly detected | Cornell preprint (arXiv 2605.24245; reported by 404 Media 2026-06-15): a 13-word injected comment was enough to steer deep-research agents in a sandbox; agents cited user-generated sites in about half of queries. Reddit says its systems detect astroturfing and that "AEO or chatbot visibility strategies can have unintended and opposite effects". Reddit reported ~25,000 spam items a day detected in Q1 2026; moderators run r/companiesthatspam to name brands (C). Reddit's ChatGPT share then fell 86% in August 2026 — no evidence links the two, but it shows how fast the payoff can vanish. **B** for the research, **C** for the rest. |
| Fake or incentivised reviews (store reviews, testimonials) | Illegal in the US under the FTC rule on reviews and testimonials (16 CFR 465, effective 2024-10-21): covers fake and AI-generated reviews, buying reviews, undisclosed insider reviews, review suppression; civil penalties ~US$53,000 per violation. Enforcement began with warning letters in December 2025 and a DOJ/FTC complaint in May 2026. Both stores prohibit it and remove offenders (M). | C for enforcement detail. A claim of "US$27.4M in settlements, April 2026" appeared on one site and could not be confirmed — ignore. |
| Reviews from the developer, family or employees without disclosure | Covered by the same rule (insider reviews) | — |
| Review gating (asking only happy users to review) | Against store guidelines; use the system prompt (`SKStoreReviewController` / Play In-App Review) for everyone | M |

---

## 7. App-specific: stores, Google and AI

**7.1 Store pages as citation sources.** See 2.3: 47.5% of ChatGPT's cited sources for non-branded app prompts are store listings, read from the public web versions at apps.apple.com and play.google.com (B). Consequences:

- The long description is read as a web page by a retrieval system. Write the first paragraph as a plain statement of what the app does, for whom, on which platforms, at what price model — the sentence you would want quoted. (On the App Store the description is not a store-search ranking field (M), which historically made developers neglect it; that neglect is now expensive.)
- Category context matters: utilities and weather lean heavily on listings; lifestyle categories lean on the open web.
- 22.6% of answers cite nothing — recommendations from training data. Only long-run brand presence on the open web moves that.

**7.2 Google Play, Ask Play and Gemini.** At I/O 2026 (2026-05-19) Google announced Ask Play (a conversational overlay in the Play Store) and app discovery inside the Gemini app. https://developer.android.com/blog/posts/i-o-2026-what-s-new-in-google-play — A for existence (via search summary of the official post; treat as C). The claim that Ask Play draws on the developer's website as well as the listing and reviews comes from ASO vendors, not from Google — **D**. Most Play AI features are English-device only so far (C).

**7.3 App packs and store pages in Google web search.** Nothing official or recent was found. Third-party glossaries (undated, likely old) say the mobile app pack is ranked by a different algorithm from store search and appears to weigh title, short and long description text and ratings, not the iOS keyword field. **D — treat as unverified.** What is safe: for a query like "<app name> app" Google usually ranks the store page and the developer's own page; owning both results is the goal.

**7.4 Linking web pages to store listings.**

- **Smart App Banner** (Safari, iOS/iPadOS): `<meta name="apple-itunes-app" content="app-id=NNN, app-argument=URL">` on the app's web page. It is a conversion aid for Safari visitors, not a ranking signal. **M** — Apple's documentation was not re-read in this session.
- **Universal Links / Android App Links** (`apple-app-site-association`, `assetlinks.json`): a cryptographic statement that the domain and the app belong together. No evidence it affects ranking; it is the strongest machine-readable site-to-app association available. **M**.
- **Official store badges** linking to the listing from the app page; **Marketing URL / developer website fields** linking from the listing back to the app page. Two-way consistency between the listing and the page (same name, same one-line description, same screenshots) is what lets an engine merge them into one entity.
- `SoftwareApplication` / `MobileApplication` JSON-LD with `operatingSystem`, `applicationCategory`, `offers`, `downloadUrl`/`installUrl`. `aggregateRating` only when the rating is real, visible on the page and attributable (store rating with source stated); misused rating schema was one of the shared traits of the sites that lost visibility in January 2026 (B).

**7.5 Review signals.** Ratings and review text are visible on the public store page and so are part of what gets retrieved. No study isolates their weight in AI answers. Legitimate levers: the system review prompt at a moment of success, replying to reviews, fixing what one-star reviews name. **D**.

**7.6 ASO ↔ SEO synergy that is actually supported.**

1. Store description = citation source (B).
2. One product page per app on the studio's domain = the "open web" 27% and the entity home for that app.
3. Third-party mentions of the app name (reviews, lists, forums, videos) = the brand-mention correlate (B) and the only lever on the 22.6% no-citation answers.
4. Branded search volume correlates 0.35–0.47 with AI visibility (B) and brand searches are widely believed to feed store search as well (M).

---

## 8. YouTube and video — minimum viable approach for a solo developer

Evidence:

- YouTube mentions are the strongest correlate of AI brand visibility in the Ahrefs follow-up (0.737) — B, correlational, established brands.
- YouTube is the top cited domain in AI Overviews and AI Mode (several trackers; B/C). ChatGPT cites YouTube much less (C).
- An OtterlyAI analysis known here only through secondary write-ups (**C**, numbers vary between write-ups): ~94% of cited YouTube videos are long-form, Shorts ~6%; 5–20 minutes is the most-cited length; **~41% of cited videos had under 1,000 views and ~35% of cited channels under 10,000 subscribers**; view count barely correlates with citation. A vendor claim that chapters raise citation 4x is unverified (D).

If the small-channel finding holds, video is unusually accessible: the engine is reading the title, description, chapters and transcript, not the audience size.

Minimum viable programme (about 2–3 hours per video, screen recording only):

1. One channel under the exact brand name; channel description with the one-line studio description and links to the site; add the channel to `sameAs`.
2. One video per app and per open-source tool, 4–10 minutes: what problem, demo, limits, price/licence. Speak the product name and the brand name aloud in the first 20 seconds — the transcript is the text that gets read.
3. Title phrased as the question a user would ask. Description: two-sentence answer first, then links to the product page and store listing, then the key facts in text. Chapters with descriptive names. Upload a corrected caption file rather than relying on auto-captions for product names.
4. Embed the video on the product page with `VideoObject` markup.
5. Later: one "how to do X" video per reference page that already earns search impressions.

Being mentioned in *other people's* videos is what the Ahrefs metric actually counts. Sending a free, no-strings access code to small reviewers who cover the category is legitimate; conditioning it on coverage or a link is not (section 6).

---

## 9. Hebrew-language off-site landscape

**Nothing solid exists.** No independent study of AI citations for Hebrew queries was found. The only Israel-specific material is from a PR agency (5W, April 2026) asserting that Hebrew is "a thin source pool" for AI citations, and from agency sales pages — **D**. AppTweak notes Google Play's AI features are English-device only so far (C).

What can be said by reasoning rather than evidence (label: **inference**):

- A thin source pool cuts both ways: fewer Hebrew third-party pages exist to mention you, and a single good Hebrew page faces little competition for a Hebrew prompt.
- Engines answering a Hebrew prompt frequently retrieve English sources and translate. So the English entity work is the foundation; the Hebrew layer should make the mapping explicit — same brand name in Latin script on Hebrew pages, `hreflang` pairs, the Hebrew transliteration of the name stated once near the Latin form, and `alternateName` in the Organization markup.
- Hebrew venues that exist for a developer: Hebrew tech communities on Facebook, Telegram and WhatsApp (largely invisible to crawlers), Hebrew tech blogs and news sites, LinkedIn posts in Hebrew, Hebrew YouTube. Their weight in AI answers is **unmeasured**.
- The only reliable method here is the studio's own measurement: a fixed set of 15–20 Hebrew prompts run monthly across the engines, logging which sources are cited.

---

## 10. Measurement — what is free and what it actually tells you

| Instrument | What it measures | Status / caveat |
|---|---|---|
| **Bing Webmaster Tools → AI Performance** | Citations and cited pages in Copilot and Bing AI answers, grounding queries; since 2026-06-16 also Intents, Topics, Citation Share, Compare. Free, public preview since February 2026. | C. Microsoft ecosystem only; no clicks. |
| **Google Search Console → generative AI performance report** | Impressions in AI Overviews + AI Mode combined, by page, country, date, device. Launched ~2026-06-03, reported on all properties by 2026-08-31. | C. Impressions only, no prompts, cannot separate AI Overviews from AI Mode. |
| **Search Console branded-query filter** | Brand search impressions/clicks — the proxy for branded search volume. | M (introduced late 2025; not re-verified). A regex filter on the brand name does the same job. |
| **Analytics referrals** from chatgpt.com, perplexity.ai, gemini.google.com, copilot.microsoft.com, claude.ai | Clicks from AI answers | Undercounts: many AI answers produce no click and apps strip referrers. |
| **Fixed prompt panel, run by hand or by script monthly** | 20–30 prompts per language (category prompts, "alternative to X", "how do I Y") × 4–5 engines; log: brand named? recommended? which URLs cited? | The only instrument that measures *mentions without citations* and competitors. Answers vary run to run — run each prompt three times and record frequency, not a single result. |
| **Search operators / alerts for the brand name** minus own domains | New third-party mentions | Free, crude, sufficient at this scale. |
| **Search Console → Links** | Referring domains | Lagging, incomplete. |
| **App Store Connect / Play Console**: product page views by source (web referrer, search), conversion | Whether web and brand work reaches the stores | — |

Vendor trackers are unnecessary at this size; a prompt panel plus the two free webmaster reports covers it. Remember Google's own warning that no third-party tool sees its internal systems (A).

---

## 11. Contradictions flagged

1. **Reddit: top cited domain (Peec, March 2026) vs 0.5% of ChatGPT citations (Promptwatch, August 2026) vs weak correlation between a brand's Reddit mentions and its AI visibility (Ahrefs, December 2025).** Different instruments, different dates, different questions. Net: Reddit matters to engines in aggregate and is unreliable as a brand lever.
2. **LinkedIn: 14.3% of ChatGPT Search answers (Semrush, early 2026) vs zero LinkedIn citations in ChatGPT (Meltwater, August 2026).** Unresolved.
3. **Self-promotional listicles: "no apparent downside" (Ahrefs, December 2025) vs associated visibility losses (Ray, February 2026) vs "stable 11% of citations, no correction" (Peec, March 2026) vs "works only for unknown brands, cited is not recommended" (Ahrefs, July 2026).** The later, more careful work converges on: marginal benefit, real risk.
4. **Review directories: "3x citation probability" and "100% of named tools had Capterra reviews" vs several measurements finding zero directory citations.** All weak; likely category-dependent (B2B SaaS vs consumer apps).
5. **Cross-domain canonical for cross-posts: universally recommended by developer guides vs not recommended by Google since 2022–23 (noindex preferred).**
6. **Cause of the September 2025 Reddit/Wikipedia drop: `num=100` removal vs "does not fit the size of the drop".**
7. **HARO's status: described both as relaunched and running, and as ended; ownership story differs between sources.**
8. **Structured data: the entity-SEO literature treats `sameAs` as foundational; Google's 2026 guide says structured data is not required for AI features and warns against overfocusing on it.** Both compatible with "do it once, cheaply, and move on".

---

## 12. Prioritized playbook (impact per hour, one person, no budget)

Ordering is a judgement built on the evidence above, not a measured ranking. "Evidence" is the strength of the claim that the action matters at all.

| # | Action | Time | Evidence | How to measure |
|---|---|---|---|---|
| 1 | **Rewrite every store listing's long description as a citable page**: first paragraph = what it does, for whom, platforms, price model; brand and app name exact; developer name identical to the brand; Marketing/Support URLs on own domain. | 30–45 min per app, once per release | B (AppTweak: 47.5% of cited sources) | Prompt panel: is the store page cited, and is the quoted sentence yours? Store Connect / Play Console web-referrer page views. |
| 2 | **Entity consistency pass**: one name, one description, one logo across site, stores, GitHub org, LinkedIn, YouTube; `Organization` + `Person` JSON-LD with `sameAs`; each app page ↔ store listing linked both ways. | 2–3 h, once | A for limits, D for benefit; cheap prerequisite for everything below | Brand-name search shows own site + profiles on page one; Rich Results Test passes; later, a knowledge panel (lagging). |
| 3 | **Set up measurement before changing anything else**: Bing Webmaster Tools AI Performance, Search Console generative AI report, branded-query filter, AI referrers in analytics, and a 20–30 prompt panel per language. Record a baseline. | 2 h once, 30 min/month | — | It is the measurement. |
| 4 | **Every GitHub repo points home**: README first line with brand name, link to the project page and the explaining article; org profile verified with the domain; topics set. | 15 min per repo | C/D (nofollow, but read by assistants and humans) | GitHub traffic → referring sites; referrals from github.com in analytics; coding-query prompts in the panel. |
| 5 | **One demo video per app and per tool on a brand-named YouTube channel**, with spoken brand name, question-style title, text answer in the description, chapters, corrected captions; embed on the product page. | 2–3 h per video | B (correlation, established brands) + C (small channels get cited) | Panel: YouTube URL cited in AI Overviews / AI Mode? YouTube Studio → external and Google Search traffic sources. |
| 6 | **One reference asset per quarter** on the relevant product domain (complete, maintained, non-promotional answer to a searched question; original data where possible). | 1–2 days each | A (Google: non-commodity content) + reasoning | Search Console impressions and referring domains for that URL; Bing AI Performance cited pages. |
| 7 | **Release-driven community posts**: one Show HN per genuinely new tool (repo link, author present), one post in each relevant subreddit that allows it (disclosed), awesome-list PRs, a note to 3–5 curated newsletters. | 2–3 h per release | D (mechanism: third-party mentions) | Referrals on the day; new referring domains in 4–8 weeks; new brand mentions via search operators. |
| 8 | **Cross-post each article** to dev.to and Medium after the original is indexed, canonical set, link to original at top and to the tool at the bottom; a LinkedIn post or article by the founder for each. | 20–30 min per article | B/C (Medium and LinkedIn among top cited domains; LinkedIn contested) | Search Console: original stays the indexed version for its title query. Panel: which copy gets cited. |
| 9 | **Get into other people's lists and comparisons**: for each app, find the three third-party "best X" / "alternatives to Y" pages that AI answers already cite (from the prompt panel) and send the author a short factual note. Create the AlternativeTo entry. | 1 h per app | B (Ahrefs: third-party list position tracks recommendation) | Inclusion yes/no; panel: brand recommended on those prompts. |
| 10 | **Unconditional access for small reviewers / YouTubers** in the category; a podcast appearance or guest article when invited or when there is a real story (original data, an open-source release). | 1–2 h per outreach batch | B (YouTube mentions correlate) / D | Mentions found; referrals. |
| 11 | **Journalist-request digest**: one free service, 15 min/week, reply only with first-hand expertise. | 1 h/month | C (services exist), low hit rate | Placements per quarter; drop after two empty quarters. |
| 12 | **Wikidata item for an open-source project** — only after 2–3 independent references exist; never for the studio first. | 1 h, later | A (criteria) / D (practice) | Item survives 90 days. |
| 13 | **Hebrew layer**: Hebrew prompt panel; Hebrew LinkedIn/YouTube versions of what already exists; `alternateName` and hreflang. | folded into the above | none (inference only) | Hebrew prompt panel. |

Review cadence: monthly prompt panel and report check (30 min); quarterly re-read of the "Volatile" list below and re-ordering of steps 5–10 by what the panel shows is actually being cited in the studio's categories.

---

## 13. Never do

1. Never buy links, sponsored-post placements, listicle inclusions or "guest post packages", and never pay a directory-submission service.
2. Never offer a licence, promo code, discount or payment **in exchange for** a link, a review or a mention.
3. Never write, buy, solicit from friends/family, or generate with AI any store review or testimonial; never gate review prompts to happy users only.
4. Never post about your own product on Reddit, HN, Quora, Lobsters or any forum without disclosing authorship; never use a second account; never ask anyone to upvote or comment; never automate or schedule submissions.
5. Never publish a "best X" list on your own site that ranks your own product first; never create one page per query variant or fan-out query.
6. Never use keyword-rich anchors in links you control on other sites (profiles, guest posts, footers across your own sites, widget credits) — brand name or bare URL only.
7. Never join a link-exchange ring or build a network of sites whose purpose is linking.
8. Never rent a subfolder or sponsored slot on a high-authority site to rank content there.
9. Never create a Wikipedia article or a Wikidata item about yourself or the studio without independent sources, and never edit them without disclosing the conflict of interest.
10. Never add `aggregateRating` or review markup that is not backed by real, visible, attributable ratings; never refresh `dateModified` without changing content.
11. Never cross-post a full article before the original is indexed, and never without a canonical/back-link to the original.
12. Never report an AI-visibility number from a vendor tracker as fact, and never build the plan on a single third-party platform.

---

## 14. Volatile — re-check every quarter

1. **Reddit's citation share per engine**, especially ChatGPT (two collapses in twelve months; August 2026 figure is provisional).
2. **Which domain leads each engine** (Peec / Semrush / Ahrefs Brand Radar panels); YouTube's share in AI Overviews and AI Mode; LinkedIn's contested share; Medium's.
3. **Google spam policy wording and spam updates** — whether a link-spam-specific update lands; how "manipulating generative AI responses" is enforced; any explicit statement on self-promotional listicles.
4. **Google's AI optimization guide** (first published 2026-05-15) — changes to what it calls ineffective.
5. **Search Console generative AI report** — whether clicks, prompts or an AI Overviews / AI Mode split are added. **Bing AI Performance** — still in preview, features changing.
6. **Store-side AI discovery**: Ask Play and Gemini app discovery rollout beyond English; any Apple equivalent; whether AppTweak's 47.5% store-listing share holds and whether anyone measures engines other than ChatGPT.
7. **Journalist-request services**: which of HARO / Connectively / Featured / Qwoted / SOS are alive, free and not drowned in AI pitches.
8. **Canonical support and indexing behaviour on dev.to, Medium, Hashnode**; Google's guidance on syndication.
9. **FTC reviews-rule enforcement** and store review-policy changes.
10. **Community rules**: HN guidelines, Reddit sitewide spam policy and each target subreddit's sidebar, Product Hunt launch rules and link attributes, GitHub's `rel` treatment of README links.
11. **Wikidata notability practice** for software and companies.
12. **Hebrew**: any real study of Hebrew-prompt citation sources.

---

## 15. Not verified in this session

- The original May 2025 Ahrefs post, the Semrush LinkedIn study, the Meltwater PDF, the Muck Rack reports, the OtterlyAI YouTube study, the BuzzStream platform study and Google's own syndication documentation were seen only through search summaries or coverage (C).
- One requested 2026 synthesis (thrivestack.ai) did not resolve and was not read.
- Reddit's own spam and self-promotion policy pages, the Show HN rules page, Lobsters' rules, Apple's Smart App Banner documentation, and GitHub's link-attribute behaviour were not opened; statements on them are C or M as labelled.
- Whether a Product Hunt link is followed; how HN applies domain-level penalties; how Google ranks app packs in 2026; which search index Claude uses — no reliable source found.
- All claims about the Search Console branded-query filter, Universal Links / App Links, App Store description not being a store-search field, and store review-prompt rules are from background knowledge (M).
- Nothing in any study was measured on a brand of this studio's size, in the consumer-utility app category outside ChatGPT, or in Hebrew.
