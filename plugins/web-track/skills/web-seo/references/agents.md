# Agents — being readable and usable by software that acts

Distinct from being cited in an answer: this is about a browsing agent operating the
page, and a coding agent choosing and using a tool. As of 2026-11 almost every "standard
for agents" is a draft, a preview or one vendor's proposal. What is proven is plain:
static semantic HTML, an open `robots.txt`, a sitemap, feeds, and Markdown that is cheap
to fetch.

## Do now — cheap and proven

1. **The edge audit, scripted and repeated.** `../scripts/access_check.py` fetches the live
   `robots.txt` and compares it with the repo's file, then requests key pages as each AI
   user agent and as a plain client, and flags a refusal, a challenge header, or a
   `noindex`/`nosnippet` that the repo did not write. Run it at setup, in every periodic
   review, and after any DNS, CDN or hosting change. A user-agent test only catches
   user-agent rules; IP-reputation and verified-bot rules show only in the CDN's or
   host's own bot log, so read that too where there is one.
2. **`robots.txt` short and permissive**: `User-agent: *`, `Allow: /`, the `Sitemap:`
   line. Naming the bots is documentation; it changes nothing they are already allowed.
3. **Semantic, accessible, static HTML — as an agent requirement, not only an
   accessibility one.** Browsing agents read the DOM, the accessibility tree and
   screenshots. Named controls, labelled form fields, landmarks, real buttons and links,
   content and commands present in the initial response, no layout shift, no consent
   wall or challenge in front of content. Native HTML first; ARIA only where native
   semantics fall short. Never ARIA "for SEO".
4. **A sitemap that is complete and current, and a feed** (Atom or RSS) for anything
   published in sequence, both linked from `<head>`.
5. **For an app:** one crawlable page per app that states what it is, for whom, the
   platforms, the price and what makes it different, in plain text and consistent with
   the store listing's long description.

## Worth doing where coding agents are the readers

A blog for developers, documentation, an open-source project page.

- **A Markdown twin per page, served on `Accept: text/markdown`.** Two of the main
  coding agents send that header. A static site can do it without any paid CDN feature:
  bake `<page>.md` at build time, add a header-conditioned rewrite at the host, answer
  with `Content-Type: text/markdown; charset=utf-8` and `Vary: Accept`, and add
  `<link rel="alternate" type="text/markdown">`. Verify both variants from outside,
  through whatever CDN sits in front — one layer must not cache one variant for both.
  **This is a build change: propose it, and let the site's owner decide.**
- **A generated `llms.txt`**, made from the same source as the sitemap and never edited
  by hand, listing the project pages and articles and pointing at the Markdown twins. It
  does nothing for search or answer citations ([knowledge.md](../../seo-measure/references/knowledge.md) §6); its
  readers are coding agents and documentation indexers.

## For an open-source tool — how a coding agent finds and picks it

Two channels. *Training memory* changes only by the tool existing in real, recent public
code — slow, compounding, not controllable in a quarter. *Live retrieval* — the agent
searches, then fetches the repository and the docs — is controllable now.

- **The README is the landing page.** First screen: one sentence on what it is and for
  whom, the exact install command, a minimal working example, requirements and versions,
  and what it does **not** do. Commands in fenced blocks with a language tag.
- **The same, current commands on the README, the project page and the registry.**
  Agents pin versions; a stale command is the likeliest failure.
- **Registry and repository metadata filled in**: description, keywords, repository,
  homepage, licence, topics, releases.
- **Where the tool is itself a skill, a plugin or an MCP server**, publish it where the
  installers look, and write its description as "use when…" — that field is the
  retrieval surface.
- **Show the hard part.** An agent builds its own version in thirty seconds unless the
  README shows what that version would get wrong: the edge cases handled, the rules
  encoded.

## Prepare, do not build

WebMCP (browser origin trial, moving API, one consumer) · discovery files for agent
skills · the IETF's AI-preference signals · app-store assistants and in-assistant app
directories. Each is in [volatile.json](../../seo-measure/references/volatile.json) with what would make it worth
acting on.

## Ignore for now

Agent cards and catalogues with no agent behind them, natural-language-web endpoints,
`agents.json`, agentic-commerce and pay-per-crawl protocols for a site that sells through
a store, licensing signals (they restrict; the goal here is the opposite), action markup
"for agents", publishing bot-auth keys, and **any readiness score as a goal** — a content
site legitimately fails the checks for OAuth, MCP and commerce.
