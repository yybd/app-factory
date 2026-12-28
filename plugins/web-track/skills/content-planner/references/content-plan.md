# Content plan — what to make, in which form, and who makes it

The planner decides **what** and **why**; another skill writes it. The decision ends
in a brief ([brief-template.md](brief-template.md)) or in an instruction to change an
existing page. It never ends in "publish more".

## 0. What a plan run produces — one ranked backlog, across every channel

Not a list of article ideas. **One list, in one order, of everything that could raise
the site's exposure** — fixes to pages that exist, new pages of every kind, the store
listing, video, and work on other people's sites — so that an article is weighed against
a rewritten title and a directory entry instead of being assumed. Saved as `backlog.md`
in the state directory and carried from run to run: entries are added, re-ranked, marked
done or dropped with the reason, never silently deleted.

| # | what | type | channel | evidence | prize | effort | who does it | state |
|---|---|---|---|---|---|---|---|---|

- **type** — `fix` (indexing, title, opening, internal link) · `refresh` · `product
  facts` · `landing page` (a use case, an audience, a platform) · `alternatives page` ·
  `comparison` · `reference` · `focused answer` · `article` · `case study` · `tool` ·
  `store listing` · `video` · `listing` (a directory or profile) · `community post` ·
  `outreach` (getting into someone else's list or comparison) · `cross-post`.
- **channel** — the site · the store · a video platform · a named third-party site.
- **evidence** — the row, thread, result page or competitor gap that justifies it,
  linkable. An entry with none is a hunch and is labelled as one.
- **prize** — click · citation or mention · link · conversion · a blocker removed.
- **effort** — S (under an hour) · M (half a day) · L (days), for the owner *and* the skill.
- **who** — the skill from §9, or "the owner" for anything posted, submitted or recorded.

**The order.** Rank by evidence × prize ÷ effort, inside these tiers — a lower tier
does not start while a higher one has an open S or M entry, because each tier is the
precondition of the next:

1. **Unblock** — access, indexing, sitemaps, canonicals. Nothing below can be measured
   until this holds.
2. **Fix what already earns impressions** — the title and opening of a page that is
   shown and not chosen; the page at positions 5–20; the missing internal link.
3. **Refresh** what is stale (§8).
4. **State the product's facts where engines look for them** — price, platforms,
   version and requirements on the product page in plain text; the store listing's first
   paragraph; structured data that is valid.
5. **Pages for people who are choosing** — an alternatives page, a comparison, a landing
   page for one use case or audience. Commercial intent, and the form AI answers quote
   for "what should I use" questions.
6. **A reference asset** — the page other people link to and cite.
7. **Articles and case studies** — first-hand, one per approved brief.
8. **Video** — a demo or a how-to where the result page or the answer shows video.
9. **Other people's sites** — listings and profiles, release-driven community posts,
   getting into the third-party lists AI answers already cite, cross-posts
   ([offsite.md](offsite.md)).

The tiers are a default, not a law: a competitor read that shows every result for the
main query is a video moves video up, and says why. Present the top of the backlog — the
next three to five entries — with the reasoning; the rest is the record.

## 1. First ask whether new content is the answer

Walk the action ladder in [targets.md](../../seo-measure/references/targets.md) first. New content is rung four. A
site whose pages are not indexed, whose titles are not chosen, or whose striking-distance
queries are unworked does not need another page — and since index selection is partly a
judgment of the whole site, a weak new page makes the existing ones harder to index.

## 2. Where demand is read — with no paid tool

| source | what it gives | how |
|---|---|---|
| **Search Console queries** | the only first-party demand data | impressions high, position 8–30 = striking distance; a query where the wrong page ranks = a gap or a cannibalization; question-form queries = the brief's questions |
| **Bing grounding queries** | the phrases an AI actually searched before citing or not citing the site | Bing Webmaster Tools → AI Performance |
| **Autocomplete, People Also Ask, related searches** | real phrasing and the adjacent questions | a clean browser, per language and country |
| **Forums, issue trackers, Q&A sites** | problems in the reader's own words | recurring questions with no good canonical answer are topics; a forum thread in Google's top five is a weakness signal. Research there, do not promote there |
| **Store reviews, support mail, the product's own issues** | jobs, vocabulary, objections | nobody else can write from this — the highest-gain source there is |
| **Fan-out** | the sub-questions an engine researches | ask two or three engines the head question and record the sub-questions they visibly search and the follow-ups they suggest |

There is **no reliable search-volume number without a paid tool. Do not invent one.**
Record the evidence instead: the Search Console row, the links to the threads, the
autocomplete presence.

## 3. Score the topic — publish at 6 of 10 or more

Zero to two each, with a line of reasoning per score:

1. **Demand evidence** — is there any, from §2, that can be linked or quoted?
2. **A weak result page** — forums in the top five, results years old, thin or
   off-intent pages, small sites ranking. All major brands, official docs or the vendor
   itself means not now.
3. **First-hand material exists** — measurements, code, screenshots, logs, decisions,
   dated events. **Zero here rejects the topic whatever the total**: without it the page
   is commodity content, which is what both the core updates and the citation data
   punish.
4. **Fit** — does the site's product or project belong in the piece naturally?
5. **Something is still winnable** — a click, a citation, a link, or a support question
   answered once. For a plain informational question an AI Overview takes most of the
   clicks; the honest prize may be a citation or a mention, and the brief says which.

## 4. Check the site's own inventory before approving

Sitemap and slug list, a `site:` search, and Search Console's query → pages view (more
than one URL earning impressions for the same query). The test is **same intent**, not
same words. Resolution, in order: update the existing page → merge and 301 → re-angle
one of them → only then a new URL. The brief carries the check as a gate.

