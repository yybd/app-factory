# 6 — The agentic web: making a small static site usable and discoverable by AI agents

Research date: 2026-11-15. Scope: autonomous agents (browsing agents, coding agents, assistant-driven app discovery) — not classic search and not AI answer citations. Target: plain HTML/CSS/JS sites on Vercel, one domain behind Cloudflare; app product pages, open-source project pages, a blog.

**Evidence labels.** `[spec]` = normative text or standards-body tracker · `[official]` = vendor's own docs/blog · `[observed]` = measurement or log study (vendor bias noted) · `[opinion]` = commentary. "Fetched" means I opened the page itself; "via search" means I only saw a search-engine summary of it and the claim needs a direct check before it is written into a rule.

**How to read this.** Almost every "agent standard" below is a draft, a preview or a vendor proposal. The proven part is small and boring: fast static HTML, semantic markup, real accessible names, no edge blocking, a correct robots.txt, a sitemap, feeds, and Markdown that is cheap to fetch. Everything else is positioning.

---

## 1. How browsing agents read and operate a page

### 1.1 What they perceive

| Claim | Source | Strength |
|---|---|---|
| Google states browser agents work by "analyzing visual renderings (like screenshots), inspecting the DOM structure, and interpreting the accessibility tree", and recommends semantic HTML "when possible". | Google Search Central, AI optimization guide, https://developers.google.com/search/docs/fundamentals/ai-optimization-guide (published ~2026-05-15, fetched; page shows no date) | official |
| OpenAI: "Making your website more accessible helps ChatGPT Agent in Atlas understand it better"; Atlas uses ARIA roles/labels/states to interpret structure and interactive elements; follow WAI-ARIA best practice on buttons, menus, forms. | OpenAI Publishers and Developers FAQ, https://help.openai.com/en/articles/12627856-publishers-and-developers-faq (via search; several cached versions) | official |
| Lighthouse 13.3 (May 2026) added an "Agentic Browsing" category: accessibility tree well-formed, CLS, llms.txt recommendations, WebMCP validation. Marked "under development". `example.com` scores 2/2 — you do not fail for lacking AI features. Not yet in PageSpeed Insights/DevTools at time of the write-up. | DebugBear, https://www.debugbear.com/blog/lighthouse-agentic-browsing (fetched) | observed (third-party reading of an official tool) |
| Chrome's own agent tooling ("Chrome DevTools for agents") exposes console, network and **accessibility trees** to coding agents. | https://developer.chrome.com/blog/chrome-at-io26 (2026-05-19, fetched) | official |
| General taxonomy: vision-first (screenshot), DOM/a11y-first (text), hybrid. Canvas/WebGL content is invisible to the tree. | https://www.notte.cc/glossary/ai-browser-agents/how-does-a-browser-agent-perceive-a-page-vision-vs-dom and similar (via search) | opinion |

**Contradiction to flag.** Secondary SEO coverage disagrees on how much OpenAI's agent relies on the tree versus screenshots (one Search Engine Journal piece says the Computer-Using Agent is primarily screenshot-driven; another says hybrid). OpenAI's own FAQ says ARIA matters for Atlas. I found no primary documentation of the perception pipeline for Claude in Chrome, Perplexity Comet, or Copilot. Treat "all three channels, in varying mix" as the working model — which is what Google's guide says.

