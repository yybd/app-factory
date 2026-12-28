# Research — the reports the method was distilled from

One folder per research round, named by its month. Each report carries its sources,
their dates, a grade for the evidence behind every claim, the contradictions it could
not resolve, and what its author could not verify. The distilled version is
[knowledge.md](../../../plugins/web-track/skills/seo-measure/references/knowledge.md),
which ships with the `seo-measure` skill (until 0.28.0, `seo-strategist`); these are the record of **why a rule was written**, and they are kept after a
newer round replaces their conclusions.

Read a report when a rule in `knowledge.md` is questioned, when a brief needs the source
behind a claim, or when a re-check has to start from where the last one stopped. Do not
read them all on every run.

## Why this is here and not inside the skill

The reports cite their sources by URL — several hundred of them, on dozens of
third-party domains — and a shipped plugin may name only vendor documentation
(`factory/tests/test_portability.py`). So the skill ships the distilled
`knowledge.md`, which names no source by URL beyond the ones in `volatile.json`, and the
evidence stays here.

## Where the skills live, and how to move them

`seo-measure`, `content-planner` and `article-writer` are in `web-track` because that is where they need
to **load** — in a site's repo, beside `web-seo`, whose audit the reading starts
from and whose descriptor both read. A repository of their own was considered and put
off: it would make `web-seo`, `writing-style` and `announce` dependencies across two
marketplaces with separate versions.

They were written so that the move stays cheap. Neither assumes an app, a studio or a
hub; everything about a particular site comes from its own descriptor; and the only
things they name outside their own folders are sibling skills, by name. Extracting them
is moving `plugins/web-track/skills/seo-measure`, `content-planner`, `article-writer` and `web-seo`,
this folder, and the descriptor reference — and deciding then whether `writing-style` comes
along or is named as optional.

## 2026-11

Six parallel research passes on 2026-11-15, one question each.

| report | question |
|---|---|
| [1-ai-search-citations.md](2026-11/1-ai-search-citations.md) | How AI answer engines pick and cite sources — index by engine, fan-out, what correlates with citation, crawlers, myths |
| [2-google-seo-state.md](2026-11/2-google-seo-state.md) | Classic Google and Bing search in 2026 — updates, policies, indexing for small sites, what was retired |
| [3-content-strategy-brief.md](2026-11/3-content-strategy-brief.md) | Choosing topics without paid tools, information gain, the brief, passage-level writing rules, two languages, refresh |
| [4-measurement-targets.md](2026-11/4-measurement-targets.md) | What the APIs expose, measuring AI visibility cheaply, which KPIs mean something, setting targets, noise |
| [5-offsite-authority.md](2026-11/5-offsite-authority.md) | Mentions and links, entity building, what is against policy, store listings as citation sources |
| [6-agentic-web.md](2026-11/6-agentic-web.md) | Browsing and coding agents — access, Markdown delivery, the state of each "agent standard" |

**How to read them.** Each was written for a small, low-authority site in two languages
with no budget, so the recommendations are sized to that. Almost every "AI citation"
number comes from a company that sells the tool measuring it, is a correlation, and
covers one engine in one quarter: take directions from them, never multipliers.
