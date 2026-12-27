---
name: copy-audit
description: >-
  Check that an app's surfaces say the same thing — its profile and the profile's
  translation, every store listing (App Store, Google Play, Microsoft Store) in every
  language, the release notes and the site — and report where they drift: a language
  count, a feature promised on a platform that lacks it, a renamed or withdrawn product
  still shown as live, a stale translation, a price, a leaked placeholder or raw Markdown.
  Use when the user asks to audit or review the copy of one app or the whole portfolio,
  "do the stores agree", "check the hub for drift", "תבדוק את כל הטקסטים", "סקירת
  טקסטים", "האם החנויות מסכימות", "תעשה ביקורת על התיק", or before a release that touches
  several surfaces. It reports and does not rewrite: fixing goes back through the skill that
  owns each surface, and the wording itself through `writing-style`. Prices alone are
  `price-sync`'s.
---

# Copy audit — do the surfaces agree?

An app is described in many places that are written at different times by different skills:
the profile, its translation, each store in each language, the release notes, the site. Each
was right when it was written. Then a feature shipped on one platform, a product was renamed
or withdrawn, a language was added — and only some of the places moved. Nobody looks,
because each file read on its own looks fine.

This skill reads them **side by side** and reports where they disagree. It does not decide
which side is right, and it does not rewrite: the owner decides, and the skill that owns the
surface makes the change.

## Prerequisites

- **Tools:** none beyond Claude Code — `scripts/audit_copy.py` is stdlib Python 3.
- **Credentials:** none. It reads files; it calls no store.
- **Hub (`$APP_HUB`):** optional. With a hub it audits `<slug>/` directories laid out as the
  hub contract describes (`profile.md`, `profile.<lang>.md`, `store/{apple,play,microsoft}/`).
  Without one, point it at any directory with the same shape, or read the surfaces by hand.
- **Site (`$SITE`):** optional. With the site repo set (or `--site <repo>`), the script also
  compares the website with each app's `site/page.md` (step 7). Without it, that check is skipped and the
  report says so.
- **Other tracks:** none required. Fixes go to `app-profile`, `app-identity`,
  `store-metadata-writer` (shared-track), `app-store-metadata` (apple-track),
  `play-store-metadata` (android-track), and `page-copy` and `content-flow` (this
  track); prices to
  `price-sync` (shared-track).

## Workflow

### 1. Scope
One app (`<slug>/`) or the whole portfolio (`--hub`). For a portfolio, ask whether the
owner wants every app or only the live ones; a withdrawn app's drift matters only if its
listing is still visible.

### 2. Run the mechanical pass
```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/copy-audit/scripts/audit_copy.py <slug-dir>...
python3 ${CLAUDE_PLUGIN_ROOT}/skills/copy-audit/scripts/audit_copy.py --hub "$APP_HUB"
python3 ${CLAUDE_PLUGIN_ROOT}/skills/copy-audit/scripts/audit_copy.py --hub "$APP_HUB" --site "$SITE" --map
python3 ${CLAUDE_PLUGIN_ROOT}/skills/copy-audit/scripts/audit_copy.py <slug-dir> --strings <the catalog in the app's repo>
```
It reports these kinds of candidate:

| Kind | What it found |
|---|---|
| `locales` | a language one store carries and another does not |
| `lang-count` | "N languages" claimed with different numbers on different surfaces |
| `leak` | a placeholder (`TODO`, `{{…}}`, a bare `N` where a number belongs), raw Markdown or `\r` in a plain-text store field |
| `spelling` | British spelling inside an `en-US` field |
| `profile-pair` | the profile and its translation disagree on the last-updated date, a version, the pricing line, or a host the translation still links to |
| `term` | a term in the app's `glossary.md` that the app's own strings do not carry (with `--strings`), or a listing in another language that has no such term where its source uses the source term |
| `site-copy` | a string on the website that no longer matches its sentence in the app's `site/page.md` — a catalog card, a suite card, a page's meta description or hero — with both wordings side by side. An app that is on the site and has no `site/page.md` gets one line saying so, and its wording is compared with nothing |
| `site-fact` | a fact on the website the hub contradicts: a language count, a price that is in no `prices.json` entry for that page, an old name, a withdrawn app still shown |
| `site-lang` | within one page's translations: a key one language lacks, a number that differs, a different count of sentences between English and Hebrew |
| `site-map` | with `--map`: where on the website each app was found, and the evidence for each place |

**Every line is a candidate.** A store may lack a language on purpose; `{{date}}` may be a
feature's own syntax being described; `TODO` in Spanish (`SÁCALO TODO`, `Y TODO LO PARECIDO`)
is an ordinary word, not a placeholder; and pricing-line differences inside `Market context`
are usually cited competitor prices, not our own. Also check `sites/*/i18n/*.json` for bare
`N` placeholders (`every N minutes` / `כל N דקות`), since the script scans store metadata
first. And **a clean run is not an agreement**: the script
cannot see features, platforms or claims, which is most of the audit.

### 3. Read the surfaces side by side
For each app, open the profile and every store's `en-US` (or source-language) description
together, then each translation against its source. Look for:

1. **Features against platforms.** A store promising something its platform does not have —
   PDF export or a paid tier on a build that lacks it. The profile's platform section is the
   reference; when the profile itself is unclear, that is a finding too.
2. **Language-gated features.** A feature the profile says works only in some languages,
   advertised in a locale where it does not work.
3. **Renamed, merged, withdrawn.** The old name, or a withdrawn app shown as live with its
   price, in the translation or in any store.
