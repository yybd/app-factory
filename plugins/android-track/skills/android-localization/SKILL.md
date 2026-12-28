---
name: android-localization
description: >-
  Audit and manage the in-app localization of an Android project — the strings in
  `res/values*/strings.xml` (strings, plurals, string-arrays) across every locale, NOT the
  Google Play listing. Use when the user wants to translate the app's UI or add a language
  ("תתרגם את האפליקציה לאנדרואיד", "תוסיף עברית", "strings.xml"), check that every locale
  has every key, find untranslated, empty or hardcoded text, fix plurals, format arguments
  or apostrophes that break the build, set up the per-app language setting (Android 13+),
  or handle RTL. In a Capacitor, Tauri or React Native shell it covers the native layer
  only — launcher label, notification and permission text, the language list — and says
  where the rest lives. It does NOT write the Play listing per language
  (play-store-metadata) or the source wording (ui-strings).
---

# Android localization — strings.xml in every language

> **Conversational language:** talk to the user — questions, summaries, reports — in **the language the user writes in** — unless a `conversational language` is set in the hub `DATA.md` (`$APP_HUB/DATA.md`), which overrides it. This sets the *conversation* language only — content/deliverables follow the app's target locales.

On Android a missing translation is not an error. The app falls back to the default
`values/` text, so a screen half in English ships without a warning. A wrong format
argument is worse: it crashes when the string is formatted, in that language only. This
skill finds both before a user does.

## Prerequisites

- **Tools:** none beyond Claude Code; `scripts/scan_android_strings.py` is stdlib Python 3.
  Gradle and the Android SDK only to run lint and see the app.
- **Credentials:** none.
- **Hub (`$APP_HUB`):** optional — only the conversational-language default in `DATA.md`,
  and `<slug>/profile.md` for the languages the app claims.
- **Other tracks:** `ui-strings` (shared-track) writes the source-language wording;
  **writing-track is required** for the translation step: `translate-copy` decides what
  each string says in the other languages, and `writing-style` is the pass over added or
  translated strings;
  `app-identity` (shared-track) owns the app's name, the launcher label included;
  `capacitor-localization` (capacitor-track) owns the web layer of a Capacitor app.

## First: is the text even here?

Most Android apps built from a web or JavaScript codebase keep **four lines** in
`strings.xml` — the app name, an activity title, a package name, a URL scheme — and every
word the user reads in the web or JavaScript layer. The scan says so when it finds a
Capacitor, Tauri or React Native project. Then:

- **The interface text** belongs to that layer: `capacitor-localization` for Capacitor; for
  Tauri and React Native, the frontend's own i18n files.
- **This skill still owns the native layer:** the text of notifications and permission
  rationales written in Kotlin or Java, and the per-app language list. The launcher label
  (`app_name`) is audited here like any key — a bilingual app whose label stays English in
  Hebrew is a finding — but what the app is called in each language is `app-identity`'s
  decision, and it writes it.

## Workflow

### 1. Audit
```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/android-localization/scripts/scan_android_strings.py <project-root>
```
It reads every module's `res/values*/` (any XML file there; `values-night`, `values-v21`
and other non-language folders are skipped) and reports:

| kind | what it means |
|---|---|
| `missing` · `extra` · `empty` · `untranslated`, and the keys whose source `ui-strings` changed (named in its report), which are translated again | a locale against the default: a key it lacks (shown in the default language), one only it has (never shown), an empty value, a multi-word value identical to the default; a string-array with a different number of items |
| `format` | a translation takes different arguments from its source (`%2$s` where the default has `%2$d`) — a crash or a wrong value when formatted |
| `plurals` | a `<plurals>` with no `other`, or without a category its language needs (Hebrew `two`, Russian `few` and `many`, Arabic six) |
| `escaping` | an apostrophe or quote aapt rejects or swallows; a value starting with `@` or `?` |
| `qualifiers` | one language in two folders: `values-iw` and `values-he`, `values-in` and `values-id` |
| `translatable` | a package name or URL scheme kept in `strings.xml` without `translatable="false"` |
| `locale-config` | languages that ship with no per-app language list, a list that misses one, a build filter (`resourceConfigurations`, `localeFilters`) that drops a folder from the APK |
| `code` · `unused` · `hardcoded` | a key used in code and never defined, a key never used, literal text in `Text("…")`, `setText("…")`, `android:text="…"` |

**Every line is a candidate.** A one-word value left the same may be a name on purpose; an
"unused" key may be built at run time (`getIdentifier`); a literal may be a debug screen.
When Gradle builds, `./gradlew lint` checks much of the same from the compiler's side
(`MissingTranslation`, `StringFormatMatches`, `MissingQuantity`): run both.

### 2. Decide the scope with the user
- **Which languages ship.** The folders that exist, the languages `profile.md` claims and the
  Play listing's languages should be one list; when they are not, that is a question for the
  owner, and a finding for `copy-audit`.
- **The default language.** `values/` is what every missing key falls back to. It must be
  complete, and it is usually English.
- **Hebrew's folder.** Keep `values-iw`: it is the code every Android version resolves. Fold a
  `values-he` beside it into it rather than keeping two copies.

### 3. Fix, in this order
1. **What breaks:** `format`, `escaping`, `code` (a key used and not defined fails the build).
2. **What shows the wrong language:** `missing`, `empty`, `hardcoded`. Move a literal into
   `values/strings.xml` and reference it (`stringResource(R.string.x)`, `getString`,
   `@string/x`) — that touches code, so say so and do it with the user's yes.
