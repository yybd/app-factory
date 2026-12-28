---
name: capacitor-localization
description: >-
  Audit and manage the in-app localization of an app whose UI strings live in its web
  layer — JavaScript, HTML or one JSON catalog per language — rather than in .strings,
  .xcstrings or strings.xml: Capacitor, Tauri, React Native, a Windows app with a web
  view. Use whenever such an app needs a language checked, added or fixed, when a
  screen shows the wrong language or an empty label, when asked to find untranslated or
  hardcoded UI text, or when handling RTL in a bilingual app ("שפה לא נכונה", "תרגום
  באפליקציה"). It finds the failure this architecture hides: a lookup that falls back
  instead of failing, so a missing translation ships silently as the wrong language. For
  an Xcode project whose strings really are in String Catalogs, use apple-localization
  instead — that skill has nothing to work on here. It covers the web layer's strings;
  native Apple localization is apple-localization's job.
---

# Capacitor Localization — strings that live in the web layer

> **Conversational language:** talk to the user — questions, summaries, reports — in the `conversational language` set in the hub `DATA.md` (`$APP_HUB/DATA.md`); fall back to the language the user writes in if it is unset. This sets the *conversation* language only.

## Prerequisites

- **Tools:** none beyond Claude Code — `scan_web_strings.py` is stdlib Python 3.
- **Credentials:** none.
- **Hub (`$APP_HUB`):** optional — only the conversational language from `DATA.md`;
  falls back to the language the user writes in.
- **Other tracks:** `ui-strings` (shared-track) for the source-language wording;
  **writing-track is required** for adding a language: `translate-copy` for what each
  string says in the other languages, and `writing-style` for the pass over them; `app-identity` (shared-track)
  for the app's name; `apple-localization` (apple-track) for `.xcstrings` and Info.plist keys;
  `android-localization` (android-track) for the Android shell's `strings.xml`.

## Which apps this covers

Any app whose words are in its web layer, whatever the shell around it. The name says
Capacitor because that was the first; it is the localization skill for:

| Shell | Where the strings usually are | How to scan |
|---|---|---|
| Capacitor | inline `{ he: …, en: … }` pairs in JS, paired HTML spans | the default scan |
| Tauri, a Windows app with a web view | one JSON catalog per language (`src/locales/en.json`) | `--catalogs` |
| React Native, any i18next project | the same, often `<lang>/translation.json` | `--catalogs` |

`ui-strings` hands its changed keys here for all of them, and this skill hands the
meaning to `translate-copy`. What the native side still holds — the app's name, a
permission string, an installer's text — is not here: the name is `app-identity`'s, and
an installer's strings are translated where the installer is built.

## Why this exists as its own skill

A Capacitor app has native shells, and it is tempting to look for strings in them.
They are not there. In one measured app: `strings.xml` holds **four lines** of plumbing
(app name, activity title, package, url scheme), there are **no** `.strings` or
`.xcstrings` files at all, and every user-facing word is in JavaScript object
literals and paired HTML spans. `apple-localization` — built on String Catalogs and
Swift scanning — would report a clean bill of health on an app with no
localization at all.

The app's name on the native surface (the launcher label, `CFBundleDisplayName`,
the Play title) is owned by **`app-identity`**, not here; the rest of the native text
is `apple-localization`'s and `android-localization`'s.

## The failure this architecture hides

The usual lookup is a fallback:

```js
function t(key) {
  const e = typeof key === 'string' ? T[key] : key;
  return e ? (e[S.lang] || e[DEFAULT]) : '';    // ← a missing language is NOT an error
}
```

A key with no entry for the current language does not throw, does not warn, does
not render empty. It renders **the default language, to a reader of another one**,
forever. Nothing in the build, the tests or the store review will catch it. That is
the first thing to scan for.

## Scan

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/capacitor-localization/scripts/scan_web_strings.py <web-source-dir>
```

It discovers the app's languages from its own translation tables; `--langs a,b`
overrides. The examples below use `he` and `en`; the pattern is the same for any pair.

It reports four kinds, ranked:

| finding | what it means |
|---|---|
| **missing `<lang>`** | a `{ he: …, en: … }` pair lacking a language — ships the fallback silently |
| **`lbl-<primary>` with no `lbl-<secondary>` sibling** | see below — the label *disappears*, it does not fall back |
| **identical across languages** | same text in both; sometimes deliberate (a proper name), often untranslated |
| **hardcoded** | a literal in the primary script outside any language pair — heuristic, judge each |

**One JSON catalog per language** is the other shape, and it has the same silent
fallback (the library returns the source language for a missing key):

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/capacitor-localization/scripts/scan_web_strings.py --catalogs <locales-dir> --source en
```

It reports a key **missing** or **empty** in a language, a **placeholder** (`{{name}}`,
`{count}`, `%s`) that differs from the source's, text **identical** to the source, and a
key that is **extra** — left behind after the source dropped it.

