# 3 — Content strategy and the article brief (2026)

Research date: 2026-11-15. Scope: how an SEO-strategist skill should decide WHAT to write and hand a precise brief to a separate writing skill, for a small, low-authority indie software studio (apps, open-source developer tools, an English + Hebrew blog), where the audience is both Google and AI answer engines.

**How to read the evidence labels**

- **[A] Primary / official** — Google documentation, a peer-reviewed paper, or a patent, read directly.
- **[B] Large dataset study, method disclosed** — vendor study with a stated sample and method, read directly or via a reliable trade summary. Correlational unless stated.
- **[C] Vendor/agency claim or small sample** — directional only.
- **[D] Practitioner consensus / opinion** — no data.
- **(unverified)** — I saw the claim only in a search summary or secondary write-up and did not open the primary source.

Caveat that applies to the whole file: almost every "AI citation" study is published by a company that sells AI-visibility tooling, is correlational, and covers one engine in one quarter. The numbers disagree with each other more often than they agree. The skill should encode the *direction* of findings, never a specific multiplier.

---

## 0. The ten findings that should shape the skill

1. **Retrieval beats formatting.** The largest measured driver of being cited is being retrieved and ranked high for the query or its sub-queries; on-page structure is a second-order effect. (AirOps/Indig, Apr 2026 [B]; SIGIR '26 paper [A]; Google AI docs [A].)
2. **Google's official position is "no special optimization."** Same index, same ranking systems; "non-commodity content" is the lever Google names as most important; chunking, llms.txt, special schema and mass pages per fan-out query are listed as myths or, for the last, spam. [A]
3. **"Information gain" is a real patent and an unconfirmed ranking signal.** The practical rule it supports (say something the other results do not) is also what Google's docs, the GEO paper and the citation studies all point to. [A patent / D application]
4. **Evidence beats style.** Adding statistics, quotations and cited sources was the strongest tested intervention in the one peer-reviewed GEO benchmark; keyword stuffing was negative; formatting-only edits had little effect in the SIGIR '26 controlled test. [A]
5. **Front-load, but do not fragment.** ChatGPT cites disproportionately from the top third of a page; direct definitions and question headings are over-represented in cited passages [B]. Google explicitly says do not split content into bite-size chunks for LLMs [A]. These are reconcilable: one coherent article whose sections each open with a self-contained answer.
6. **Length does not matter; focus does.** Near-zero or slightly negative relationship between word count and citation; focused 500–1,000-word pages did marginally better than 5,000+ in one dataset. [B]
7. **Freshness is a gatekeeper for AI engines.** A recent visible date was one of four decisive factors in the controlled study, and ~75% of cited pages in a field study were updated within a year — mostly *old pages refreshed*, not new ones. [A]/[B]
8. **Schema is not a citation lever.** A matched-control study found no uplift from adding JSON-LD; keep it for rich results and entity clarity only. [B]
9. **Topic clusters are sound architecture with weak quantified proof.** No independent study shows clusters cause rankings; every multiplier in circulation is vendor-sourced. [C]/[D]
10. **AI-written is not penalised; unreviewed, valueless, scaled is.** Google's policy targets purpose and value, not the tool, and its own guide now tells you to manually fact-check AI output. [A]

---

## 1. Topic selection without paid tools

### 1.1 Sources of real demand

| Source | What it tells you | How to use it | Evidence |
|---|---|---|---|
| **Search Console queries** | Demand you already partly satisfy; the only first-party volume data you have | Filter: impressions high, position 8–30, CTR low = "striking distance". Queries where the wrong page ranks = gap or cannibalization. Question-form queries feed the brief's "questions to answer". | [A] tool is official; method is [D] |
| **Search Console "Query groups" / generative-AI performance report** | Clustered demand; AI-feature visibility | Query groups announced 27 Oct 2025 in Insights ([Google](https://developers.google.com/search/blog/2025/10/search-console-query-groups)) [A]. Google's AI guide refers to a "Generative AI performance report" in Search Console ([guide](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide)) [A]; the older AI-features page says AI traffic is folded into the "Web" search type ([doc](https://developers.google.com/search/docs/appearance/ai-features)) [A]. **Contradiction between two Google pages** — check which the property actually shows. | [A], rollout status unverified |
| **Autocomplete, People Also Ask, related searches** | Real phrasing and adjacent questions | Run in an incognito window per language/country. PAA questions become H2/H3 candidates. | [D] |
| **Reddit, Hacker News, Stack Overflow, GitHub issues/discussions** | Problems in the user's own words; unsolved questions | Search for your tool and competing tools; recurring questions with no good canonical answer are topics. Forum threads ranking in Google's top results are a weakness signal (see 1.2). Use these channels for research, not promotion. ([draft.dev](https://draft.dev/learn/generating-content-ideas-that-will-resonate-with-software-developers), [daily.dev](https://daily.dev/blog/content-marketing-strategy-for-developer-tools-technical-documentation/)) | [D] |
| **App-store reviews, support mail, own issue tracker** | Jobs-to-be-done, vocabulary, objections | The studio owns this data; nobody else can write from it. Highest information-gain source. | [D] |
| **AI query fan-out** | The sub-questions an engine actually searches | See 1.4. | [A]/[B] |

No paid tool is required for any of the above. The honest limitation: without a paid tool there is **no reliable search-volume number**. The skill should not invent one; it should record the demand *evidence* (GSC impressions, number of independent forum threads, autocomplete presence) instead.

### 1.2 Judging demand and winnability for a low-authority domain

Difficulty scores are not the test; the live SERP is. Practitioner checklist (all [D]/[C], thresholds are rules of thumb — [Rank Math](https://rankmath.com/kb/find-low-competition-keywords/), [Indie Hackers](https://www.indiehackers.com/post/my-strategies-to-finding-underserved-low-competition-keywords-on-google-25660ff2ff)):

- **Winnable signals:** forum/UGC threads in the top 5; top results older than 2–3 years; thin or off-intent pages ranking; small/unknown sites ranking; query is specific (4+ words) and matches something the studio has first-hand knowledge of.
- **Not winnable now:** top 10 is all major brands, official docs, or the tool vendor itself; the query is a head term; intent is navigational for someone else's brand.
- **AI-era adjustment:** an AI Overview on a purely informational query cuts clicks to the top result substantially — Ahrefs measured ~34.5% lower CTR at position 1 across 300k keywords ([Ahrefs](https://ahrefs.com/blog/ai-overviews-reduce-clicks/)) [B], with later reporting up to 58% (unverified). Informational queries are hit hardest; branded, transactional and local the least (Semrush/SparkToro via trade press, [C]). So "winnable" must include *"is there anything left to win?"* — the goal for a commodity question may be citation and brand mention, not a click.
- **Low authority is less of a handicap in AI answers than in classic ranking.** In the GEO benchmark, adding citations/quotes/statistics raised visibility most for pages ranked 5th (≈ +115% for "cite sources") and *lowered* it for top-ranked pages ([paper](https://arxiv.org/abs/2311.09735)) [A]. AirOps found always-cited pages had slightly *lower* average domain authority than never-cited ones ([AirOps](https://airops.com/report/the-fan-out-effect-what-happens-between-a-query-and-a-citation)) [B]. Victorious reports DA–citation correlation of 0.017 across 177 brands (unverified, [C]).
- **But brand presence elsewhere matters.** Ahrefs (75k brands): branded web mentions correlate ~0.66 with AI Overview visibility, backlinks ~0.22; a follow-up found YouTube mentions the strongest correlate (~0.74) ([Ahrefs](https://ahrefs.com/blog/ai-brand-visibility-correlations)) [B, correlational]. Google's guide says *inauthentic* mentions do not help [A].

Suggested scoring for the skill (qualitative, 0–2 each, publish a topic at ≥6/10): demand evidence · SERP weakness · first-hand material available · product fit · click/citation still obtainable.

### 1.3 Search-intent classification

Classify by what the SERP actually shows, not by the keyword's wording: **informational** (explain/how), **commercial-investigation** (best/vs/alternatives/review), **transactional** (download/buy/pricing), **navigational**. Add two that matter for a dev studio: **troubleshooting** (error string, "not working") and **reference** (sizes, formats, limits, spec). The intent fixes the *format* (section 9). Eli Schwartz's argument, widely repeated, is that top-of-funnel informational content is being commoditised by AI and that mid-funnel/comparative and product-surface content is where effort should go ([Lenny's Newsletter, Sept 2024](https://www.lennysnewsletter.com/p/rethinking-seo-in-the-age-of-ai-eli-schwartz)) [D]; I found no 2026 update of his position.

### 1.4 Query fan-out: what it is and how to get the sub-queries for free

- **Official:** AI Overviews and AI Mode "may issue several related searches across subtopics and data sources" ([Google](https://developers.google.com/search/docs/appearance/ai-features)) [A]. Google's example: "how to fix a lawn that's full of weeds" → "best herbicides for lawns", "remove weeds without chemicals", "how to prevent weeds in lawn" ([guide](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide)) [A].
- **ChatGPT, measured:** Ahrefs, 12 Oct 2026, ~15M fan-outs from Aug–Sep 2026: only 14.4% of responses fan out at all; ~1.6 queries per response; "2026" appears in 17.6% → 22.9% of fan-outs; "official" 10→13%; "price", "reviews", "best", "vs" are the common modifiers; 6.8% are `site:` searches, three-quarters aimed at brand sites ([Ahrefs](https://ahrefs.com/blog/query-fan-out-chatgpt/)) [B]. AirOps/Indig, Apr 2026: 88.6% of queries produced 2 sub-queries ([AirOps](https://airops.com/report/the-fan-out-effect-what-happens-between-a-query-and-a-citation)) [B].
- **Query types** (iPullRank, Jan 2026): related, implicit, comparative, personalised ([iPullRank](https://ipullrank.com/query-fanout-how-to)) [D].
- **Free ways to collect them:** (a) ask two or three engines the head question and record the sub-questions they visibly research and the follow-ups they suggest; (b) PAA + related searches; (c) GSC question queries; (d) the browser-devtools method for ChatGPT (search the `/conversation` response for the query field) — **reported broken since mid-August 2026** when OpenAI changed the payload format ([SEJ](https://www.searchenginejournal.com/chatgpt-rebuilt-its-search-tool-i-read-the-new-language-it-speaks/586710/)) (unverified, [C]); (e) free extractors from SE Ranking and others, same caveat; (f) iPullRank's Qforia needs a paid Gemini key.
- **Does covering fan-out sub-queries raise citation odds?** **Contradiction.** Vendor blogs cite 2.6×–3.4× and "+161%" (all unverified, [C]). The one large dataset I could read says the effect is small and non-monotonic: citation rate 30.6% at 0% heading coverage vs 35.2% at 51–100%, and pages matching 3–4 sub-query headings did *worse* (29.8%) than pages matching 0–1 (≈35.5%) ([AirOps](https://airops.com/report/the-fan-out-effect-what-happens-between-a-query-and-a-citation)) [B]. Conclusion for the skill: use fan-out to *choose* the 2–4 sub-questions one article should answer and to plan sibling pages, not as a coverage target.
- **Hard limit from Google:** creating many pages for query variations or fan-out queries to manipulate rankings is scaled content abuse ([guide](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide)) [A].

### 1.5 Avoiding cannibalization

- Before approving a topic, the strategist must check the site's own inventory: `site:` search, sitemap/slug list, and GSC "query → pages" (more than one URL earning impressions for the same query).
- Materiality heuristic (single practitioner, [C]): flag only when the query has ≥100 impressions and the second URL gets ≥20% of the leading URL's impressions; most overlap is harmless.
- The real test is **same intent**, not same words ([Relevant Audience](https://www.relevantaudience.com/seo/keyword-cannibalization/)) [D].
- Resolution order: update the existing page → merge + 301 → differentiate intent (rename, re-angle) → only then a new URL.
- The brief must carry a field "existing pages on this topic and why this is not a duplicate".

---

## 2. Topic clusters, hub-and-spoke, topical authority

**What the evidence actually says**

- **No independent causal study.** Every circulating multiplier (3.2× AI citations for clustered sites "per Yext", +34% "per Moz", +43%, +63%) reached me only through secondary blogs that disagree about attribution — all (unverified, [C]).
- **Graphite white paper** — 12 sites; higher "topical authority" → faster first impressions/clicks. Uses a proprietary, undisclosed metric ([Graphite](https://graphite.io/five-percent/topical-authority-white-paper)) [C].
- **Ahrefs** offers only a rough proxy and anecdotes ([Ahrefs](https://ahrefs.com/blog/topical-authority)) [D].
- **Google** says AI and classic results come from the same systems, that internal links make content findable, and that its systems understand a page covering multiple topics [A]. It has never published a "topical authority" site score for general web search. (I looked for but did not find a current source on the 2024 leak attributes sometimes cited for this; treat as unverified.)
- **AI-era nuance:** AirOps found focused pages that match the query directly out-perform broad guides for ChatGPT citation, and each page is cited at most once per answer [B]. That favours *several focused spokes* over one mega-pillar.

**How many pages make a cluster?** No evidence-based number exists. Practitioner ranges (5–30) are conventions [D]. For a small studio the defensible rule is: a cluster is one hub plus as many spokes as there are *distinct intents you can answer with first-hand material* — typically 4–8 — and it is finished when the next spoke would be commodity content.

**Internal-linking pattern** (consensus, [D]; Google confirms only that internal links aid discovery [A]):

- Hub links to every spoke from the relevant section, with descriptive anchor text.
- Every spoke links to the hub early (first screen) and to 1–3 sibling spokes where the reader's next question lives.
- Every new article gets at least 2–3 **inbound** links from existing pages on publish day (an orphan is the most common failure); the brief names them.
- Product/tool pages are part of the cluster: spokes link to the product page where it genuinely solves the problem, and the product page links to its articles.
- Bilingual: each language is its own cluster graph; cross-language linking only via `hreflang` and a visible language switch.

---

## 3. Information gain and originality

**The patent.** "Contextual estimation of link information gain" (Google; inventors Carbune and Gonnet Anders; filed 2018, published as WO2020081082 in April 2020 and US20200349181A1 in Nov 2020; grant dates reported inconsistently — 2022 per Ahrefs, June 2024 for a continuation per SEJ). It scores a document by how much *new* information it adds beyond documents the user has already seen, framed largely around assistants ([SEJ](https://www.searchenginejournal.com/googles-information-gain-patent-for-ranking-web-pages/524464/), [Go Fish Digital](https://gofishdigital.com/blog/information-gain-scores/), [Ahrefs](https://ahrefs.com/blog/information-gain/)). Evidence: patent exists [A]; **Google has never confirmed it is a live ranking signal**; SEJ's reading is that it is *not* about having "more" information than competitors. I did not open the patent text itself.

**The practice Google does confirm.** "Non-commodity content" is named as the factor most likely to affect AI-search presence long-term: content from your own knowledge and experience, not something "a generative AI model could easily produce", not recycling "what others on the internet have already said" ([guide](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide), [May 2025 blog post](https://developers.google.com/search/blog/2025/05/succeeding-in-ai-search)) [A].

**Why first-hand material wins — the measurable part.**

- GEO benchmark (KDD 2024): quotation addition ≈ +41%, statistics ≈ +31%, cite sources ≈ +28%, fluency ≈ +28% on position-adjusted word count; keyword stuffing ≈ −8% ([paper](https://arxiv.org/html/2311.09735)) [A; percentages computed from the paper's table; simulated engine, 2023–24 models].
- SIGIR '26 "What Gets Cited" (252k paired trials, six LLMs): evidence vs none, specs vs none, consistent vs contradictory, confident vs hedged, deep vs shallow were significant in 4+ models; "structured vs dense" had no reliable effect ([paper](https://arxiv.org/abs/2605.25517)) [A; synthetic product-review corpus, two-document testbed, brands anonymised — so it cannot speak to brand trust].
- ChatGPT fan-outs increasingly ask for "official", "price", "review", and aim `site:` searches at the brand's own site; Ahrefs' recommendation is to publish first-party facts in plain text ([Ahrefs](https://ahrefs.com/blog/query-fan-out-chatgpt/)) [B].

**Content types still worth making when the AI answers the basic question** (ranked for this studio; evidence mostly [C]/[D] except where noted):

1. **First-party facts about your own products** — pricing, limits, specs, compatibility, changelog. Engines search the brand site for these [B].
2. **Reference / spec pages** kept current (sizes, formats, limits, API behaviour). Durable, linkable, re-citable; freshness matters [B].
3. **Original numbers** — benchmarks, measurements, "we ran X on N cases". Claimed 3–10× citation rate vs standard posts (unverified, [C]); direction supported by [A] GEO paper.
4. **Comparisons** done honestly, including against yourself. DeltaV: comparison pages ≈45% above average citations per retrieval while being ~4% of content (unverified, [C]); SIGIR paper: comparisons significant in 4+ models [A].
5. **Opinionated experience pieces / post-mortems / case studies with numbers** — the canonical "non-commodity" example in Google's own guide [A].
6. **Tools and calculators** — functional utility cannot be summarised away (iPullRank [D]).
7. **Troubleshooting pages** for a specific error or failure, with the exact string, cause and fix.
8. **Listicles** have the largest *share* of citations (≈22% in a Wix dataset of ~1M citations — unverified, [C]) but are the format most exposed to commodity status and to self-serving "best X" abuse. Use only when the list is first-hand.

Not worth making: definitional "what is X" posts with no original angle, generic tip lists, anything whose only source is other search results.

---

## 4. What a state-of-the-art brief contains

**Templates surveyed**

| Source | Fields | Date | Note |
|---|---|---|---|
| [Ahrefs](https://ahrefs.com/blog/content-briefs/) | Working title · goal · audience · sub-topics · product fit · **unique angle** · practical details (deadline, links, reviewers) | Nov 2023 | Deliberately short; says a brief is not a full outline. No AI-search fields. Also catalogues Draft.dev (technical), Freshpaint (product fit), Fio Dossetto's ABCD (audience/brand/context/details), Deel, Omniscient (audience/SEO/brand/conversion). |
| [Semrush](https://www.semrush.com/blog/content-brief/) | Title · audience + knowledge level · primary/secondary keywords · intent · word count · internal links · external links · outline · style guide | Sept 2023 | Word count derived from top-10 average — the practice later data undermines. |
| [iPullRank](https://ipullrank.com/query-fanout-how-to) | Fan-out queries by type · format per query (table, checklist, calculator, FAQ) · canonical page per sub-query · answer first, then nuance · persona | Jan 2026 | The fan-out-native view. |
| [Aleyda Solis](https://www.aleydasolis.com/en/ai-search/ai-search-optimization-checklist) | 10-step AI-search content checklist: chunk/passage-level relevance, answer synthesis, citation-worthiness, topical breadth, etc. | Jun–Jul 2025 | Page returned 403; step wording unverified. |
| Kevin Indig / [AirOps](https://airops.com/report/the-fan-out-effect-what-happens-between-a-query-and-a-citation) | Not a template; data implies: match the query in the headings, 4–10 subheadings, focus over breadth, refresh at ~2 years | Apr 2026 | [B] |
| 2026 agency templates ([Digital Applied](https://www.digitalapplied.com/blog/content-brief-template-2026-seo-writer-handoff-framework), [ProseMedia](https://www.prosemedia.com/blog/content-brief-template-ai-era-seo), [Relevant Audience](https://www.relevantaudience.com/seo/seo-content-brief/)) | Primary + secondary queries · intent · **primary and secondary entities, separated from structure** · core question · point of view · differentiator · must-cover sub-questions · heading skeleton · links in **and** out · success criteria | 2026 | [C]/[D]; consistent with each other. |
| Clearscope, Animalz | — | — | Could not retrieve (404 / no result). Not represented. |
| Eli Schwartz | No template; contributes the gate: "if you can't say what someone will search for, don't do SEO", and product-led framing | 2024 | [D] |

**Convergent field list in 2026** (the template in Appendix A implements all of these): primary query; fan-out sub-queries; intent and SERP notes; reader; angle/thesis and information gain; required evidence; entities and vocabulary; questions to answer; outline with an answer capsule per section; title/meta/slug; schema; internal links in and out; external sources; CTA and product fit; length guidance; language plan; freshness plan; success metric; cannibalization check.

**Two fields the older templates lack and the data now justifies:** an explicit *evidence inventory* (what first-hand material exists — the brief is rejected if this is empty) and a *freshness/update plan*.

**Word count.** Do not set a target. Ahrefs (174k cited pages): correlation with word count near zero (unverified, [B]). AirOps: 500–999 words cited 34.3%, <500 30.5%, 5,000+ 28.6% [B]. Google: "no ideal page length" [A]. The brief should give a *range derived from the outline* and a rule: stop when the questions are answered.

---

## 5. Passage-level writing rules and how strong the evidence is

| Rule | Evidence | Strength | Verdict |
|---|---|---|---|
| **Put the answer early in the page** | Indig, Feb 2026: 44.2% of ChatGPT citations from the first 30% of the page, 31.1% from the middle, 24.7% from the last third, near-zero in the footer ([SEL summary](https://searchengineland.com/chatgpt-citations-content-study-469483), [Growth Memo](https://www.growth-memo.com/p/the-science-of-how-ai-pays-attention)). Original paywalled; sample reported as 18k or ~98k citations by different write-ups. | [B], ChatGPT only, numbers secondhand | Adopt |
| **Answer capsule under each heading** (the section's direct answer in its first 1–3 sentences, understandable alone) | No study tests the specific 40–60-word capsule. Supported indirectly by the above and by vendor figures of +17% to +67% for "answer-first" (unverified, they disagree). Indig: within a paragraph, ~53% of citations come from the *middle* sentences, which argues against a rigid "first sentence only" rule. | [C] for the capsule; [B] for front-loading | Adopt as good writing; do not specify a word count as if proven |
| **Question-form headings that match real queries** | Indig: cited text 2× more likely to contain a question mark; 78% of question-linked citations came from headings (secondhand). AirOps: heading–query similarity raises citation 30.2% → 41.0%, and +19pp at top ranks. | [B] | Adopt, for the 2–5 headings that are real questions; not every heading |
| **Direct definitions ("X is …"), confident non-hedged phrasing** | Indig (secondhand); SIGIR '26: confident vs hedged significant in 4+ models. | [A]/[B] | Adopt — but only assert what the evidence supports |
| **Statistics, quotations, named sources with links** | GEO paper +28–41%; SIGIR '26 evidence factor. | [A] | Adopt — strongest rule in the table |
| **Concrete specifics: prices, versions, limits, specs** | SIGIR '26: price a gatekeeper, specs secondary; Ahrefs fan-out modifiers. | [A]/[B] | Adopt |
| **Visible, real dates (published + updated)** | SIGIR '26: recent timestamp a gatekeeper; Seer: 75% of cited pages updated ≤1 year. "No timestamp vs old" was *not* consistent. | [A]/[B] | Adopt; never fake a date |
| **Tables and lists** | AirOps: both present 33.9% vs neither 31.0%. SIGIR '26: structured vs dense — no reliable effect. | Weak, conflicting | Use when the content is tabular; not a lever |
| **4–10 subheadings, sequential hierarchy** | AirOps: best range for articles (33.2%); gap to other ranges is ~2–3pp. One vendor: 68.7% of cited pages have sequential headings (unverified). | [B]/[C], small effect | Adopt as hygiene |
| **JSON-LD schema** | Ahrefs matched-control, May 2026: no uplift; −4.6% in AI Overviews ([SER](https://www.seroundtable.com/study-schema-citations-study-41311.html)). AirOps: +6.5pp correlation. Google: not required. Reported: FAQ rich results removed from Google 7 May 2026 (unverified). | [B], conflicting | Keep Article/Person/SoftwareApplication for classic rich results and entity clarity; do not expect citations from it |
| **Author byline, bio, E-E-A-T signals** | Conflicting: a 497-page study found no effect; Seer found crawl and Bing-citation gains but zero effect on AI retrieval crawl after controls; a 22-site vendor test claims 2.6× (all unverified, [C]). No AI vendor documents it. | Weak, conflicting | Keep for readers and for Google's quality guidance; not a proven citation lever |
| **Readability** | AirOps: grade 16–17 cited most (35.9%), <8 least (29.6%). GEO paper: "easy to understand" +14%. | Conflicting | Write for the actual reader; do not target a score |
| **Self-contained ~N-word chunks** | Google (Sullivan, Search Off the Record, 8 Jan 2026) says do not turn content into bite-size chunks for LLMs; the AI guide lists chunking as a myth ([SER](https://www.seroundtable.com/google-content-bite-sized-chunks-40728.html)). iPullRank published a rebuttal ([iPullRank](https://ipullrank.com/misinformation-about-chunking)). Retrieval engineers commonly cite 300–500-word chunks ([C]). | **Open contradiction** | Sections that stand alone, yes; an article fragmented to a word count, no |

---

## 6. Two languages: English and Hebrew

- **Re-research, do not translate keywords.** Consensus across multilingual-SEO guides: a literal translation rarely shares volume, intent or competition; research per market, then translate/adapt body copy while rewriting titles, headings, meta and anchors with the local terms ([Sitebulb](https://sitebulb.com/resources/guides/multilingual-seo-and-keyword-research-explained/), [Acolad](https://www.acolad.com/en/services/global-marketing/multilingual-seo-best-practices)) [D].
- **Hebrew specifics — I found no quality published research.** What follows is reasoning, not evidence: prefixed particles (ב/ל/ה/ו/ש) and plene vs defective spelling split a query into variants; developers frequently search technical terms in English or mixed script; Hebrew SERPs for technical topics are thin (winnable) but demand is small. The skill must therefore *test each Hebrew query live* (autocomplete and SERP with Israel/Hebrew settings, GSC filtered to the `/he/` path) rather than assume. A Ranktracker guide advises optimising for both Hebrew and English terms because users mix them ([C]).
- **Machine/AI translation is permitted if it adds value.** Google: its policies "do not strictly define content that has been translated by AI as spam", but the scaled-content policy names automated transformations including translation ([SEL](https://searchengineland.com/google-comments-on-reddits-use-of-ai-to-translate-its-pages-456908), [spam policies](https://developers.google.com/search/docs/essentials/spam-policies)) [A]. Two languages with human review is far from "scaled".
- **AI engines and language — contradiction.** Peec AI (Feb 2026, 10M prompts): 43% of ChatGPT fan-out queries for non-English prompts ran in English; 78% of runs included at least one English fan-out ([Peec](https://peec.ai/blog/chatgpt-searches-in-english-even-when-you-don-t)) [B, vendor]. Temso (7M citations): local-language sources were 85% of Google AI Overview citations for non-English prompts, but English still ~24% for ChatGPT (unverified, [C]). Search Engine Land reports a +122% ChatGPT uplift for sites with an English folder (unverified). Hebrew was not specifically measured in anything I found.
- **Practical rule:** English is the canonical research language and the version AI engines are most likely to retrieve; the Hebrew version serves Hebrew Google and Hebrew readers. Keep both current — a stale twin is worse than none. Use `hreflang` pairs, separate URLs, native-quality Hebrew (not word-for-word), and let the Hebrew title/H1 follow the Hebrew query even when that changes the framing. Where the Hebrew query does not exist as real demand, the Hebrew article is still written (house rule: every article in both languages) but its success metric is readership, not search.

---

## 7. Refresh, decay, prune, merge

- **Freshness correlates with AI citation.** Seer, 24 Jul 2026, 7,683 dated cited pages: 75% updated within a year, 88% within two; only 42% were *first published* within a year — i.e. refreshed old pages dominate. Pages cited every month had a median update age of ~6 months. Seer explicitly declines to prescribe a cadence ([Seer](https://www.seerinteractive.com/insights/study-content-recencys-impact-on-ai-visibility-in-2026)) [B; four brands, non-tech industries].
- AirOps: pages 30–89 days old cited most (32.8%); <30 days least (25.3%); 2+ years ~27.5% [B].
- SIGIR '26: recent vs old timestamp decisive in all six models [A].
- A "citation half-life of ~4.5 weeks" figure circulates (Scrunch/Stacker — unverified, [C]).
- **Do not delete because old.** Google's Search Liaison: age is not a reason to delete; deleting old content will not "magically" help ([SEL](https://searchengineland.com/google-warns-against-content-pruning-as-cnet-deletes-thousands-of-pages-430509)) [A, 2023–24 statements]. There are **no official numeric thresholds**; "zero visits in 6 months" and "<300 words" are vendor conventions.
- **Never fake freshness.** Changing the year in the title without changing substance is claimed to be ignored (plausible, unverified) and is exactly the manipulation Google's policies describe.

Decision rule for the skill, per URL, at each review:

1. Facts wrong or product changed → **update now** (and change the visible "updated" date and `dateModified`).
2. Impressions falling for 3 months, position slipping, still the right page → **refresh surgically**: new numbers, dead links, new section for a new sub-question. Do not rewrite sections that work.
3. Two pages share an intent → **merge** into the stronger URL, 301 the other.
4. Thin, no impressions, no links, no unique content, not needed by readers → **remove** (410) or noindex. Rare on a small site.
5. Evergreen and still accurate → leave it; re-verify annually.

Default cadence for a small site (convention, [D]): review reference/comparison/pricing-bearing pages every 3–6 months, articles at 12 months, and anything touched by a product release on release day.

---

## 8. AI-assisted writing: policy, enforcement, safeguards

**Policy [A]**

- Generative AI is acceptable for research and structure; output must meet Search Essentials; "manually factcheck and review all AI-generated content"; review titles, meta descriptions, structured data and alt text too; consider telling readers how content was made ([Google](https://developers.google.com/search/docs/fundamentals/using-gen-ai-content)). A secondary source dates the fact-check wording to a 1 Oct 2026 revision (unverified).
- Scaled content abuse = "many pages are generated for the primary purpose of manipulating search rankings", regardless of how; examples include generative AI pages with no added value, translating/synonymising scraped content, and stitching pages together. The spam-policy intro now also covers "attempting to manipulate generative AI responses in Google Search" ([spam policies](https://developers.google.com/search/docs/essentials/spam-policies)).
- Quality Rater Guidelines (Jan 2025 revision, §4.6.5–4.6.6 as referenced by Google): Lowest rating when nearly all main content is copied, paraphrased or AI-generated "with little to no effort, little to no originality, and little to no added value" ([SEL](https://searchengineland.com/google-quality-raters-content-ai-generated-lowest-quality-454161)) [A via trade summary; rater guidelines do not directly rank].

**Observed [B]/[C]**

- Ahrefs, Jul 2025, 600k pages: correlation between AI-content share and rank 0.011; 86.5% of top-20 pages contain some AI text; fully-AI pages rarely rank #1 ([Ahrefs](https://ahrefs.com/blog/ai-generated-content-does-not-hurt-your-google-rankings/)) [B; relies on an AI detector].
- Manual actions for scaled content abuse reported in waves from mid-2025; spam updates in June, August and September 2026; anecdotal 50–80% traffic losses for mass-AI sites (all secondary, unverified, [C]).

**Safeguards the skill must enforce** (derived from the above):

1. **No brief without first-hand evidence.** The evidence inventory field must list real material (measurements, code, screenshots, logs, decisions, user quotes with permission). Empty → topic rejected.
2. **Every factual claim traceable** — to a source URL with date, or to the studio's own data. Unverifiable → removed or marked TODO, never invented.
3. **No fabricated quotes, testimonials, numbers or benchmarks.**
4. **One article per approved brief; no bulk generation, no page-per-keyword-variant.**
5. **Human owner reads and approves before publishing**; named author who actually holds the experience.
6. **Translation reviewed by a fluent reader**, not shipped raw.
7. **Metadata reviewed like body copy.**
8. **Publishing pace follows available evidence, not a calendar.**

---

## 9. Formats

| Format | Use when | Evidence note |
|---|---|---|
| **Short answer / focused page (≈500–1,200 words)** | One question, one intent, troubleshooting, a single how-to | Best citation rate band in AirOps [B] |
| **Long article** | An argument, case study or post-mortem that needs the length; original research | Length itself neutral-to-negative; justified only by content |
| **Reference / spec page** | Stable facts people look up repeatedly; must be maintained | Freshness + specifics are gatekeepers [A] |
| **Comparison page** | Commercial-investigation intent; you have hands-on knowledge of both sides | [A]/[C] |
| **Tool / calculator** | The query asks for a quantity or a decision | [D] |
| **Changelog / release notes** | Every release; engines `site:`-search brand sites for official facts | [B] |
| **Docs / README** | Open-source projects; often the page that ranks and gets cited | [D] |
| **YouTube companion** | How-to and demo topics | YouTube is the most-cited domain in Google AI Overviews in several trackers — shares reported from ~25% to ~30% of AIOs, with one tracker showing a 43% monthly drop; among AIO citations ranking outside the organic top 100, >18% were YouTube ([Ahrefs](https://ahrefs.com/blog/ai-overview-citations-top-10)) [B]. **Engine-specific:** Ahrefs measured ChatGPT citations of YouTube falling 27% (Reddit −88%, Wikipedia −80%) from March to September 2026 [B]. So video helps Google surfaces far more than ChatGPT. Publish with a real transcript and a link to the article. |

Related fact for format choice: only ~38% of AI Overview citations came from the organic top 10 in Ahrefs' March 2026 data (down from 76% in July 2025, partly a method change) [B] — sub-query retrieval and non-web-page sources now account for most citations.

---

## 10. Contradictions to keep in view

1. **Chunking.** Google: unnecessary, a myth. Practitioners (iPullRank) and citation data: passage-level retrieval is real and front-loaded passages are cited more. Resolution used here: coherent article, self-contained sections, no word-count fragmentation.
2. **Fan-out coverage.** Vendor claims of 2.6–3.4× vs AirOps' measured +4.6pp and a decline at high coverage.
3. **Schema.** Correlational studies positive; the only matched-control study null-to-negative.
4. **Author signals.** Positive vendor tests vs null studies; no vendor confirmation.
5. **AI Overviews and the top 10.** 76% (Jul 2025) vs 38% (Mar 2026) vs BrightEdge ~17% — different methods and a model change.
6. **Readability.** Higher grade level cited more (AirOps) vs simplification helps (GEO paper).
7. **Tables/lists.** Small positive correlation vs no effect in a controlled test.
8. **Language.** ChatGPT leans English even for non-English prompts; Google AI surfaces cite local-language sources.
9. **Where AI traffic shows in Search Console.** "Web" search type vs a dedicated generative-AI report — two Google pages differ.
10. **Domain authority.** Near-irrelevant for citation in two datasets, yet rank position (which authority feeds) is the strongest citation driver.
11. **Topical authority.** Universally recommended; not independently demonstrated.

---

## Appendix A — Proposed BRIEF TEMPLATE

The strategist fills every field. Fields marked **(gate)** block the hand-off when empty.

```markdown
# Brief: <working title>

Brief ID / date / strategist:
Status: draft | approved | written | published | due-for-review

## 1. Why this, why now
- Business goal:                 <!-- what this article should cause: installs of X, awareness of Y, links to Z -->
- Product fit:                   <!-- which product/tool this naturally involves, and where in the piece; "none" is allowed -->
- Demand evidence (gate):        <!-- concrete: GSC query + impressions/position; N forum threads (links); autocomplete/PAA presence; store reviews. No invented volumes. -->
- Winnability note:              <!-- what the live SERP shows: who ranks, how old, forums present?, AI Overview present? -->
- Realistic prize:               click | citation/mention | link-earning | support deflection

## 2. Query map
- Primary query (one):           <!-- exact wording as searched -->
- Intent:                        informational | troubleshooting | reference | commercial-investigation | transactional
- Fan-out sub-queries (2–4 chosen):   <!-- the sub-questions engines research for this topic; where each came from -->
- Sub-queries deliberately left out:  <!-- and which existing/planned page owns each -->
- Cannibalization check (gate):  <!-- existing URLs on this topic; decision: new page | update <url> | merge into <url>; why this is not a duplicate -->
- Cluster:                       <!-- hub URL; this page's role: hub | spoke -->

## 3. Reader
- Who:                           <!-- role, skill level, what they already know -->
- Situation / trigger:           <!-- what just happened that made them search -->
- What they must be able to do after reading:

## 4. Angle
- Thesis in one sentence (gate):      <!-- a claim someone could disagree with, or a result -->
- Information gain (gate):            <!-- what this page says/shows that the current top results and an AI answer do not -->
- Evidence inventory (gate):          <!-- first-hand material that exists TODAY: measurements, code, screenshots, logs, configs, decisions, dated events. Each with where it lives. -->
- Evidence still to produce:          <!-- what must be measured/captured before writing; owner -->
- External sources to cite:           <!-- URL + date + what each supports; primary sources preferred -->
- Claims that must NOT be made:       <!-- unverified numbers, comparisons we cannot back, competitor claims -->

## 5. Vocabulary
- Entities that must appear:          <!-- products, versions, standards, APIs, file formats, people/orgs — exact names -->
- Terms to define on first use:
- Reader's own words to mirror:       <!-- phrasing lifted from forums/reviews/GSC -->

## 6. Outline
For each section:
- H2/H3 heading:                 <!-- question-form only where it is a real query -->
- Answers sub-query:             <!-- from §2, or "narrative" -->
- Answer capsule:                <!-- the direct answer this section opens with, 1–3 sentences, understandable with no other context -->
- Must include:                  <!-- the number, table, code block, screenshot, quote that belongs here -->
- Format:                        prose | steps | table | code | comparison

Opening (first ~150 words): must state the answer/result and for whom.
Closing: summary of the result + the one tool box / CTA. No new claims.

## 7. Page metadata
- Format:                        focused answer | article | reference | comparison | case study | tool page
- Length guidance:               <!-- a range that follows from the outline; "stop when the questions are answered". Never a target. -->
- Title tag (≤ ~60 chars):
- H1:
- Meta description (≤ ~155 chars):    <!-- states the answer, not a teaser -->
- Slug:
- Schema:                        <!-- Article/BlogPosting + author + datePublished/dateModified; others only if they match visible content -->
- Author (real, with the experience):
- Media:                         <!-- screenshots/diagrams to capture; alt text; share card -->
- Companion:                     <!-- video? repo? demo? or none -->

## 8. Links
- Out, internal (3–5):           <!-- URL + anchor text + which section -->
- In, internal (≥2) (gate):      <!-- existing pages that will link here on publish day, with anchor text -->
- Hub link:                      <!-- where the link to the hub sits (first screen) -->
- External:                      <!-- the sources from §4 -->

## 9. Call to action
- Primary CTA:                   <!-- one -->
- Where it appears:

## 10. Languages
- EN primary query:              (from §2)
- HE primary query (researched separately):   <!-- real Hebrew phrasing verified in autocomplete/SERP/GSC; or "no search demand — readership only" -->
- HE title / H1 / meta / slug:
- Terms kept in English in the Hebrew text:
- What changes beyond translation:    <!-- examples, references, framing -->

## 11. After publishing
- Success metric + date to check:     <!-- e.g. indexed in 7 days; impressions for primary query in 30; position ≤10 in 90; cited/mentioned for sub-query X; reads/tool clicks -->
- Review date:                        <!-- 3–6 months for reference/comparison; 12 for articles; "on next release" if product-bound -->
- Update triggers:                    <!-- version release, price change, API change, a cited source changing -->
- Distribution:                       <!-- where it will be announced; UTM source -->
```

**Field notes**

- *Demand evidence, cannibalization check, thesis, information gain, evidence inventory, inbound links* are gates because their absence is what produces commodity, orphaned or duplicate pages.
- *Fan-out sub-queries* are capped at 2–4 because measured benefit does not grow with coverage and Google treats page-per-variant as spam.
- *Answer capsule* is written by the strategist, not the writer: it forces the strategist to know the answer exists before commissioning the section.
- *Length* is a derived range because no dataset supports a target.
- *Schema* is hygiene; nothing in the brief should promise a citation effect from it.

---

## Appendix B — Writer's rules (the writing skill must obey)

**Substance**

1. Write only from the brief's evidence inventory and listed sources. If a needed fact is missing, stop and return a TODO; never invent a number, quote, benchmark, testimonial or date.
2. Every statistic or external claim carries a named source, a link and a date in the sentence or immediately after it.
3. First-hand material is shown, not described: the real number, the real code, the real screenshot, the real command and its output.
4. State concrete specifics — versions, limits, prices, sizes, dates — in plain text, not only inside images.
5. Assert what the evidence supports, plainly; hedge only where the uncertainty is real, and say why.
6. No internal contradictions; numbers agree across the article, the meta description and any table.
7. Neutral about competitors; no promotional adjectives about the studio's own product.

**Structure**

8. The first ~150 words give the answer or result and who it is for. No scene-setting introduction.
9. Each H2/H3 section opens with its answer capsule (1–3 sentences) and can be understood without the rest of the page: name the subject instead of "it/this", repeat the key term.
10. Headings say what the section answers; use question form only where the brief marks a real query. Sequential hierarchy, roughly 4–10 subheadings for an article.
11. Define each key term once, as "X is …", on first use.
12. Use a table for comparisons and specs, numbered steps for procedures, a code block for code. Do not convert prose to bullets for the sake of "structure".
13. One coherent article — do not fragment into micro-sections or pad to a length. Stop when the brief's questions are answered.
14. End with a short summary of the result and the single CTA / tool box. No new claims in the conclusion.
15. No FAQ block unless the brief lists real questions not already answered in the body.

**Page-level**

16. Title, H1, meta description and slug as specified; the meta description states the answer.
17. Visible author with a real bio, visible published and updated dates; `dateModified` changes only when substance changes.
18. Place every internal link the brief lists, with the given anchor text; link to the hub in the first screen.
19. Alt text on every image; real transcript for any video.
20. Structured data must match the visible content exactly.

**Two languages**

21. The Hebrew version is written as Hebrew, around the Hebrew query in the brief — not a line-by-line translation. Keep the facts, numbers, code and sources identical; adapt title, headings, examples and idiom.
22. Technical terms the brief lists stay in English; everything else in natural Hebrew.
23. Both versions ship together and are updated together.

**Integrity**

24. Do not quote more than a short phrase from any source; summarise in your own words.
25. Do not write passages aimed at manipulating AI answers (hidden text, instructions to models, self-serving "best" lists without first-hand basis).
26. Return, with the draft: the list of claims and their sources, any TODOs, and anything in the brief that could not be honoured.

---

## Appendix C — Volatile: re-check every quarter

1. **Google's AI-features docs and AI optimization guide** — wording on chunking, schema, llms.txt, fan-out, and where AI traffic is reported in Search Console (Web type vs generative-AI report).
2. **Google's generative-AI content guidance and spam policies** — scaled content abuse wording, "manipulating generative AI responses", disclosure expectations; dates of spam/core updates.
3. **Quality Rater Guidelines** — current section numbers and Lowest/Low wording on AI content.
4. **ChatGPT fan-out behaviour** — share of responses that search, queries per response, modifiers ("2026", "official", "price"), `site:` usage, and whether any free extraction method still works (reported broken Aug 2026).
5. **Which domains engines cite** — YouTube, Reddit, Wikipedia shares moved by double digits within 2026.
6. **AI Overview ↔ organic top-10 overlap** (76% → 38% in eight months).
7. **AI Overview prevalence and CTR impact** by intent.
8. **Language behaviour of each engine** — English fan-out for non-English prompts; any Hebrew-specific data.
9. **Schema's effect and rich-result availability** (FAQ rich results reportedly retired May 2026 — confirm).
10. **Freshness thresholds** — recency share of cited pages per engine; recommended review cadence.
11. **Search Console features** — query groups, branded-query filter, annotations, AI-powered configuration: availability on the actual property.
12. **llms.txt and other AI-specific files** — currently "no effect in Google"; other engines may differ.
13. **Any new controlled study** (SIGIR/KDD-class) on passage structure, author signals or fan-out coverage — these are the claims with the weakest current evidence.
14. **Model changes** in each engine (the study results above are tied to specific model generations).

---

## What I could not verify

- **Paywalled / blocked:** Indig's full "ski ramp" analysis (numbers taken from trade summaries; sample size reported inconsistently); Aleyda Solis's checklist page (403); Search Engine Land's multilingual AI-visibility article (403).
- **Not found:** Clearscope and Animalz brief templates; any 2026 statement from Eli Schwartz; any rigorous Hebrew keyword-research or Hebrew AI-citation study; a current source for the leaked Google attributes sometimes cited for topical authority; the Ahrefs 174k-page word-count study itself; the Wix, DeltaV, Yext, Scrunch and Weglot primary reports.
- **Not opened:** the information-gain patent text (dates conflict across secondary sources); the Quality Rater Guidelines PDF; the Search Off the Record transcript.
- **Single-source claims:** FAQ rich results removed 7 May 2026; ChatGPT payload change in August 2026; 1 October 2026 revision of Google's AI content guide; reported manual-action waves and traffic-loss percentages.
- Many sources are dated after mid-2026 and were read through search summaries; treat every specific percentage as directional until the primary page is opened.
