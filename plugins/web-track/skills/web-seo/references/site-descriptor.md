# `seo-site.json` — what this skill needs to know about your site

A site repo keeps one of these at `.claude/seo-site.json`. **It is optional.** Without
it a single-site layout is assumed — the repo is the site, and the properties are
whatever the canonicals turn out to name — which is right for most sites and wrong only
for a repo that serves several properties out of subdirectories.

Everything here is a fact about *your* site that no skill can derive: where the checkout
is and which hostnames it serves. The audit carries neither as a constant.

```json
{
  "root": ".",

  "properties": {
    "_comment": "hostname → the directory that is that property's web root, relative to `root`. A single-site repo can leave this out entirely.",
    "www.example.com": ".",
    "docs.example.com": "sites/docs"
  },

  "trailing_slash": false,
  "analytics_script": "analytics.js",
  "sitemap_command": "npm run seo",
  "publish_command": "npm run deploy",
  "verify_command": "npm run verify:deploys",
  "gate_command": "npm run search:check",
  "gate_file": ".claude/search-gate.json",

  "skip_dirs": ["storybook-static"],

  "search_console": {
    "_comment": "Only needed for the live half — impressions, queries, index coverage. The audit is entirely offline and needs none of it.",
    "properties": ["sc-domain:example.com"],
    "credentials": "$KEYS_ROOT/services/google/search-console.json"
  },
  "analytics": {
    "ga4_property": "properties/000000000",
    "credentials": "$KEYS_ROOT/services/google/analytics.json"
  },
  "blog_counter": {
    "_comment": "Only for a site that counts its own blog reads first-party. What it counts and how to read it; the token stays in the site's git-ignored env file.",
    "counts": ["opened", "read to the end", "tool link clicked", "source"],
    "since": "YYYY-MM-DD",
    "read_command": "npm run reads"
  },

  "_strategy": "The keys below are read by `seo-measure`, `content-planner` and `article-writer`; the audit ignores them.",
  "state_dir": "$APP_HUB/2-marketing/seo",
  "brand_terms": "(?i)example|exmple|product ?name",
  "conversion_events": ["app_store_click", "download_click"],
  "product_facts": "PRODUCT.md",
  "voice": "PRODUCT.md",
  "articles": {
    "source": "text/<lang>/blog/<slug>.md",
    "languages": ["en", "he"],
    "build_command": "npm run blog"
  },
  "offsite_board": "$APP_HUB/2-marketing/offsite/README.md",
  "video_pipeline": {
    "repo": "$DEV_ROOT/video-factory",
    "entry_skill": "video-orchestrator"
  }
}
```

## What each field changes

| Field | Without it | With it |
|---|---|---|
| `properties` | every host a canonical names is treated as a property, rooted at the tree | each property is audited against its own directory, and a canonical pointing at an undeclared host is an error |
| `trailing_slash` | the trailing-slash check is skipped | `false` makes a canonical with a trailing slash an error, because it will 308-redirect |
| `analytics_script` | the "unmeasured page" check is skipped | a page without that script is an error |
| `sitemap_command` | a missing sitemap is reported without a fix | the report names the command that generates it |
| `publish_command` | the skill says "publish it however this project publishes" | the skill can say exactly what to run |
| `verify_command` | a stuck deploy is looked for by fetching a changed page and comparing it with the repo | the skill names the command that compares what the site serves with the repo |
| `gate_command`, `gate_file` | the gate is run by hand — `audit.py --gate <file>` — and nothing stops a publish | the site's publish runs the gate itself, and this is the command to run it alone and the file that lists the findings it lets through |
| `search_console` / `analytics` | the offline audit still runs in full | the live reading is possible |
| `blog_counter` | blog numbers are reported as GA4's floor, not a count | the counter is the count, and GA4 is read as a ratio against it from `since` on (SKILL §3) |

The rest are read by `seo-measure`, `content-planner` and `article-writer`:

| Field | Without it | With it |
|---|---|---|
| `state_dir` | readings, targets, actions and briefs are kept in `.seo/` in the site's repo | they are kept where this says — environment variables are expanded, so a hub path is written `$APP_HUB/…`, never as a machine path |
| `brand_terms` | branded and non-branded queries cannot be separated, and `seo-measure` asks once | the exposure target (non-branded impressions) can be computed; Search Console's own branded filter is UI-only |
| `conversion_events` | the site has an exposure target and no outcome to check it against | conversions are read per period, by source |
| `product_facts`, `voice` | the site's own product document and shipped copy are used | the named documents are the source of what the product is and how the site writes |
| `articles` | `article-writer` reads how existing articles are stored, or asks | it writes sources to that pattern, in those languages, and runs that build. When the pattern is outside the site's repo (a hub), `import_command` is the command that copies the sources in before the build |
| `offsite_board` | a board of listings and outreach is started in the state directory | the existing one is read and updated instead of a second being started |
| `video_pipeline` | a video brief is handed to the owner to record | the brief is handed to that repo's entry skill, in a session standing in that repo — its skills load only there |

## The rule these follow

**A check that depends on a declaration is skipped when there is no declaration, never
guessed.** A site that has not told the skill what its analytics file is called is not a
site with no analytics — and reporting every page as unmeasured because the file is not
named `analytics.js` is the kind of finding that teaches people to ignore the whole
report.

## Committing is not publishing

`publish_command` is here because that distinction has cost real time: a repo whose
hosting has git deployment switched off serves the old page until something is run. An
SEO fix that is committed and not published is a fix that does not exist, and the next
audit reports the same finding.
