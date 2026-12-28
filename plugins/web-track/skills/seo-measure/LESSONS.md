# seo-measure and content-planner — what running the method taught

**What belongs here, and what does not.** `SKILL.md` is the method and
`references/knowledge.md` is the state of the evidence. This file is what was **learned
by running the skill or re-checking a fact** — each entry dated, each saying what was
expected and what happened. A lesson that changes a threshold also changes
`calibration.json`, with the same date in both.

**Data or lesson?** An outcome about one site (*"the comparison page reached position 6
in nine weeks"*) is data: it stays in that site's state directory. An outcome that would
change how **every** site is judged (*"the 56-day lag for non-branded impressions is too
short for a site under 100 impressions"*) is a lesson, and goes here.

---

## 2026-11-15 — On a small site, most impressions are on queries Google will not name

*Expected:* the exposure target — non-branded impressions — computed for every site from
Search Console's query rows and a brand pattern, as the research described.
*Happened,* on the first baseline (ten sites, 28 days to 2026-11-12): the named rows
covered 0–40% of each site's impressions. One site had 311 impressions, of which 89 were
on named branded queries, 5 on named non-branded ones, and 217 on queries withheld for
privacy; the largest had 486, with 352 withheld. The research had put the withheld share
at "about 46% of clicks, more on small sites" — on sites this small it is the majority,
so "non-branded impressions: 5" was a count of five rows, not a measure of anything.
*So:* `calibration.json` gained `brand_split.min_named_share` (0.5); under it,
`seo_state.py propose` sets the target on total impressions and says why. Targets.md
says the same. The brand pattern also needs word boundaries — a loose one counted
an unrelated phrase that begins with the brand's letters as the brand.
*Cost of forgetting:* a target set on a number that is mostly noise, and a "growth" that
is only Google naming a few more queries.

## 2026-11-15 — The research found three things nobody has measured

*Expected:* six research passes over the 2025–2026 literature would give numbers for
this skill's actual subject — a small site, in two languages, owned by one person.
*Happened:* none of them did. Not one measured study of **Hebrew** in AI answers or of
Hebrew keyword demand; every brand-mention and citation correlation was sampled on
**established brands**; and no rigorous source exists for the **growth a low-authority
site** can expect — the 10–20% a month in circulation is convention.
*So:* `calibration.json` starts on conventions and says so; `knowledge.md` §7 names the
three gaps; and readings recorded with this skill are the only data on any of them.
*Cost of forgetting:* quoting a vendor's multiplier at a site it was never measured on,
and calling a target missed that was only ever a guess.

## 2026-11-15 — Most of what is sold as "AI optimisation" failed its own tests

*Expected:* an AI-era checklist distinct from classic SEO — `llms.txt`, special schema,
chunked pages. *Happened:* each has an official denial, a null controlled result, or
both: 97% of `llms.txt` files were never requested; the one matched-control schema study
found no uplift; Google lists chunking as unnecessary and a page per fan-out query as
spam. What measurably matters is access, being in each index, ranking for the fan-out
query, and an opening that states the answer with real evidence.
*So:* `knowledge.md` §6 is a table of things not to spend time on, each tied to an item
in `volatile.json` — because "does nothing today" is exactly the kind of fact that
changes when one engine announces support.
*Cost of forgetting:* a quarter spent shipping files nothing reads.

## 2026-11-15 — The percentages disagree; only directions are safe

*Expected:* citation studies would converge. *Happened:* the overlap between AI
Overviews and Google's top ten is 76%, 38% or 17% depending on the study and the month;
fan-out coverage is "+161%" in vendor posts and +4.6 points, then negative, in the one
dataset that could be read. Almost every study is published by a company selling the
tool that measures it.
*So:* `knowledge.md` grades every rule by the kind of evidence behind it and never
carries a multiplier into a brief or a target.