**Second contradiction.** Accessibility practitioners (Adrian Roselli, "OpenAI, ARIA, and SEO: Making the Web Worse", 2025-10, https://adrianroselli.com/2025/10/openai-aria-and-seo-making-the-web-worse.html) warn that "add ARIA for agents" produces ARIA spam that harms real users. The rule for a skill: **native HTML first; ARIA only where native semantics cannot express it; never add ARIA as an SEO lever.** `[opinion, but expert and consistent with WAI-ARIA's own first rule]`

### 1.2 Page-building practices that help (all cheap on a static site)

- One `<h1>`, ordered headings, landmarks (`header`/`nav`/`main`/`footer`), real `<a href>` and `<button>`; never `div` + click handler.
- Every interactive element has an accessible name (icon-only buttons need a label; images need `alt`). An unnamed control appears in the tree but the agent cannot tell what it does.
- Forms: `<label for>`, `autocomplete`, `type`, visible error text; no placeholder-as-label.
- Content in the initial HTML response. No JS-gated copy, prices, download links or install commands. (The site's baked-HTML architecture already satisfies this.)
- Stable layout: low CLS is now literally an agent audit in Lighthouse — an element that moves between screenshot and click is a missed click.
- Stable, human-meaningful link text and `id`s; do not rotate class names or hide the primary action behind hover-only UI.
- Same content for every client — no user-agent cloaking. Serving Markdown on `Accept: text/markdown` is content negotiation of the *same* content, not cloaking; serving different facts is.
- Install/copy blocks as real text in `<pre><code>`, not images; a typing animation must not be the only place the text exists (the fully typed string should be in the DOM/`aria-label`).

### 1.3 What blocks them

- **Edge bot protection** (Cloudflare bot fight / AI blocks / WAF managed challenges, Turnstile) — returns 403 or an interstitial with `cf-mitigated: challenge`; invisible in origin logs. `[observed, many community reports via search]`
- **CAPTCHAs** — agents are generally designed not to solve them.
- **Consent walls and modals** that trap focus or hide content until accepted.
- **Login gates**, infinite scroll without links, content inside canvas, PDFs as the only copy.
- Cloud-browser agents (ChatGPT agent / "ChatGPT Work's cloud browser") identify with RFC 9421 signatures, `Signature-Agent: "https://chatgpt.com"`; Cloudflare, Akamai, HUMAN and Vercel verify these automatically. Local in-browser agents (Atlas, Claude in Chrome, Gemini in Chrome, Comet) ride the user's own browser session and look like the user. Source: https://help.openai.com/en/articles/11845367 (via search) `[official]`.

**Act now?** Yes — these are the same practices as accessibility and performance, and they are the only agent-readiness measures with support from Google, OpenAI and Chrome tooling simultaneously.

---

## 2. Machine-readable content delivery

### 2.1 Markdown via content negotiation — the strongest new signal of 2026

| Claim | Source | Strength |
|---|---|---|
| Cloudflare launched "Markdown for Agents" 2026-02-12: client sends `Accept: text/markdown`, edge converts HTML to Markdown; response adds `Vary: Accept`, `x-markdown-tokens`, and a `Content-Signal` header (default `ai-train=yes, search=yes, ai-input=yes` unless origin sets one). | https://developers.cloudflare.com/fundamentals/reference/markdown-for-agents/ (fetched); https://blog.cloudflare.com/markdown-for-agents/ | official |
| **Plans: Pro, Business, Enterprise, SSL for SaaS — Free is not listed.** 6 MiB HTML limit (an earlier doc revision said 2 MB). | same doc (fetched) | official |
| Which agents actually send the header (Feb 2026, one request each): **Claude Code, Cursor, OpenCode — yes. Codex, Gemini CLI, GitHub Copilot, Windsurf — no.** 3 of 7. | Checkly, https://www.checklyhq.com/blog/state-of-ai-agent-content-negotation/ (fetched) | observed (tiny sample, versions date quickly) |
| Vercel serves its own docs/blog/changelog as Markdown on the same header and publishes a how-to. | https://vercel.com/blog/making-agent-friendly-pages-with-content-negotiation ; https://vercel.com/kb/guide/how-to-serve-documentation-for-agents (via search) | official |
| Only 3.9% of scanned sites pass Markdown negotiation. | Cloudflare, https://blog.cloudflare.com/agent-readiness/ (2026-04-17, fetched) | observed (vendor) |
| Google Search does not use Markdown/"AI text files". | Google AI optimization guide (fetched) | official |

**How a static Vercel site does it without Cloudflare Pro:** bake a `.md` twin per page at build time, then a `vercel.json` rewrite with a `has` header condition on `accept` matching `text/markdown` → the twin, plus `Content-Type: text/markdown; charset=utf-8` and `Vary: Accept` headers. Real-world precedent: a VitePress docs site did exactly this with a `vercel.json` rewrite before moving to middleware (via search). Pitfalls: (a) naive substring matching ignores q-values — acceptable for a static site, but do not serve Markdown to `*/*`; (b) a CDN in front must not cache one variant for both — with Cloudflare proxying, HTML is not cached by default, but verify with two `curl` calls; (c) if Cloudflare's converter is also on, decide which layer owns the conversion.

**Verdict:** shipping, used by the two coding agents that matter most for a developer audience. **Do it for blog and open-source pages** (where coding agents are the readers); app marketing pages are lower priority. Cost on this stack: one bake step and one rewrite rule.

### 2.2 `.md` twins and `<link rel="alternate" type="text/markdown">`

No standard body has blessed the link relation for this use; it is harmless, valid HTML, and gives a non-negotiating agent a path to the twin. `[opinion]` Cheap companion to 2.1 — include it, expect little.

### 2.3 llms.txt / llms-full.txt

| Claim | Source | Strength |
|---|---|---|
| 97% of llms.txt files received zero requests in May 2026 across 137,210 domains; actual readers are mostly agentic coding/doc tools, not answer engines. | Ahrefs, https://ahrefs.com/blog/llmstxt-study/ (June 2026, via search) | observed (large log sample; vendor customers skew technical) |
| ~0.1% of AI bot hits targeted llms.txt (84 of 62,100). | OtterlyAI, cited by secondary sources (via search) | observed, weak |
| Google: "You don't need to create new machine readable files, AI text files, markup, or Markdown to appear in Google Search … Google Search itself doesn't use them. … It's completely fine if you decide to create and maintain LLMS.txt files." | Google AI optimization guide (fetched) | official |
| Chrome Lighthouse nevertheless audits llms.txt (H1 present, not too short, contains links). | DebugBear (fetched) | observed |
| Cloudflare's Agent Readiness score does **not** check llms.txt by default; it checks Markdown negotiation instead. Cloudflare uses llms.txt heavily in its own docs. | https://blog.cloudflare.com/agent-readiness/ (fetched) | official |
| Context7 accepts an `llms.txt` / `llms-full.txt` URL as a library source. | https://context7.com/docs/adding-libraries (via search) | official |

**Contradiction:** Google Search says "ignore", Chrome's Lighthouse says "audit it", Ahrefs says "nobody reads it", doc-tool vendors say "we ingest it". They are all correct about different consumers. **Verdict:** generate it from the same source as the sitemap (zero maintenance) and never hand-edit it. Worth it for the open-source section (a curated reading list pointing at `.md` twins); do not expect any effect on search or answer citations. `llms-full.txt` only makes sense per project, not for the whole site.

### 2.4 Feeds and sitemaps

Proven, universally parsed, no vendor required. A valid `sitemap.xml` referenced from robots.txt and an Atom/RSS feed for the blog (plus JSON Feed if free to generate) remain the only discovery files every crawler and most agent frameworks read. `[spec + observed]` Cloudflare's score counts `robots.txt`, `sitemap.xml` and `Link` response headers (RFC 8288) as the "Discoverability" tier.

---

## 3. Agent protocols and standards — status table

| Item | Status on 2026-11-15 | Source (strength) | Small static site: act? |
|---|---|---|---|
| **WebMCP** (Google + Microsoft; tools exposed by a page via JS or annotated `<form>`) | Proposed standard, W3C Web Machine Learning **Community Group** draft — not Recommendation track. Chrome origin trial from 149 (reported to run through 156); Chrome doc last updated 2026-10-07 still says "under active discussion and subject to change". Gemini in Chrome "will soon support" it. Firefox/Safari uncommitted. API object reportedly moved from `navigator.modelContext` to `document.modelContext` (single-source claim; Cloudflare's scanner detects both). | https://developer.chrome.com/docs/ai/webmcp (fetched, official); https://developer.chrome.com/blog/chrome-at-io26 (official); blink-dev Intent to Experiment (spec) | **Watch.** A content site has no "tools" to expose. The declarative form annotation could later suit a contact form. Origin-trial tokens per origin = maintenance for no reader today. |
| **MCP server for a site/docs** | MCP itself is established. Official MCP Registry still "preview" (launched 2025-09-08; still preview 2026-10-28). Server Cards (SEP-2127) reported Final, but the well-known path is unsettled across sources (`.well-known/mcp/server-card.json`, `.well-known/mcp.json`). Cloudflare found MCP Server Cards + API Catalogs on "fewer than 15 sites". | https://modelcontextprotocol.io/registry/about (official, via search); https://modelcontextprotocol.io/seps/2127-mcp-server-cards (spec, via search — status conflict with a Sept-2026 blog); Cloudflare blog (observed) | **No for the website. Yes for a tool** that is itself useful as an MCP server — then list it in the registry (`server.json`). A docs-MCP for a 3-project site is overkill; Context7-style indexes do it for you. |
| **NLWeb** (Microsoft, `/ask` endpoint over schema.org data) | Open source; no reliable adoption count; spec site's TLS certificate reportedly expired 2026-08; Wix "default" rollout reportedly returned 401 on tested sites. | secondary only (via search) | **Ignore.** Needs a server and a vector store. |
| **A2A + Agent Card** | v1.0 (March 2026); project moved under the Linux Foundation's Agentic AI Foundation (Aug 2026). Card path is `.well-known/agent-card.json` (renamed from `agent.json` in v0.3). A July-2026 audit titled "Most published agent cards are not actually A2A". | https://aaif.io/blog/a2a-joins-aaif (official, via search); Cloudflare scanner docs (fetched) | **Ignore.** A static site is not an agent. Publishing a card with no agent behind it is a false signal. |
| **Agentic Resource Discovery** (`.well-known/ai-catalog.json`, `Agentmap:` in robots.txt; Google, LF AI Catalog WG) | v0.9 draft, announced 2026-06-17. A July audit of ~43,800 domains found one `Agentmap` line and one `<link rel="ai-catalog">`. "Specified, implemented and empty." | https://developers.googleblog.com/en/announcing-the-agentic-resource-discovery-specification/ (official, via search); API Evangelist audit (observed, via search) | **Ignore; watch.** |
| **agents.json / agents.txt** | No authoritative spec or adopter found in 2026 sources; effectively superseded by agent cards / ARD / Agent Skills discovery. | — (absence of evidence) | **Ignore.** |
| **Agent Skills discovery** (`.well-known/agent-skills/index.json`, Cloudflare-led RFC) | Draft v0.2.0; real publishers exist (LangChain docs, Zapier, Circle, Mintlify-hosted docs); read by `npx skills` and other CLIs. | https://github.com/cloudflare/agent-skills-discovery-rfc (spec draft, via search) | **Prepare** — relevant only for the open-source projects that *are* skills/plugins (see §4). |
| **Agentic Commerce Protocol / Instant Checkout** (OpenAI + Stripe) | Instant Checkout launched 2025-09 and was **withdrawn in March 2026** (sources give 4 or 24 March); OpenAI pivoted to merchant-run checkout via ChatGPT apps. The protocol persists. | Digital Commerce 360, 2026-03-06 (observed, via search) | **Ignore.** Apps sell through the stores. |
| **Universal Commerce Protocol** (Google, 2026-01-11) / **AP2** | UCP deploying across Google surfaces with large retailers; Google's own guide calls it "emerging". AP2 reportedly moved to FIDO governance. | Google AI optimization guide (official, fetched); secondary | **Ignore.** |
| **x402 / pay-per-crawl / Cloudflare Monetization Gateway** | Pay Per Crawl still closed/private beta; Monetization Gateway waitlist opened 2026-07-01; x402 Foundation under Linux Foundation (April 2026). Reported real demand is thin. | secondary (via search) | **Ignore** — the goal here is reach, not tolls. |
| **schema.org Action markup** (`potentialAction`) | No evidence any major agent consumes it. Google: "there's no special schema.org markup you need to add" for generative AI. | Google guide (official, fetched); absence of evidence | **Ignore for agents.** Keep ordinary `SoftwareApplication`/`Article`/`Organization` JSON-LD for classic rich results. |
| **IETF AIPREF** | Two WG drafts, both still "I-D Exists": `draft-ietf-aipref-vocab-08` (2026-09-13) and `draft-ietf-aipref-attach-05` (2026-08-18; `Content-Usage` header + robots.txt rule). Charter milestone (IESG by Aug 2026) missed. Not an RFC. | https://datatracker.ietf.org/wg/aipref/documents/ (spec, fetched) | **Watch.** Do not emit `Content-Usage` yet. |
| **Content Signals** (Cloudflare, `Content-Signal: search=yes, ai-input=yes, ai-train=…` in robots.txt; CC0) | Deployed on 3.8M+ Cloudflare domains by default (`search=yes, ai-train=no`, `ai-input` unset); 4% of scanned sites declare them. Google's John Mueller: unaware of any crawler or LLM honoring it. Individual draft `draft-romm-aipref-contentsignals-00` feeds AIPREF. | https://blog.cloudflare.com/content-signals-policy/ ; https://blog.cloudflare.com/agent-readiness/ (official, fetched); Mueller quote via seosherpa (opinion/official-adjacent) | **Optional, one line.** For a site that wants reach, an explicit `search=yes, ai-input=yes, ai-train=yes` states intent and overrides Cloudflare's injected `ai-train=no`. Unknown directives may be flagged by validators; harmless. |
| **RSL 1.0** (Really Simple Licensing) | Published 2025-12-10, 1,500+ publishers; no major AI developer has committed to honor it. | https://rslstandard.org/press/rsl-1-specification-2025 (official, via search) | **Ignore** — it is a monetisation/restriction tool. |
| **Web Bot Auth** (RFC 9421 signatures for bots) | IETF **webbotauth WG** exists; `draft-ietf-webbotauth-httpsig-protocol-01` (2026-10-29), plus a crowd of individual drafts. OpenAI's cloud browser signs; Cloudflare/Akamai/AWS WAF/Vercel verify. | https://datatracker.ietf.org/wg/webbotauth/documents/ (spec, fetched); OpenAI help 11845367 (official, via search) | **Nothing to do** as a site: it is for bot operators and CDNs. Cloudflare itself says it is unnecessary for content-only sites. Benefit arrives automatically when the CDN verifies. |

---

## 4. How coding agents discover and choose tools

### 4.1 What the 2026 studies say

| Finding | Source | Strength |
|---|---|---|
| Claude Code, 2,430 unprompted tool decisions: "Custom/DIY" is the single most common outcome (12% of picks) — agents build rather than buy. Category winners are near-monopolies (GitHub Actions 93.8%, Stripe 91.4%, shadcn/ui 90.1%). Newer models prefer newer tools (Prisma 78.6% → 0%, Drizzle → 100% between Sonnet 4.5 and Opus 4.6 in one repo). | Amplifying, https://amplifying.ai/research/claude-code-picks/report (Feb 2026, fetched) | observed (one agent; cannot separate quality from training frequency) |
| 16,893 sessions (5,292 valid) across Claude Code, Codex, Cursor, 75 repos: the three agree on the tool only **42%** of the time. **Web search rate: Codex 94%, Cursor 67%, Claude Code ~30%** (rising toward 80% in unfamiliar domains). Repo language changes the winner. Being *mentioned* is not being *picked* (one payment brand: 139 mentions, 0 picks). | Armature study, 2026-09-03, reported by The New Stack https://thenewstack.io/coding-agents-tool-choice/ (403 on fetch) and summaries (via search) | observed — **vendor sells growth services to dev tools; I could not open the primary** |
| 780,000 agent tool calls: two-thirds are web searches, one-third page fetches; pattern is discover-then-retrieve; **GitHub (`github.com` + `raw.githubusercontent.com`) is the largest fetched domain**; docs and API references ≈ 54% of query intent. | Factory, https://factory.com/news/what-droid-searches (2026-01-07, fetched) | observed (one vendor's agent) |
| 26,760 agent-authored PRs: agents add a brand-new dependency in only 1.3% of PRs, but across 3,988 distinct packages, and pin versions 75% of the time. | "A Study of Library Usage in Agent-Authored Pull Requests", https://arxiv.org/abs/2512.11589 (MSR 2026, via search) | observed (academic) |
| skills.sh: ~1M skills, ~280M installs in seven months; half installed exactly once; top 1.2% of skills take 94% of installs; ranking by install telemetry, no review gate (and gameable). | Vercel, https://vercel.com/blog/state-of-agent-skills (2026-09-25, fetched) | observed (vendor) |

### 4.2 What follows for an open-source tool

Two channels, and both must be fed:

1. **Training memory** (dominant for Claude Code): only changed by existing in recent, real code — public repos that use the tool, examples, blog posts with runnable snippets. Slow, compounding, not controllable in a quarter.
2. **Live retrieval** (dominant for Codex and Cursor; Claude Code when unsure): the agent searches, then fetches GitHub and docs. This is controllable now.

Practices, ordered by evidence:

- **The README is the landing page for agents** (GitHub is the top fetched domain; `raw.githubusercontent.com` serves it as Markdown already). First screen: one-sentence what/for whom, the exact install command, a minimal working example, requirements and versions, and what it does *not* do. Keep copy-pasteable commands in fenced blocks with the language tag. `[observed + opinion]`
- **Exact, current install and config commands, identical on README, project page and registry.** Agents pin versions; a stale command is the most likely failure. `[observed]`
- **Registry metadata** (npm/PyPI/crates/Homebrew/plugin marketplace): description, keywords, `repository`, `homepage`, license — these are what a `site:`-scoped or registry search returns. `[opinion, consistent with Codex's search behaviour]`
- **Project page Markdown twin + `Accept: text/markdown`** (§2.1) — the two agents that negotiate are the two with most output share. `[observed]`
- **Context7**: submit the repo or an llms.txt URL and add `context7.json` (folders, exclusions, rules/gotchas for agents); claim the library. `[official docs via search; no independent usage numbers found]`
- **If the tool is a skill/plugin/MCP server:** publish where the installers look — `npx skills add owner/repo` works from any public repo with `SKILL.md`; a Claude Code plugin marketplace manifest; MCP Registry `server.json` for servers; optionally `.well-known/agent-skills/index.json` on the project domain. Skill `description` fields are the retrieval surface — write them as "use when…" triggers. `[official/observed]`
- **`AGENTS.md` in the repo** — now under the Agentic AI Foundation and read by most coding agents (Claude Code reportedly accepts it as well as `CLAUDE.md`, via search). It helps agents *work in* the repo, not *choose* it. `[official, via search]`
- **GitHub signals** (topics, description, releases, recent commits, answered issues): no study isolates their effect on agent choice; they are what a search result shows and what an agent sees on fetch. `[opinion]`
- **Be the primitive.** Amplifying's advice: be clearly better than what an agent writes in 30 seconds, or be the thing it builds on. A tool whose README shows the non-obvious hard part (edge cases handled, rules encoded) gives the agent a reason not to DIY. `[opinion]`

**Unverified:** whether llms.txt measurably changes which library a coding agent picks — no study found.

---

## 5. App discovery by assistants

| Claim | Source | Strength |
|---|---|---|
| ChatGPT app recommendations (125,000+ responses, US, May 2026): **47.5% of citations are store listings** (App Store 37.6%, Google Play 9.5%), **27% open web** (brand pages, aggregators, review sites), **22.6% no source** (training memory). Positions 1–4 are cited 80–85% of the time; position 8 under 25%. Store rank ≠ ChatGPT rank. Advice: long description that a model can extract; an owned product page saying what it does, for whom, why, plus FAQ; consistent positioning across store, site and third parties. | AppTweak, https://www.apptweak.com/en/aso-blog/which-sources-do-ai-search-engines-cite-when-recommending-mobile-apps (fetched) | observed (ASO vendor, ChatGPT only) |
| 58% of US adults have used an AI engine at least occasionally to find an app. | AppTweak survey (via search) | observed, weak |
| **Google Play:** "Ask Play" (Gemini chat on listings; side-by-side comparisons from Oct 2026, US English) "summarizes your store listing and user reviews". "Play in Gemini" drove **6M+ installs in two months** (19 May–31 Jul 2026); Gemini "matches their request to your store listing and key features". Actions: keep listing, tags, descriptions current; test deep links; Engage SDK. | Android Developers Blog, https://android-developers.googleblog.com/2026/10/new-tools-for-discovery-and-engagement.html (2026-10-13, fetched) | official |
| Third-party claim that Ask Play also reads the developer's website. | appbot / yellowhead (via search) | opinion — **not in Google's post** |
| **Apple, WWDC 2026:** Personalized Collections (on-device recommendation layer across Apps/Games/Search) with "App Notes" explaining why an app was recommended; **App Intents is now the only bridge to the new Siri**, SiriKit formally deprecated; Siri AI delayed in the EU. AI-generated App Store Tags date from WWDC 2025 and are built from metadata. | AppTweak recap, https://www.apptweak.com/en/aso-blog/apple-wwdc-2026-recap (fetched) | observed (secondary; I did not reach an Apple primary) |
| Whether Siri recommends third-party apps *to install* | Not confirmed by any source found. | unverified |
| **ChatGPT apps / Apps SDK:** submissions open since 2025-12-17, directory at chatgpt.com/apps, built on MCP; SDK described as beta; as of Jan 2026 no in-app purchases/subscriptions. Current catalogue size and GA status not found. | VentureBeat, OpenAI community thread (via search) | observed, **stale** |

**For this studio:** the store listing is still the primary input to every assistant (ChatGPT, Gemini, Play, App Store tags). The website's job is the 27%: one crawlable page per app that states plainly what it does, who it is for, platforms, price, and how it differs — the same facts as the listing, in the initial HTML. App Intents is an app-engineering task, not a site task, but it is the only confirmed route into the new Siri. A ChatGPT app is only worth building for a product with a real in-chat action.

---

## 6. Crawler policy for a site that wants maximum AI visibility

### 6.1 Who needs to get in (three classes, separately controllable)

| Operator | Training | Search index | User-triggered fetch / agent |
|---|---|---|---|
| OpenAI | `GPTBot` | `OAI-SearchBot` (required for ChatGPT search answers) | `ChatGPT-User` — "robots.txt rules may not apply"; cloud-browser agent signs with Web Bot Auth. Also `OAI-AdsBot` (added 2026-04-21). |
| Anthropic | `ClaudeBot` | `Claude-SearchBot` | `Claude-User` (Anthropic says all three honor robots.txt). `anthropic-ai` and `Claude-Web` tokens are dead. |
| Google | `Google-Extended` (a control token, not a crawler) | `Googlebot` (also feeds AI Overviews/AI Mode) | Gemini in Chrome acts in the user's browser. |
| Perplexity, Apple, Microsoft, others | `PerplexityBot`, `Applebot-Extended`, `bingbot`, `CCBot`, … | | `Perplexity-User`, … |

Sources: https://developers.openai.com/docs/gptbot (fetched, official); Anthropic support article 8896518 (official, via search). OpenAI: robots.txt changes take ~24 h to apply.

### 6.2 Recommended robots.txt (maximum reach)

Keep it short and permissive; naming bots is for documentation and for scanners, since `User-agent: *` with `Allow: /` already admits them:

```
User-agent: *
Allow: /
Content-Signal: search=yes, ai-input=yes, ai-train=yes

Sitemap: https://<domain>/sitemap.xml
```

Notes: (1) the `Content-Signal` line is optional and unproven (§3) — its practical use is to contradict a CDN-injected `ai-train=no`; (2) do not disallow `/api/` paths that agents never need anyway unless there is a reason; (3) Cloudflare's scanner awards its "Bot-Aware" level only if robots.txt has AI-bot rules *and* Content Signals — that is a score, not a ranking factor.

### 6.3 How Cloudflare can silently undo it

- **2026-07-01:** the single "Block AI bots" switch was replaced by three per-domain controls — **Search, Training, Agent** — each Allow / Disallow-AI-Training (robots signal) / Block-on-pages-with-ads / Block. https://developers.cloudflare.com/bots/changelog/ (official, fetched)
- **2026-09-15:** new presets. Domain onboarded *without ads*: all three Allow. *With ads*: Search Allow, Training "Disallow AI Training", **Agent "Block on pages with ads"**. Existing domains were migrated from their legacy setting: legacy "Block" or "Block on pages with ads" → Training disallowed and **Agent blocked on ad pages**. "Block" now also stops mixed-use crawlers (**Googlebot, Bingbot, Applebot**) — i.e. it removes you from search. Managed robots.txt is deprecated in favour of "Bot Preference Sync", which is enabled in both presets and writes preferences into the served robots.txt. https://blog.cloudflare.com/accountable-mixed-use-ai-crawlers/ (2026-09-15, official, fetched)
- Independent of those: Bot Fight Mode / Super Bot Fight Mode, WAF custom rules, managed challenges, "Under Attack" mode, and country blocks all return challenges to non-browser clients.
- **Contradiction:** some 2026 blogs claim Cloudflare "blocks AI bots by default on all tiers"; Cloudflare's own post says a never-configured domain is all-Allow and the stricter preset applies to ad-carrying new domains. The official post wins, but a domain added during the July-2025 "block by default for new zones" era may carry a legacy Block that was then migrated — so **check, do not assume.**
- **Vercel side:** Bot Protection and the AI Bots managed ruleset are opt-in (inactive / Log by default); verified bots pass even when Bot Protection is on. https://vercel.com/docs/vercel-firewall/vercel-waf/managed-rulesets (official, via search). Attack Challenge Mode would block everything non-human.

### 6.4 Verify from outside (never from the dashboard alone)

1. `curl -s https://<domain>/robots.txt` — compare byte-for-byte with the file in the repo. Any prepended block, `Content-Signal: … ai-train=no`, or `Disallow` you did not write came from the edge.
2. For each UA string (GPTBot, OAI-SearchBot, ChatGPT-User, ClaudeBot, Claude-SearchBot, Claude-User, PerplexityBot, Googlebot, and a plain `curl` UA): `curl -sI -A "<ua>" https://<domain>/<page>` — expect `200`, `content-type: text/html`, and **no `cf-mitigated` header**. A 403/503 or a challenge body on bot UAs with 200 on a browser UA means an edge rule. (UA spoofing tests UA-based rules only; IP-reputation and verified-bot rules need the real bot — confirm in step 4.)
3. `curl -sI -H "Accept: text/markdown" https://<domain>/<page>` — expect `content-type: text/markdown` and `vary: accept`; then the same URL without the header must return HTML.
4. Real traffic: Cloudflare → AI Crawl Control (per-bot allowed/blocked counts) and Security → Events filtered by bot; Vercel → Firewall/Observability. Origin logs do not show edge blocks.
5. Third-party scanners as smoke tests: https://isitagentready.com (Cloudflare; has an API and MCP endpoint) and Lighthouse ≥ 13.3 `--only-categories=agentic-browsing` (confirm the flag name). Treat scores as checklists, not goals: a content-only static site legitimately fails OAuth, MCP, A2A, commerce.
6. End-to-end: ask an assistant with browsing to open a specific page and quote a sentence from below the fold.

---

## 7. Over-hyped — safe to ignore for now

- **"Agent readiness scores" as targets.** Cloudflare's Level 4–5 requires MCP cards, A2A cards, OAuth metadata — meaningless for a content site; Lighthouse's own category passes `example.com`.
- **llms.txt as a ranking or citation lever.** 97% unread; Google Search ignores it. (Keep the generated file for coding-agent/doc-tool use only.)
- **A2A agent cards, ARD `ai-catalog.json`, NLWeb, agents.json/agents.txt** on a site with no agent or API behind them.
- **Agentic commerce (ACP, UCP, AP2, x402, pay-per-crawl)** for a studio selling through app stores; OpenAI's Instant Checkout was withdrawn after five months.
- **schema.org Action markup "for agents"**, "chunking" content, AI-only rewrites, special AI schema — Google lists these as things to ignore; no agent is documented to read Action markup.
- **RSL / licensing signals** — restriction tools; opposite of the goal.
- **Sprinkling ARIA for SEO.** Harms real users; native HTML already feeds the tree.
- **WebMCP on a brochure site today** — origin trial, moving API, one consumer.
- **Publishing Web Bot Auth keys** — only for those who run bots.

---

## Do now (cheap, proven)

1. **Edge audit, scripted:** fetch robots.txt over the network and diff against the repo; curl every key page with the AI user-agents and assert 200 / no `cf-mitigated`; run it after every DNS/Cloudflare change and in the periodic SEO read. In Cloudflare set **Search, Training and Agent to Allow**, review Bot Preference Sync output, and confirm Bot Fight Mode and WAF rules do not challenge non-browser clients. (§6)
2. **robots.txt:** `User-agent: * / Allow: /`, sitemap line; optionally the explicit `Content-Signal` line to override injected defaults. No blocks on `OAI-SearchBot`, `Claude-SearchBot`, `ChatGPT-User`, `Claude-User`, `PerplexityBot`.
3. **Semantic, accessible, static HTML** as an agent requirement, not only an a11y one: named controls, labelled forms, landmarks, content and commands in the initial response, low CLS, typed-animation text present in the DOM. Run Lighthouse accessibility + (where available) agentic-browsing. (§1)
4. **Markdown twins + `Accept: text/markdown` via a `vercel.json` header-conditioned rewrite** for blog articles and open-source project pages, with `Vary: Accept`, and a `<link rel="alternate" type="text/markdown">`. Verify both variants through Cloudflare. (§2.1)
5. **Sitemap complete and current; Atom/RSS (and JSON Feed) for the blog**, both linked in `<head>`.
6. **Open-source projects:** README first screen = what / install / minimal example / requirements; identical commands on README, project page and registry; registry and GitHub metadata filled; submit to Context7 with `context7.json`; skills/plugins installable by `npx skills add` and listed in the relevant marketplace; MCP servers in the MCP Registry. (§4)
7. **App pages:** one crawlable page per app stating what, for whom, platforms, price, differentiators and an FAQ, consistent with the store listing's long description. Keep Play listing, tags and deep links current. (§5)
8. **Generated llms.txt** (from the sitemap source, never hand-written), scoped to what a coding agent would want: project pages and articles, pointing at the `.md` twins.

## Prepare / watch

- **WebMCP** — revisit when it leaves origin trial and a second consumer besides Gemini in Chrome exists; first candidate is a declaratively annotated contact form.
- **Agent Skills discovery** (`.well-known/agent-skills/index.json`) for the projects that are skills — cheap once the RFC stabilises.
- **AIPREF** (`Content-Usage` header / robots rule) — adopt when it reaches RFC; map the Content-Signal line to it then.
- **MCP Server Cards** path and Registry GA — only relevant per tool.
- **App Intents** for the iOS apps (the only bridge to the new Siri) and whatever Apple documents about Personalized Collections inputs.
- **ChatGPT apps directory** — only for a product with a genuine in-chat action; re-check monetisation rules first.
- **Cloudflare Markdown for Agents** — if the zone moves to Pro, decide whether the edge or the baked twins own conversion (not both).
- **Lighthouse Agentic Browsing** landing in PageSpeed Insights/DevTools, and its audit list changing.

## Ignore for now

A2A agent cards · ARD `ai-catalog.json` / `Agentmap:` · NLWeb · agents.json / agents.txt · ACP / UCP / AP2 / x402 / pay-per-crawl · RSL · schema.org Action markup for agents · publishing Web Bot Auth keys · OAuth/`auth.md` discovery metadata · chasing an agent-readiness score · ARIA-for-SEO · AI-specific content "chunking".

## Volatile — re-check every quarter

- Cloudflare's AI-bot controls and defaults (changed 2025-07, 2026-07-01, 2026-09-15); Bot Preference Sync's effect on the served robots.txt; Markdown for Agents plan availability and limits.
- Which agents send `Accept: text/markdown` (Feb 2026 snapshot: Claude Code, Cursor, OpenCode yes; Codex, Gemini CLI, Copilot, Windsurf no).
- Crawler/agent user-agent tokens and their robots.txt semantics (OpenAI added `OAI-AdsBot` in April 2026 and loosened `ChatGPT-User`; Anthropic retired two tokens).
- WebMCP: trial end version, API object name, consumers, other browsers' positions.
- IETF: AIPREF and Web Bot Auth draft status (both still Internet-Drafts on 2026-11-15).
- MCP Registry (preview → GA), Server Card well-known path, Agent Skills discovery RFC version.
- Lighthouse Agentic Browsing audit list and where it runs.
- Google's AI optimization guide wording on llms.txt / Markdown / agents.
- ChatGPT apps directory status and monetisation; state of ACP after Instant Checkout's withdrawal.
- App Store (Personalized Collections, tags, Siri/App Intents, EU availability) and Play (Ask Play, Play in Gemini) inputs.
- Coding-agent tool-choice studies — model versions change the winners within months.
- llms.txt request-rate studies (Ahrefs-style) — the one number that would change the verdict in §2.3.

---

### Not verified (carry these as open questions)

- Primary text of the OpenAI Publishers FAQ and the agent allowlisting article (seen only through search summaries); exact current wording may differ.
- The Armature tool-choice study primary (The New Stack returned 403); percentages come from secondary summaries of a vendor study.
- Perception pipelines of Claude in Chrome, Perplexity Comet and Copilot — no primary documentation found.
- WebMCP: the `document.modelContext` rename, the trial's end version, and Edge's trial expiry (sources conflict: 2026-11-17 vs 2027-03-30).
- SEP-2127 status (MCP site: Final; one Sept-2026 blog: still open) and the canonical well-known path.
- Apple: no primary Apple page reached for WWDC 2026 App Store changes; whether Siri recommends apps to install is unconfirmed.
- Current size/GA/monetisation of the ChatGPT apps directory after January 2026.
- Whether Ask Play reads developers' websites (claimed by ASO blogs, absent from Google's post).
- Whether Markdown negotiation through a `vercel.json` `has`-header rewrite behaves correctly behind this specific Cloudflare configuration — must be tested on the live domain.
- Cloudflare Radar's 2026 split of AI traffic by purpose (third-party figures disagree; "user action" roughly 2–4% of AI bot requests).
