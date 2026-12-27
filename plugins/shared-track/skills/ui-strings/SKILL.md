---
name: ui-strings
description: >-
  Write the source-language text inside an app — buttons, menus, labels, screen titles,
  empty states, error messages, confirmations, onboarding, notifications, settings,
  permission prompts (`NS*UsageDescription`, Android rationale) and accessibility labels —
  so a user knows what each control does and what to do next, and so every string can be
  translated without breaking. Use when the user wants the app's interface text written,
  reviewed or made consistent, says a message or button is unclear, asks for better error
  messages or empty states, or "תנסח את הטקסטים באפליקציה", "הכפתורים לא ברורים",
  "הודעות שגיאה", "מיקרוקופי", "תעבור על הטקסטים בממשק". It does not translate (that is
  `localization-i18n` for Xcode, `android-localization` for Android, `capacitor-localization`
  for Capacitor) and does not write store listings or an app's page
  (`store-metadata-writer`, `page-copy`).
---

# UI strings — the words the user reads while using the app

A store listing is read once, by someone deciding. Interface text is read every day, by
someone in the middle of doing something. It has one job: tell them what a control does, or
what just happened and what to do now — in as few words as that takes, and no fewer.

This skill writes the **source language** (usually English). Translation is the next skill's
job, and it can only translate well what was written to be translated.

## Prerequisites

- **Tools:** none beyond Claude Code. `writing-style`'s `measure_copy.py` (writing-track; Python
  3, standard library) reads `.xcstrings` and `.json` string files for the pass at the end.
- **Credentials:** none.
- **Hub (`$APP_HUB`):** optional — `<slug>/profile.md` holds the product's own terms and its
  hard rules; `$APP_HUB/PRODUCT.md` the voice. Without a hub, the repo's `README.md` and the
  strings already shipped set the terms.
- **Other tracks:** `writing-style` and `copy-review` (writing-track) — the pass and the
  review at the end; `localization-i18n` (apple-track), `android-localization`
  (android-track) and `capacitor-localization` (capacitor-track) translate what this skill
  writes; `app-store-review-compliance` (apple-track) judges whether a permission prompt
  will pass review.

## Where the strings live

| Platform | Source strings | Notes |
|---|---|---|
| Apple (Swift / SwiftUI) | `*.xcstrings` (String Catalog), older `Localizable.strings` | permission prompts in `Info.plist` / `InfoPlist.xcstrings` |
| Android | `res/values/strings.xml`, plurals as `<plurals>` | rationale text shown before a runtime permission request |
| Capacitor / web | the project's i18n files (`i18n/*.json`, `locales/*.json`) or strings in JS and HTML | `capacitor-localization` finds hard-coded ones |
| Tauri / web desktop | the frontend's i18n files | same as web |

Find them before writing: a string written into code instead of the catalog is a string no
translator will ever see.

## Workflow

### 1. Read before writing
1. **`writing-style`** (writing-track), Parts A and C — the craft every string is written to.
2. The project's **voice** (`PRODUCT.md`) and the app's **terms** (`profile.md`, `README.md`):
   what the product calls its own things.
3. **The app itself**, screen by screen, when it can be run — a string is judged where it
   appears, beside the control it labels. When it cannot, read the views that use each key.

### 2. Inventory, then a glossary
List the strings by screen and by type (below). Then write a short **glossary**: one word for
each concept, used everywhere — *delete* or *remove*, *project* or *document*, *sync* or
*back up*, never both. Two words for one thing make the user wonder whether they are two
things. Keep the glossary beside the catalog (a comment block, or `strings-glossary.md` in
the repo) so the translators and the next change use it too. It is the source-language
word list only: what each term is called in another language is `translate-copy`'s
glossary, which is seeded from these strings.

### 3. Write each string to its type

- **Buttons and menu items** — a verb, the action they perform: *Save*, *Export PDF*,
  *Delete project*. Not *OK* when the button does something specific; not *Yes / No* in a
  dialog — repeat the action (*Delete* / *Cancel*).
- **Titles and labels** — the noun the user would use: *Backups*, not *Backup management*.
- **Errors** — what happened, in the user's terms; why, if it helps; what to do now. *"The
  file couldn't be saved because the disk is full. Free some space and try again."* Never a
  code alone, never blame (*"You entered an invalid…"*), never *"Something went wrong"* when
  the app knows what went wrong. An error code may follow, for support.
