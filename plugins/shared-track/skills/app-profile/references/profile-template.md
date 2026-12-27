# {{SLUG}} — Product Profile

> **The heading is the SLUG, not the app's name.** The name, the App Store title, the
> subtitle and Google Play's short description live in exactly one place — the app repo's
> `README.md` identity block, owned by `app-identity` — and this file must not carry a
> second copy. It goes stale the day
> the app is renamed, silently, while everything derived from it keeps the old name.
> Where a sentence below needs the name, read it from the README at the time of writing.
>
> **Source of truth for this app.** Every piece of copy written about it — catalog card, app page, product site, App Store listing, ad campaigns — derives from this file. When the app's story changes, edit here first, then regenerate downstream.
>
> **Tone (do not violate):** factual, direct, specific. State the feature, then the concrete benefit. No hype words (*powerful, seamless, effortless, revolutionary, cutting-edge, supercharge, intuitive*), no exclamation marks, no superlatives, no invented claims. An engineer describing the product accurately. See `PRODUCT.md`.

- **Slug:** {{SLUG}}
- **Last updated:** {{DATE}}
- **Voice family:** <the key the owner chose from the voice families (`writing-style`'s
  `voice-families.md` reference) — every writer reads that card; change it here at any time>
- **Project:** {{PROJECT_PATH}}

## What it is
<!-- One or two factual sentences: core function + platform. -->
{{WHAT_IT_IS}}

## Positioning
<!-- One line: who it's for and the job it does. The single thing to remember. -->
{{POSITIONING}}

## Platforms & distribution
- **Platforms:** {{PLATFORMS}}        <!-- macOS · iOS · Android · Web -->
- **Distribution:** {{DISTRIBUTION}}  <!-- App Store / direct (Developer ID DMG) / web -->
- **Pricing:** {{PRICING}}            <!-- free / paid once / IAP / "Pro" tier and what it unlocks -->
- **OS minimums:** {{OS_MIN}}

## Links (studio defaults from `DATA.md`, `{app-slug}` substituted)
- **Marketing URL:** {{MARKETING_URL}}
- **Support URL:** {{SUPPORT_URL}}  <!-- the app's row in DATA.md's "### support mail" table (its page + #contact), not the generic default -->
- **Privacy URL:** {{PRIVACY_URL}}

## Key features
<!-- Each line: a real capability traceable to a screen/menu/setting, then what it gives the user.
     Ranked, most important first. No filler entries. -->
- **{{FEATURE}}** — {{what it does, concretely}}.

## Advantages / differentiators
<!-- What this does better or differently than the obvious alternative, stated plainly.
     e.g. "Native menu-bar app, not an Electron wrapper." / "Runs entirely on-device — no account, no server." -->
- **{{ADVANTAGE}}** — {{the concrete edge}}.

## Market context & what to leverage
<!-- From web research (Step 3). FACTS get a cited source link; RECOMMENDATIONS are labelled. Never blur the two. -->
**Comparable apps (cited):**
- {{COMPETITOR}} — {{positioning / price}}. [source]({{URL}})

**What the category competes on:**
- {{AXIS}} — {{where this app sits on it}}.

**Unique value vs the alternatives:**
- {{UNIQUE_THING}} — tied to {{feature}}; the named alternatives {{don't / do worse}}.

**Recommendation — lead with (analyst's call, not an app fact):**
- {{ANGLE_TO_LEVERAGE}}.

**Downplay (table stakes):**
- {{COMMODITY_FEATURE}}.

## Target users
<!-- Who specifically benefits, and what they were doing before. -->
- {{AUDIENCE}}

## Proof points (truthful only)
<!-- Real, citable facts: supported formats, station counts, OS coverage, engine used. Never invented. -->
- {{PROOF}}

## Tech & privacy notes
- **Stack:** {{STACK}}                 <!-- native Swift/SwiftUI, React Native, Tauri, bundled engine… -->
- **Privacy posture:** {{PRIVACY}}     <!-- on-device / iCloud / what leaves the device — link the policy once created: /privacy-policy/{{SLUG}}/ -->

## Derived copy (house voice — lift these downstream)
<!-- Pre-written, reusable strings for the store listings, lifted verbatim by `store-metadata-writer`.
     NO app name, store title, subtitle or Google Play short description here: see the banner at the top.
     NO site strings either — the card sentence, the hero and the meta title and description
     are written once, in `site/page.md`, by `page-copy`. -->
- **One-liner (≤10 words):** {{ONELINER}}
- **Promo line (≤170 chars, one or two plain sentences: what it does, and who or where it works):** {{PROMO_LINE}}

## Media
<!-- Apple App Store-format assets in media/apple/. (Non-Apple formats — Play/web/social — go in sibling media/<platform>/ folders, added later.) A site's own skill copies optimized versions into the site. -->
- `media/apple/{{file}}` — {{caption}}

## Open questions / TODO
<!-- Anything unverified or missing. Better an honest gap than a guess. -->
- {{TODO}}