3. **Plurals.** Give each language every category it needs, and pass the count twice where
   the text shows it: `getQuantityString(R.plurals.x, n, n)` / `pluralStringResource(R.plurals.x, n, n)`.
   Never build "1 item" / "N items" with an `if`.
4. **`untranslated`**, then `extra` and `unused` — delete only after checking the key is not
   built at run time.
5. **The per-app language list.** On Android 13+, a list in `res/xml/locales_config.xml`
   (one `<locale android:name="…"/>` per shipped language, the default's included) and
   `android:localeConfig="@xml/locales_config"` on `<application>` make the app appear in
   Settings → Languages. Newer Android Gradle Plugin versions can generate it
   (`androidResources { generateLocaleConfig = true }`, with the default's locale in
   `res/resources.properties`); check the project's version before choosing. An in-app
   language picker goes through `AppCompatDelegate.setApplicationLocales` — a code change,
   with the user's yes.

### 4. Translate
**The meaning is `translate-copy`'s (writing-track); `strings.xml` is this skill's.** Hand
it the strings with their names, where each appears, the arguments and `<xliff:g>` spans
that must survive, and the languages. It writes each string from the meaning against the
app's glossary, cold-reads it, and returns it; this skill checks what comes back against
the rules below and writes the files.

**`writing-track` is required for this step.** When `translate-copy` is not available in the session, stop here and say so: the track is enabled for this repo (`factory-setup`) and the step is run again. Nothing is translated without it.

- **Keys stay identical** across locales; translate the value.
- **Arguments stay:** the same `%1$s`, `%2$d` in the same numbering, moved wherever the
  target language's word order needs them. With two or more arguments, use positional ones.
- **Escape** `'` as `\'`, `"` as `\"`, a leading `@` or `?` as `\@` / `\?`; a newline is `\n`.
- **Keep untranslatable spans** inside `<xliff:g id="…">` (a name, a code, a number format)
  as they are.
- **Length:** other languages run longer than English, by an amount that is not a number to rely on; a label that just fits in English
  will not.
- Every translation is a **draft for the owner to review**. Say so.

### 5. Right-to-left
- `android:supportsRtl="true"` on `<application>`.
- `start` / `end`, not `left` / `right`, in layouts (`paddingStart`, `layout_marginEnd`,
  `gravity="start"`); Compose mirrors on its own unless a layout forces `LayoutDirection.Ltr`.
- Icons that point a way (back, forward, send) need `android:autoMirrored="true"`.

### 6. See it
Turn on pseudolocales in the debug build (`pseudoLocalesEnabled = true` in the debug build
type), then pick **English (XA)** — every string lengthened and accented, so hardcoded and
clipped text stands out — and **Arabic (XB)** — the whole layout mirrored. Then run the app in
each real language. `android-run-device` puts a debug build on a device.

### 7. The pass
Run `writing-style` over every string added or translated, each language read on its own.
Show the owner the diff string by string, grouped by screen — not the whole file.

## Report

Given when the pass ends — after the audit alone, or after fixes and translations — in the
conversation and in the user's language. The same entry is appended to
`<slug>/content-log.md` in the hub, or `CONTENT-LOG.md` at the root of the app's repo when
there is no hub.

- **Read** — the modules and `res/values*/` folders scanned, at the app repo's commit; the
  scan's count per kind; `./gradlew lint`, if it ran; `profile.md` and its commit, for the
  languages the app claims.
- **Wrote** — each `values-<locale>/` file touched and the keys added, translated or fixed in
  it; `res/xml/locales_config.xml` or a Gradle setting; each Kotlin, Java or layout file a
  literal was moved out of.
- **Decided** — which languages ship and which is the default, a `values-he` folded into
  `values-iw`, each candidate left alone and why (a name kept identical, an "unused" key
  built at run time), an argument moved for the language's word order.
- **Sources** — for each translated string: its key, the `values/` string it was written
  from, and the glossary term it follows where the app keeps one. For a `format` or
  `plurals` fix: the default's arguments, or the categories that language needs.
- **Open** — translations still drafts until the owner reads them, keys a locale still lacks,
  a language not seen on a device or under the pseudolocales, code changes waiting for a
  yes, the web layer of a shell handed to `capacitor-localization`.

## Boundaries

- **The app's own strings, not the Play listing.** Title, descriptions and release notes per
  language are `store-metadata-writer`'s and `play-store-metadata`'s.
- **The native layer of a web or JavaScript shell, not its interface.** Capacitor's web layer
  is `capacitor-localization`'s.
- **Does not decide what a string says.** The source wording is `ui-strings`', the meaning
  in every other language is `translate-copy`'s, and the app's name is `app-identity`'s; this
  skill places the strings in `strings.xml` and keeps the locales complete.

## What's safe vs ask-first
Safe: the audit, adding missing keys, placing translations (marked as drafts), fixing
escaping and format arguments, adding `translatable="false"`. Ask first: moving literals out
of code, deleting "unused" keys, merging `values-he` into `values-iw`, adding the per-app
language list or a picker, changing the build's locale filter, and the final wording.

## Related skills
- `ui-strings` (shared-track) — the source-language text.
- `translate-copy` (writing-track) — what each string says in the other languages.
- `writing-style` (writing-track) — the pass over every string added or translated.
- `app-identity` (shared-track) — the app's name, in `app_name` and per locale.
- `capacitor-localization` (capacitor-track) — the web layer of a Capacitor app.
- `apple-localization` (apple-track) — the same job for an Xcode project.
- `play-store-metadata` — the listing per language.
- `android-run-device` — a debug build on a device, to see each language.
- `copy-audit` (writing-track) — whether the languages the app ships match what its profile
  and listing claim.