- **Empty states** — what will appear here, and the one action that fills it: *"No snippets
  yet. Create one to paste it anywhere."*
- **Confirmations for destructive actions** — name what will be lost and whether it can be
  undone: *"Delete 'Draft 3'? This can't be undone."* — with the action on the button.
- **Permission prompts** — what the app does with the access, in a sentence the user can
  check: *"Used to scan documents with the camera. Photos stay on this device."* Apple
  rejects vague purpose strings; the prompt must match what the app actually does.
- **Onboarding** — one idea per screen, each tied to something the user will do next. Skip
  what the interface already shows.
- **Notifications** — the news first, the app's name is already shown: *"Backup finished: 312
  files"*, not *"BackupApp: Your backup has finished successfully!"*
- **Settings** — the label says what the switch turns on; a one-line description says the
  consequence when it is not obvious.
- **Accessibility labels** — what the control does, for a control with no visible text (an
  icon button): *"Share"*, not *"Share button"* (the system adds the role).

Never put a price in a string: a price comes from the store at runtime, formatted per
storefront.

### 4. Make every string translatable
- **No concatenation.** *"Delete " + name + "?"* cannot be reordered by a language that needs
  the name elsewhere. One string with a placeholder: *"Delete %@?"*
- **Plurals through the platform** (String Catalog plural variants, `<plurals>`, ICU) — never
  `"\(n) file(s)"`. Hebrew, Arabic and Polish have more forms than English.
- **A comment for every string whose meaning is not obvious out of context**: what the
  placeholder holds, whether *Open* is a verb or an adjective, where it appears.
- **Room to grow.** German and French run about a third longer than English; a label that
  only just fits will not fit. Avoid text inside images.
- **Direction.** In a right-to-left language, a placeholder holding a Latin name or a number
  must not scramble the sentence — leave the isolation to the platform's formatting, not to
  hand-inserted marks.

### 5. Run the pass, show the diff
Run `writing-style`'s pass over what changed, `measure_copy.py` included where the files are
`.xcstrings` or `.json`. Then show the user before and after, string by string, grouped by
screen — not the whole catalog.

Then **`copy-review`** (writing-track), kind *in-app strings*: the cold read, a screen at a
time — what each control does, what just happened, what to do now. For the first wording of
an interface it recommends another model's read, and waits for the user. Fix here what it
returns; it rewrites nothing.

### 6. Hand off the translation
New or changed source strings go to `localization-i18n` (Xcode), `android-localization`
(Android) or `capacitor-localization` (Capacitor). Mark the changed keys so no stale
translation survives a changed meaning.

## Report

Given after the diff is shown and the translation is handed off, in the conversation, in
the user's language.

- **Read** — the string files found (the catalog, `strings.xml` or i18n file, at the
  repo's commit), `PRODUCT.md`, the profile or README for the terms, and which screens
  were seen running and which were read from the views.
- **Wrote** — the keys whose values changed, by screen; the glossary (a comment block or
  `strings-glossary.md`); comments added for translators; any code touched, with the
  user's yes.
- **Decided** — the one word kept for each concept and the word dropped; each string
  rewritten for its type (an error, a destructive confirmation, a permission prompt) and
  what was unclear before.
- **Sources** — each string: the view and control it labels; each error and permission
  prompt: the code path behind it, so the text says what the app does.
- **Open** — strings still hard-coded or concatenated; behaviour a string describes that
  the code lacks (the owner); changed keys awaiting translation; prompts not yet
  checked by `app-store-review-compliance`.

The same entry is appended to `<slug>/content-log.md` in the hub, or to `CONTENT-LOG.md`
at the root of the app's repo when there is no hub.

## Boundaries

- **Changes string values, not behaviour.** Renaming a key, moving a hard-coded string into
  the catalog or adding a plural variant touches code: say so, and do it only with the
  user's yes.
- **Does not translate.** It writes the source; the localization skills translate it.
- **Does not decide what a feature does.** A string that describes behaviour the app does not
  have is a question for the owner, not a sentence to polish.
- **Does not judge review compliance.** A permission prompt is written honestly here and
  checked by `app-store-review-compliance` (apple-track).
- **Does not write the listing or the app's page.** `store-metadata-writer` and `page-copy`
  do, and their terms should match this glossary.