4. **The profile's own hard rules.** Glossary bans, required notices, embargoes — every rule
   written in that app's `profile.md`, checked on every surface; and the terms in the
   app's `glossary.md` (`translate-copy`'s), where there is one: a surface that uses a
   dropped term is a finding.
5. **The translation of the profile.** A `profile.<lang>.md` is regenerated from the source;
   one behind on version, features, names or URLs is stale, whatever its date says.
6. **Subtitle and short description per language.** The same promise in every locale, not
   three different ones.
7. **The site.** With `$SITE` set, step 2 already compared it; read what it reported,
   then read the app's page for what a script cannot see.
   - **What it reads:** the catalog cards (`content/en.json`, keys `app.<key>.desc`, linked
     from `apps/index.html`), app pages (`apps/<slug>/`), product sites and suite homes
     (`sites/<name>/i18n/*.json`, or the page's HTML when it has no i18n files).
   - **How an app is tied to a place — by evidence only:** its marketing URL, resolved
     through the domain map in `$APP_HUB/2-marketing/README.md` (then the site's own `README.md`);
     `site_paths` in `$APP_HUB/prices.json`; a catalog card whose link resolves to one of
     those places, or whose key is named after the slug; a page folder named after the
     slug; a suite home's `<prefix>_url` pointing at the app's page. `--map` prints the
     evidence for every place, so a wrong tie is fixed where it comes from, never by
     guessing in the script. An app with no evidence is not checked against the site.
   - **What it compares:** the site with `<slug>/site/page.md`, the one source of these
     strings — each card with its card sentence, a page's hero with its hero claim, a
     page's meta description with the description in its `## Meta` section; another
     language with `site/page.<lang>.md`. A trimmed sentence that keeps the page file's
     words is a match.
   - **An app with no page file:** the script reports "no `site/page.md`" for an app it
     found on the site, and compares that app's wording with nothing — the profile is
     not read for these strings. The finding is closed by running `content-flow`, which
     has `page-copy` write the page file. Its facts (prices, language counts, an old
     name) are still checked. Each wording finding names the file it compared with.
   - **A shared place:** a card or page shared by several apps is checked for facts against all of them
     (prices from every owner's `prices.json` entry), and for wording against none.
   - **Who fixes it:** the sentence is fixed in the hub by `page-copy`, in
     `site/page.md`, and the site's own skill builds from that; a missing page file,
     `content-flow`; a price, `price-sync`. When the site is the newer side, say so.

**A disagreement about a fact is settled in the app's code, not between documents.** When
surfaces disagree on something the app either does or does not do — a count (templates,
languages, voices), a platform, a feature, a limit — open the app's source and look before
naming the stale side: the files that hold the count, the platform targets that build the
feature, the locales the app ships. Write in the report what was found and where (`10 files
in Templates/`, `no PDF dependency in the Android build`). The profile can be the wrong side
as easily as a store. A disagreement about wording is not a fact: the owner decides it. When
the code is not reachable, say the finding is unsettled rather than picking a side.

### 4. Report
Group by app, most severe first:
- **Critical** — a promise that is false for some buyer (a feature that is not there, a
  withdrawn app on sale, a language-gated feature sold where it fails).
- **High** — a factual disagreement between surfaces (counts, names, versions, a stale
  translation), a visible placeholder or raw Markdown.
- **Medium** — spelling, a missing locale on one store, wording that differs without
  contradicting.

For each finding: the surfaces that disagree (paths), what each says, **what the code shows**
when it is a fact (or that it was not checked), and **which skill owns the fix**. Write
a portfolio audit to a file the owner keeps (in a hub, beside the apps) and summarise it
in the reply; one app's audit can be the reply itself.

## Report

Given when the audit is finished, in the conversation, in the user's language.

- **Read** — each surface compared, with its commit: `profile.md` and its translation,
  every store's locales, the release notes, the site pages `--map` tied to the app; and
  the app's code wherever a fact was settled.
- **Wrote** — the audit file, for a portfolio (its path, beside the apps). It changed no copy.
- **Decided** — which of `audit_copy.py`'s candidates were dismissed and why (a locale
  absent on purpose, `TODO` as a Spanish word, a competitor's price); which disagreements
  are about a fact and which about wording; each severity.
- **Sources** — each finding: the paths that disagree and what each says; for a fact, what
  the code shows (`10 files in Templates/`), or that it was not checked.
- **Open** — wording the owner decides; facts unsettled because the code was not
  reachable; the site check when `$SITE` is unset; each fix, with the skill that owns it.

The same entry is appended to each audited app's `<slug>/content-log.md` in the hub, or to
`CONTENT-LOG.md` at the repo root when there is no hub.

## Boundaries

- **It changes no copy.** It writes two things: a portfolio audit's report file, and its
  entry in each audited app's content log. A finding becomes a change through the skill
  that owns the surface, after the owner decides which side is right.
- **Does not decide which side is right — the code does.** The profile is the source of
  truth for copy, but a profile can be the stale side. For a fact, the app's source settles
  it (step 3); for wording, the owner does. Reading the code changes nothing in it.
- **Does not judge wording.** Unclear, machine-sounding or translated-sounding copy is
  found by `copy-review` and fixed by the skill that wrote the text, with `writing-style`;
  this skill reports it only when it breaks agreement.
- **Of the strings inside the app it compares terms only.** With `--strings` it checks
  that the glossary's terms are the words the app shows, and that each listing uses
  them; what a string claims is `copy-review`'s facts check. The privacy text is not
  compared here.
- **Prices are `price-sync`'s.** This skill reports a pricing line that differs between the
  profile and its translation, and hands everything else about prices over.
- **A fixed source is not a fixed store.** Correcting hub files changes nothing a buyer sees
  until the deliver skills send them; say so in the report.