## 5. Pick the form from the intent

Classify by what the result page shows, not by the wording of the query.

| intent | form | note |
|---|---|---|
| one question, a troubleshooting case, a single how-to | **focused answer page**, as long as the answer | the band that was cited most; the exact error string, cause and fix |
| stable facts people look up repeatedly (sizes, formats, limits) | **reference page**, maintained | durable, linkable; freshness is a gate. Where the site has a `reference-page` skill, that skill builds it |
| "X vs Y", "alternatives to X", "best way to…" | **comparison**, only with hands-on knowledge of both sides | honest, including against the product itself. Never a "best X" list that ranks the site's own product first |
| an argument, a post-mortem, a case study, original numbers | **article** | the length the content needs; Google's own example of non-commodity content |
| a quantity or a decision | **tool or calculator** | utility cannot be summarised away |
| facts about the product itself — price, limits, platforms, versions | **the product page and a changelog**, in plain text | engines search the brand's own site for exactly these |
| "alternative to X", "X for <platform>" — the reader knows a product and wants another | **alternatives page** — what X does, where this product differs, who should stay with X | honest about X or it is not believed; one page per genuinely known X, never one per keyword variant |
| "<product type> for <audience or use case>" | **landing page** for that one use case — the job, the proof, the price, one action | only where the product really serves it differently; a page that swaps the audience's name into the same copy is a doorway page |
| an idea the product is built on, a way of working | **concept page** — the idea explained once, well, and linked from everywhere it is used | the page articles and product pages point to instead of re-explaining; a natural hub |
| an open-source project | **README and docs** first | GitHub is the page that ranks and gets fetched — [agents.md](../../web-seo/references/agents.md) |
| how-to and demos | **a video**, with a real transcript and a link to the page | YouTube leads Google's AI surfaces; it matters far less in ChatGPT. The planner writes a **video brief** (below); production goes to the owner's video pipeline where there is one |

**The video brief** — when the backlog calls for one — is short, and it is written so a
video pipeline can take it as input: the question it answers
and the evidence that people ask it; a title phrased as that question; the answer in two
sentences for the top of the description; the three to six steps or points as chapters;
what must be shown on screen (the real product, the real result); the brand and product
name to be **spoken**, since transcripts are what gets read; the page it links to and
the page that embeds it; the footage that exists (screen recordings, the product's
demo clips) and what must be recorded. Corrected captions and a transcript on the page
are part of the job, not an extra. Save it beside the article briefs as
`briefs/<date>-<slug>-video.md`.

**Where the video is made.** If the descriptor names a video pipeline (`video_pipeline`:
the repo and its entry skill), hand the brief to it — in a session that stands in that
repo, because a repo's own skills load only there. Say so in the report with the path to
the brief, rather than doing the production badly from here. Without one, the brief goes
to the owner.

**Not worth making:** a "what is X" definition with no angle of its own, a generic tips
list, anything whose only source is other search results.