`--no-hardcoded` skips the heuristic pass when you only want the hard findings.
Exit code is non-zero when anything is found, so it works as a gate.

## The two HTML patterns, and why only one direction is a bug

Both are deliberate; telling them apart is the whole job:

```html
<!-- SWAP: one replaces the other -->
<span class="lbl-he">כרטיס ברכה</span><span class="lbl-en">Greeting Card</span>

<!-- STACKED: an English subtitle shown under Hebrew, in both languages -->
<div class="brand">שם המוצר<span class="lbl-en">Product Name</span></div>
```

The CSS is what decides (the primary language here is `he`, the secondary `en`):

```css
body.lang-en .lbl-he            { display: none; }    /* hides EVERY primary label */
body.lang-en .lbl-he ~ .lbl-en  { display: inline; }  /* only a SIBLING replaces it */
```

So a primary label whose sibling is missing **vanishes in the secondary language** —
an empty label, not a fallback. A bare secondary label, by contrast, is the stacked
pattern and is correct. Flagging it would bury the real finding in noise, so the scanner checks
**siblinghood, not proximity** — the next element's own `lbl-en` sits a few dozen
characters away and would otherwise mask a genuinely broken pair.

## Adding a language

**The meaning is `translate-copy`'s (writing-track); the JS tables and the HTML pairs are
this skill's.** Hand it the strings with their keys, where each appears, the limits (placeholders and HTML that must survive, the shape of the slot) and the languages;
it writes each from the meaning against the app's glossary and returns it, and this skill
places what comes back.

**`writing-track` is required for this step.** When `translate-copy` is not available in the session, stop here and say so: the track is enabled for this repo (`factory-setup`) and the step is run again. Nothing is translated without it.

**A changed source string is translated again.** `ui-strings` names in its report the
keys whose source it changed. Their old translations still parse and are wrong, and no
scan can see that: take the list from the report and hand those keys to `translate-copy`
with the new source. The result is a draft until the owner, or a reader of that
language, has seen it.

1. Extend every pair in the JS tables, or add the keys to every catalog; the scanner
   tells you which ones you missed.
2. Extend the HTML swap pairs, or move to a `data-i18n` key if a third language
   makes the span-pair pattern unwieldy — two languages are its comfortable limit.
3. Check the **direction**: `document.documentElement.lang` and `dir` must follow
   the choice, and per-field `dir` where the content language differs from the UI
   (a Hebrew card composed in an English UI, and the reverse).
4. Fonts: a language whose script has no bundled face falls back to a system font
   and looks foreign to the design. Check which fonts the app ships.
5. Run `writing-style` over the new locale — completeness is not correctness.

## Report

Given when the scan, or the language being added, is finished, in the conversation and in
the user's language. The same entry is appended to `<slug>/content-log.md` in the hub, or
`CONTENT-LOG.md` at the root of the app's repo when there is no hub.

- **Read** — the folder scanned and its commit, the languages `scan_web_strings.py` found in
  the app's own tables (or `--langs`), its count for each of the four kinds, and the CSS
  rules that decide swap from stacked.
- **Wrote** — each JS table entry and each `lbl-<lang>` span pair extended, by file and key
  or line; a `lang` / `dir` change; or nothing, when it only reported.
- **Decided** — each `identical` or `hardcoded` candidate ruled deliberate and why (a proper
  name, a stacked subtitle), span pairs kept or moved to `data-i18n`, which language is the
  fallback.
- **Sources** — for each string added: its key, the default-language string it was written
  from, and the glossary term it follows where the app keeps one. For each finding: the file
  and line.
- **Open** — pairs still lacking a language, primary labels that vanish for want of a sibling,
  wording owed by `ui-strings` or the owner's review, direction and fonts not checked in the
  new language, native labels that belong to `app-identity`.

## Boundaries

- **The strings that live in JavaScript and HTML.** Native Apple localization —
  `.xcstrings`, `Localizable.strings`, Info.plist keys — is `apple-localization`'s, and
  Android's `strings.xml` is `android-localization`'s.
- **It does not decide what a string says.** It finds what is missing, untranslated or
  hardcoded, and places the strings; the source wording is `ui-strings`' (shared-track),
  and the meaning in every other language is `translate-copy`'s (writing-track).

## Related skills
- `app-identity` (shared-track) — owns the native display name and the store names.
- `ui-strings` (shared-track) — the source-language wording.
- `translate-copy` (writing-track) — what each string says in the other languages.
- `writing-style` (writing-track) — the parity and craft pass over the text itself.
- `android-localization` (android-track) — the Android shell's `strings.xml`.
- `capacitor-bug-flow-review` — the QA counterpart for the same web layer.
- `apple-localization` — the Xcode/String-Catalog skill this one replaces for
  Capacitor apps.
