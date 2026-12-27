# The brief — what the strategist hands to the writer

One brief, one piece. The strategist fills **every** field; `article-writer` refuses a
brief whose **(gate)** fields are empty, and the owner approves it before anything is
written. Saved as `briefs/<YYYY-MM-DD>-<slug>.md` in the site's state directory.

Why these fields and not the older templates': two are new and the data justifies them —
an **evidence inventory** (a brief with none produces commodity content) and a **review
plan** (freshness is a gate for AI engines). Two are deliberately absent — a word-count
target and a keyword-density list — because no dataset supports either.

```markdown
# Brief: <working title>

- Brief: <YYYY-MM-DD>-<slug>
- Site / property:
- Status: draft | approved | written | published | due-for-review | rejected
- Approved by the owner on:

## 1. Why this, why now
- Goal:                         <!-- what the piece should cause: the site's conversion for X, awareness of Y, links to Z -->
- Target it serves:             <!-- which target or missed state in the state directory led here -->
- Demand evidence (gate):       <!-- concrete and linkable: the Search Console row (query, impressions, position); the forum threads; autocomplete; store reviews. No invented volumes -->
- The result page today:        <!-- who ranks, how old, forums present? an AI Overview present? -->
- Realistic prize:              click | citation or mention | link | a support question answered once
- Topic score:                  <!-- the five scores from content-plan.md §3, one line each -->

## 2. Query map
- Primary query (one):          <!-- exact wording, as searched -->
- Intent:                       informational | troubleshooting | reference | comparison | transactional
- Sub-questions this piece answers (2–4):   <!-- and where each came from -->
- Sub-questions left out:       <!-- and which existing or planned page owns each -->
- Inventory check (gate):       <!-- existing URLs on this topic; decision: new page | update <url> | merge into <url>; why this is not a duplicate -->
- Cluster:                      <!-- hub URL; this page is hub | spoke -->

## 3. Reader
- Who:                          <!-- role, level, what they already know -->
- What just happened:           <!-- the trigger that made them search -->
- After reading they can:

## 4. Angle
- Thesis, one sentence (gate):  <!-- a claim someone could disagree with, or a result -->
- What this adds (gate):        <!-- what the page says or shows that today's top results and an AI answer do not -->
- Evidence inventory (gate):    <!-- first-hand material that exists TODAY, each with where it lives: measurements, code, screenshots, logs, configs, decisions, dated events -->
- Evidence still to produce:    <!-- what must be measured or captured before writing, and by whom -->
- Sources to cite:              <!-- URL + date + what each supports; primary sources first -->
- Claims that must NOT be made: <!-- numbers we cannot back, comparisons we did not run, anything about a competitor we did not verify -->

## 5. Vocabulary
- Names that must appear exactly:   <!-- products, versions, standards, APIs, formats, people, organisations -->
- Terms to define on first use:
- The reader's own words:           <!-- phrasing lifted from the threads, reviews and queries -->

## 6. Outline
Opening (the first ~150 words): states the answer or result, and for whom.

For each section:
- Heading:                      <!-- question-form only where it is a real query -->
- Answers:                      <!-- a sub-question from §2, or "narrative" -->
- Opening answer:               <!-- the 1–3 sentences the section starts with, understandable with no other context. Written by the strategist: it proves the answer exists before the section is commissioned -->
- Must include:                 <!-- the number, table, code block, screenshot or quote that belongs here -->
- Form:                         prose | steps | table | code | comparison

Closing: the result in two sentences, and the one call to action. No new claims.

## 7. The page
- Form:                         focused answer | article | reference | comparison | alternatives page | landing page | concept page | case study
- Length:                       <!-- a range that follows from the outline. "Stop when the questions are answered." Never a target -->
- Title:                        <!-- the subject stated fully, the distinctive word first -->
- H1:
- Opening statement (~200 characters after the H1):   <!-- what the page is and the answer it gives. Often the whole of what an AI engine sees -->
- Meta description:             <!-- states the answer, not a teaser -->
- Slug:
- Structured data:              <!-- Article or BlogPosting with author and dates; others only where they match visible content -->
- Author:                       <!-- a real person who has the experience -->
- Media:                        <!-- screenshots or diagrams to capture, their alt text, the share card -->
- Companion:                    <!-- a video, a repo, a demo — or none -->

## 8. Links
- Out, internal (3–5):          <!-- URL + anchor text + which section -->
- In, internal (≥2) (gate):     <!-- existing pages that will link here on the day it is published, with anchor text -->
- Hub link:                     <!-- where on the first screen -->
- External:                     <!-- the sources from §4 -->

## 9. Call to action
- The one action:               <!-- the site's conversion, or the tool or project the piece is about -->
- Where it appears:

## 10. Languages
For each language the piece ships in:
- Primary query in this language (researched separately):   <!-- verified in autocomplete, the result page, or Search Console — or "no search demand: readership only" -->
- Title / H1 / meta / slug:
- Terms kept in the original script:
- What changes beyond translation:   <!-- examples, references, framing -->

## 11. After it is published
- Success metric, and the date to read it:   <!-- indexed within 7 days; impressions for the primary query within 30; position ≤ 10 within 90; cited or mentioned for sub-question X; reads and conversions -->
- Review date:                  <!-- 3–6 months for reference and comparison; 12 for an article; "next release" when product-bound -->
- What forces an update sooner: <!-- a version, a price change, an API change, a cited source changing -->
- Distribution:                 <!-- where it is announced, and the utm_source for each -->
```

## Notes on the gates

- **Demand evidence, inventory check, thesis, what-this-adds, evidence inventory, inbound
  links** are gates because their absence is exactly what produces a commodity page, a
  duplicate, or an orphan.
- **Sub-questions are capped at two to four.** The measured benefit does not grow with
  coverage, and a page per variant is spam.
- **Length is a derived range**, never a target.
- **Structured data is hygiene.** Nothing in a brief promises a citation from it.
- **A brief may conclude "do not write this".** That is a result, and it is recorded as
  one — `Status: rejected`, with the reason — so the same topic is not re-argued next
  quarter.
