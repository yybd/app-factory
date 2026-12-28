# When a site or a page is being built

What the planner asks for before the first page ships, and confirms before each new
one does. `page-builder` decides structure; `web-seo`'s audit enforces the mechanical
half on the finished files. This is the list of decisions that are cheap now and
expensive later.

## Decisions to make once, per site

- **Where each thing lives.** Content meant to earn links and build the owner's
  authority — articles, reference pages, project pages — belongs in **subfolders of the
  main domain**. A product gets its own domain or subdomain only when it has, or will
  have, people searching for it by name. Each separate host is a separate site: its own
  `robots.txt`, sitemap, identity markup, and verification in both webmaster tools.
- **One product, one page, one domain.** Decide which URL owns a thing before a second
  page about it exists.
- **Languages as separate URLs** with reciprocal `hreflang` and `x-default`; never a
  runtime switch. The body is really in the language its `lang` claims — Google detects
  language from the text, not from the attribute.
- **The conversion** the site exists for, as a named analytics event from the first
  deploy. A dimension registered later is not back-filled.
- **Where the state lives** (`state_dir` in the descriptor) and what the brand pattern
  is (`brand_terms`).

## Verify once, on the day the site goes live

- Search Console: a **Domain property** per registrable domain (it is what makes
  subdomains roll up), the sitemap submitted.
- Bing Webmaster Tools: every host verified, sitemap submitted, an IndexNow key in place
  and a ping wired to the publish step.
- A `site:` check in Brave Search a week later.
- `../../web-seo/scripts/access_check.py` clean: the served `robots.txt` matches the repo's, and no AI
  user agent is refused or challenged.
- Preview and alias hosts out of the index (noindex, or a canonical to production).

## Every page, before it ships

1. **Served HTML holds every word that matters.** Nothing that exists only after a
   script runs — typed-in headlines, lazily fetched tabs, content injected from JSON.
2. **One `h1`, and the ~200 characters after it say what the page is and the answer it
   gives.** For a product: what it is, for whom, platforms, price model — in plain text,
   in the first third.
3. **A title that states the subject fully**, the distinctive word first, matching the
   `h1`; a meta description a person wrote.
4. **Self-referencing canonical**; host and trailing-slash form identical in the
   canonical, the sitemap, `hreflang` and internal links.
5. **It is in the sitemap**, with `lastmod` taken from the content's real last change —
   the source file's commit date, never the build time.
6. **At least one inbound link from a page that is already crawled** — two for an
   article. A page ships with an inbound link or it does not ship.
7. **Structured data that is valid and true**: `Organization` on the home page,
   `BreadcrumbList`, `Article`/`BlogPosting` with a `Person` author and real dates,
   `SoftwareApplication` on an app page — a rating **only** when a genuine one is
   visible on the page. Nothing for a retired rich result.
8. **Share card**: `og:title`, `og:description`, `og:url`, `og:locale` and a real
   1200×630 `og:image`.
9. **Images** with explicit dimensions, a modern format, and alt text a person reviewed.
10. **Visible dates** — published and updated — on anything that will be maintained.
11. **No `nosnippet`, `max-snippet`, `noarchive`** on a page meant to be cited.
12. **Inside the lab budget**: LCP ≤ 2.5 s, CLS ≤ 0.1, INP ≤ 200 ms.
13. **Semantic HTML an agent can operate** — [agents.md](../../web-seo/references/agents.md).

## Never, at any stage

A page per keyword or query variant · a "best X" list ranking the site's own product
first · bulk AI pages or translations nobody reviewed · invented ratings, reviews,
numbers or quotes · hidden text or instructions aimed at models · a date changed without
the content changing.
