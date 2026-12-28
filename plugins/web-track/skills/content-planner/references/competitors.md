# The competitor read — who is already there, and what they have that we do not

A site is never judged alone: every query has a result page, and every answer has
sources. This run finds out who occupies both for the things the site wants to be found
for, and turns the difference into entries in the backlog
([content-plan.md](content-plan.md) §0). It needs no paid tool. With one, it gains real
search volumes and competitors' link profiles ([tools.md](../../seo-measure/references/tools.md), items 2 and 3) —
say so when a decision in this run would have been different with them.

Run it at setup, when a product is added, and once or twice a year after that. Save the
result as `competitors/<product-or-site>.md` in the state directory.

## 1. Name the query set — eight to fifteen per product

Not keywords: the things a person would type or ask when the product is the answer.

- **What it is** — the job, in the reader's words ("split a PDF on a Mac").
- **The problem** — what they were trying to do when they got stuck.
- **Alternatives** — "alternative to <known product>", "<known product> for <platform>".
- **Comparisons** — "<A> vs <B>", where the product belongs in the comparison.
- **The name** — the product's own name, and its name with "review", "price", "download".

Sources, in order: Search Console's named queries for the site (including the ones where
it ranks badly); Bing's grounding queries; autocomplete; the product's own facts
(`product_facts`); the store listing's category. Mark each query's source. **Do not
invent a volume**; where a paid data source was used, record the number and its source.

## 2. Read the result page for each — in a clean browser

For every query, per language the site ships: the top ten organic results, whether an AI
Overview appears and which sources it cites, and the "people also ask" questions. Record
per result: the domain, the URL, and what **kind** of page it is —

`vendor product page · store listing · comparison or "best of" list · forum thread ·
documentation · video · news · reference`

The kinds are the finding. A page of forum threads is an unanswered question. A page of
"best of" lists means the route in is to be *on* those lists
([offsite.md](offsite.md), rung 9), not to outrank them. A page of vendor product pages
means a product page of our own, properly built, is the right form. A page of videos
means the answer is expected as a video.

Where the session cannot load a result page (a consent wall, a bot check), ask the owner
for a screenshot or use the search tool's results and say which was used — never fill
the row from memory.

## 3. Who are the real competitors

Count the domains across the whole query set. The **search competitors** are the three
to six that appear most — often not the companies the owner thinks of as rivals. Keep
them apart from **product competitors** (who sells the alternative) and from **surfaces**
(stores, forums, video, aggregators): a surface is somewhere to be present, not someone
to beat.

## 4. Compare the pages that win — facts first

For the two or three queries that matter most, put our page beside the pages ranking
above it:

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/content-planner/scripts/page_facts.py <our page> <their page> <their page>
```

It reports, from the served HTML: title, `h1`, the text that follows it, word count,
headings, whether the page carries a table, code, a video or a price, its dates, its
structured-data types, its links — and the sections they name that ours does not.

Then read the pages themselves and answer five questions, each with the evidence:

1. **Does their opening answer the query, and does ours?**
2. **What do they show that we only assert** — numbers, screenshots, a demo, a
   comparison table, a price?
3. **What question do they answer that we do not?** (their headings, "people also ask")
4. **How fresh is it** — and is ours older?
5. **What do we have that they cannot** — first-hand data, the product itself, a real
   measurement? This is the only durable advantage, and the brief is built on it.

**Never copy.** A competitor's structure tells you which questions the reader has; the
answers come from the site owner's own material. A page assembled from what the top
results say is the commodity content both search and AI answers discount.

## 5. Where the answers come from

For the same queries, ask the answer engines (the prompt panel in
[targets.md](../../seo-measure/references/targets.md) is the place to keep them) and record which domains are cited.
Three lists come out:

- **third-party pages that are cited and could include us** — a comparison, a list, a
  directory entry → off-site work, with the page and its author named;
- **competitors' own pages that are cited** → what they state plainly that we do not;
- **surfaces** — a store listing, a video, a repository → be there, and be quotable there.

## 6. What it produces

`competitors/<name>.md`, in this shape, and nothing longer:

```markdown
# <product or site> — competitor read, <date>

## Queries (n), with the source of each
## Who is there — search competitors · product competitors · surfaces
## The result pages — one row per query: kinds of page, AI Overview y/n and its sources, our position
## The gaps — each one a fact: "<their page> has <x>; ours does not", with the URL
## What we have that they do not
## Into the backlog — the entries this read adds, each with its evidence
```

Every gap either becomes a backlog entry or is written down as *not worth closing*, with
the reason. A competitor read that ends in "they are bigger" has not been done.

## Limits to state in the report

- A result page seen from one place, on one day, logged out, is a sample — positions
  move and are personalised.
- Without a link index there is no view of *why* a competitor outranks on authority;
  say that the comparison is of pages, not of domains.
- Volumes are unknown unless a paid source was used.