## 6. Clusters — as architecture, not as a number

A cluster is one hub plus as many spokes as there are **distinct intents the site can
answer with first-hand material** — typically four to eight — and it is finished when
the next spoke would be commodity content. No study shows clusters cause rankings; they
are sound structure, and focused spokes are cited more than one very long guide.

- The hub links to every spoke from the relevant section, with descriptive anchors.
- Every spoke links to the hub on its first screen and to one to three siblings where
  the reader's next question lives.
- **Every new page ships with at least two inbound links from existing pages**, named in
  the brief. An orphan is the commonest failure.
- Product and project pages are part of the cluster, in both directions.
- Each language is its own graph; the only cross-language links are `hreflang` and a
  visible language switch.

## 7. More than one language

- **Research the query in each language; never translate a keyword.** A literal
  translation rarely shares intent, volume or competition. The second-language title and
  `h1` follow that language's real query even when that changes the framing.
- Body copy may be adapted from the first language; facts, numbers, code and sources
  stay identical.
- Where a language has no search demand for the topic, the page can still exist — its
  success metric is then readership, and the brief says so.
- A reviewed translation in two or three languages is nowhere near "scaled"; an
  unreviewed bulk one is.
- For a non-English language, see what is and is not known in
  [knowledge.md](../../seo-measure/references/knowledge.md) §7, and **test each query live**: autocomplete and the
  result page with that country and language set, and Search Console filtered to that
  language's path.

## 8. Refresh before writing new

Refreshed old pages dominate what AI engines cite. At each review, per URL:

1. Facts wrong or the product changed → **update now**, and change the visible date and
   `dateModified`.
2. Impressions falling three periods running, still the right page → **refresh
   surgically**: new numbers, dead links, a section for a new sub-question. Leave the
   sections that work.
3. Two pages share an intent → **merge** into the stronger URL, 301 the other.
4. Thin, no impressions, no links, nothing unique, no reader needs it → remove or
   noindex. Rare on a small site; **age alone is never a reason**.
5. Evergreen and accurate → leave it; verify once a year.

Default review dates: reference, comparison and price-bearing pages every three to six
months; articles at twelve; anything a release touches, on release day. **Never bump a
date without changing substance.**

## 9. Who does the work

The planner routes; it does not write prose and does not build pages.

| the decision | goes to |
|---|---|
| a new article, or a rewrite of one | **`article-writer`**, with an approved brief |
| the wording of a title, opening or page already written | `writing-style` (writing-track) |
| a new page's structure and sections | `page-builder` (web-track) |
| a reference page | the site's own `reference-page` skill where it has one, else `page-builder` with the brief |
| an app's page or product site | `page-copy` (writing-track) for the words, written into the hub; then the site's own page skill where it has one (for example `add-app-to-site`) builds from them |
| a new language for an existing page | the site's own translation skill where it has one |
| the store listing's long description | `store-metadata-writer` (shared-track) — for an app it is the page AI answers quote most |
| an alternatives, comparison, landing or concept page | `page-builder` for the structure, from a brief; **`article-writer` for the words** (its §2a); then the site's own page skill or `frontend-design` (design-track) to build it |
| a video | a video brief from this skill → a **video production pipeline** where the owner has one (a separate repo of video skills runs in its own session: say which, and hand it the brief); the owner records or supplies the footage |
| a directory listing, a profile, a note to a list's author | drafted here into the off-site board; submitted or sent by the owner |
| announcing a published piece | `announce` (announce-track), after the original is indexed |
| indexing, markup, sitemap, the reading itself | `web-seo` |

Where a named skill is not loaded in the session, say which track carries it rather than
doing its job badly.

## 10. The safeguards — these make AI-assisted content legitimate

1. **No brief without first-hand evidence.** An empty evidence inventory rejects the topic.
2. **Every factual claim is traceable** — to a dated source or to the site owner's own
   data. Unverifiable means removed or marked TODO, never invented.
3. **No fabricated quotes, testimonials, numbers or benchmarks. Ever.**
4. **One piece per approved brief.** No bulk generation, no page per keyword variant.
5. **The owner reads and approves before it is published**, and the named author is a
   person who has the experience.
6. **A translation is reviewed by someone fluent**, not shipped raw.
7. **Metadata is reviewed like body copy.**
8. **The pace follows the evidence available, not a calendar.**
