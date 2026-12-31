---
name: ui-strings
description: >-
  Write the source-language text inside an app — buttons, menus, labels, screen titles,
  empty states, error messages, confirmations, onboarding, notifications, settings,
  permission prompts (`NS*UsageDescription`, Android rationale) and accessibility labels —
  so a user knows what each control does and what to do next, in the form each platform
  asks for, and so every string can be translated without breaking. Use when the user wants the app's interface text written,
  reviewed or made consistent, says a message or button is unclear, asks for better error
  messages or empty states, or "תנסח את הטקסטים באפליקציה", "הכפתורים לא ברורים",
  "הודעות שגיאה", "מיקרוקופי", "תעבור על הטקסטים בממשק". It does not translate (that is
  `apple-localization` for Xcode, `android-localization` for Android, `capacitor-localization`
  for Capacitor) and does not write store listings or an app's page
  (`store-metadata-writer`, `page-copy`).
---

# UI strings — the words the user reads while using the app

A store listing is read once, by someone deciding. Interface text is read every day, by
someone in the middle of doing something. It has one job: tell them what a control does, or
what just happened and what to do now — in as few words as that takes, and no fewer.

This skill writes the **source language** (usually English). Translation is the next skill's
job, and it can only translate well what was written to be translated.

## The platforms

What a string says is decided once. Its form — capitals, full stops, what an alert's
button is called, what a permission request must contain — is the platform's, and each
platform's rules are in one file. They are the only place those rules are written; read
the file of each platform the app runs on before writing a string for it.

| Platform | Rule file | Who translates | Who judges compliance |
|---|---|---|---|
| iOS, iPadOS, macOS | [references/apple.md](references/apple.md) | `apple-localization` | `app-store-review-compliance` |
| Android | [references/android.md](references/android.md) | `android-localization` | `play-store-compliance` |
| Windows | [references/windows.md](references/windows.md) | `capacitor-localization`, when the strings are in the app's web layer (Tauri and the like) | — |

The three files share one structure, and [references/platforms.md](references/platforms.md)
says what it is, how sure each line is, what a web or cross-platform app follows, and how
to change a rule, add a platform or remove one. **The platforms disagree** — Apple
capitalises a button's every word and avoids "we"; Android and Windows do neither, and
Windows uses "we" — so a string is not finished until it is checked against the file of
the platform it appears on.

## Prerequisites

- **Tools:** none beyond Claude Code. `writing-style`'s `measure_copy.py` (writing-track; Python
  3, standard library) reads `.xcstrings` and `.json` string files for the pass at the end.
- **Credentials:** none.
- **Hub (`$APP_HUB`):** optional — `<slug>/profile.md` holds the product's own terms and its
  hard rules, and its `Voice family`; `$APP_HUB/PRODUCT.md` may add a voice card of the project's own. Without a hub, the repo's `README.md` and the
  strings already shipped set the terms.
- **Other tracks:** `writing-style` and `copy-review` (writing-track) — the pass and the
  review at the end; `apple-localization` (apple-track), `android-localization`
  (android-track) and `capacitor-localization` (capacitor-track) translate what this skill
  writes; `app-store-review-compliance` (apple-track) and `play-store-compliance`
  (android-track) judge whether a permission request or a purchase screen will pass
  review.

## Where the strings live

| Platform | Source strings | Notes |
|---|---|---|
| Apple (Swift / SwiftUI) | `*.xcstrings` (String Catalog), older `Localizable.strings` | permission prompts in `Info.plist` / `InfoPlist.xcstrings` |
| Android | `res/values/strings.xml`, plurals as `<plurals>` | rationale text shown before a runtime permission request |
| Capacitor / web | the project's i18n files (`i18n/*.json`, `locales/*.json`) or strings in JS and HTML | `capacitor-localization` finds hard-coded ones |
| Tauri / web desktop, React Native | the frontend's i18n files, usually one JSON catalog per language | `capacitor-localization --catalogs` compares them |

Find them before writing: a string written into code instead of the catalog is a string no
translator will ever see.

## Workflow

### 1. Read before writing
1. **`writing-style`** (writing-track), Parts A and C, and its `human-voice.md` reference —
   the craft every string is written to, and the patterns to look for.
2. **The voice card.** The app's voice family is the `Voice family` line in its profile;
   the card is in `writing-style`'s `voice-families.md` reference. Inside an app the card
   decides little and one thing matters: how much of the product's manner survives where
   the user is in the middle of a task. The answer is almost none in an error, a
   confirmation or a permission request, and some in an empty screen or onboarding. A
   project's `PRODUCT.md` may replace or add a card.
3. The app's **terms** (`profile.md`, `README.md`): what the product calls its own things.
4. **The rule file of each platform** the app runs on (the table above).
5. **The app itself**, screen by screen, when it can be run — a string is judged where it
   appears, beside the control it labels. When it cannot, read the views that use each key.

### 2. The brief: inventory and glossary, and stop for the owner's yes
List the strings by screen and by type (below). Then write the brief and show it; nothing
is rewritten before the owner approves it.

- **Platforms**, and for a string file shared by several, which capitalisation it follows.
- **Glossary**: one word for each concept, used everywhere — *delete* or *remove*,
  *project* or *document*, *sync* or *back up*, never both. Two words for one thing make
  the user wonder whether they are two things. For each pair found in the app: the word
  kept, the word dropped, and why. The app's words lead: the listing and the app's page
  follow them. Where a listing or a page already written uses another word, that is a
  finding for the owner, and the word kept goes to the app's glossary.
- **Voice**: the family, and where in this app its manner is allowed to show.
- **What is wrong today**, by type: buttons that do not say what they do, errors that say
  nothing, confirmations that do not name what is lost, strings built from pieces,
  strings still in code.
- **Out of scope**: screens not seen, behaviour a string describes that the code lacks.

**One glossary per app.** With a hub it is `<slug>/glossary.md`, `translate-copy`'s
file: the source-language terms decided here are its first column, and the page and
store writers read the same file. Without a hub, keep the list beside the catalog (a
comment block, or `strings-glossary.md` in the repo) so the translators and the next
change use it too.

### 3. Write each string to its type

The examples below are in sentence case; the platform's file decides the capitals and
the full stops.

- **Buttons and menu items** — a verb, the result of pressing it: *Save*, *Export PDF*,
  *Delete project*. Not *OK* when the button does something specific; not *Yes / No* in a
  dialog — repeat the action (*Delete* / *Cancel*). The button that backs out is *Cancel*.
- **Titles and labels** — the noun the user would use: *Backups*, not *Backup management*.
- **Alerts** — only for what must interrupt: an uncommon action that cannot be undone, or
  a problem that needs a decision. The title says what happened or what is being asked,
  specifically; never *Error*, never a code. If the title and the buttons are clear,
  there is no second sentence.
- **Errors** — shown beside the problem. What happened, in the user's terms; why, if it
  helps; what to do now. *"The
  file couldn't be saved because the disk is full. Free some space and try again."* Never a
  code alone, never blame (*"You entered an invalid…"*), never *"Something went wrong"* when
  the app knows what went wrong, and no *"Oops"*. Say the fix, not the fault: *"Choose a
  password with at least 8 characters"*, not *"That password is too short"*. An error
  code may follow, for support.
- **Empty states** — what will appear here, and the one action that fills it: *"No snippets
  yet. Create one to paste it anywhere."*
- **Confirmations for destructive actions** — name what will be lost and whether it can be
  undone: *"Delete 'Draft 3'? This can't be undone."* — with the action on the button.
- **Privacy notes** — name the data and where it stays: *"Your recordings and
  transcripts stay on your Mac."* The promise is no wider than what the code does: an app
  that downloads a model or checks a licence does go online.
- **Permission requests** — one complete, active sentence that says what the app does with
  the access, which the user can check: *"The app uses the camera to scan documents."*
  Not *"…is needed for a better experience"*, and not an instruction (*"Turn on camera
  access"*). It must match what the code does. On Android the text is a rationale of our
  own, shown when the feature is used, and a second string is needed for the refused
  state: what does not work, and where to turn it on.
- **Purchase screens** — what the buyer gets for the price, before the button; whether it
  is paid once or renews; a way to restore a purchase. The price itself is never a
  string. What else a subscription screen must state is the store's rule, checked by the
  compliance skill.
- **Onboarding** — one idea per screen, each tied to something the user will do next. Skip
  what the interface already shows.
- **Notifications** — the news first, the app's name is already shown: *"Backup finished: 312
  files"*, not *"BackupApp: Your backup has finished successfully!"*
- **Settings** — the label says what the switch turns on; a one-line description says what
  happens when it is on, and the reader infers the rest. To send the user to a setting,
  give a button, not directions.
- **Accessibility labels** — what the control does, for a control with no visible text (an
  icon button): *"Share"*, not *"Share button"* (the system adds the role).

Never put a price in a string: a price comes from the store at runtime, formatted per
storefront.

**Every string stands alone.** The user meets it with no paragraph before it, so what it
is about is named inside it. The rule and its check are in `human-voice.md`, §3.

**A control quoted inside a sentence is spelled as it is on screen today.** Search the
catalog for every quoted name: a hint that said *"Don't Send This Part"* outlived the
label, which had become *"Don't send"*.

### 4. Make every string translatable
- **No concatenation.** *"Delete " + name + "?"* cannot be reordered by a language that needs
  the name elsewhere. One string with a placeholder: *"Delete %@?"*
- **Plurals through the platform** (String Catalog plural variants, `<plurals>`, ICU) — never
  `"\(n) file(s)"`. Hebrew, Arabic and Polish have more forms than English.
- **A comment for every string whose meaning is not obvious out of context**: what the
  placeholder holds, whether *Open* is a verb or an adjective, where it appears.
- **Room to grow.** Other languages run longer than English, and by how much is not a
  number to rely on: a label that only just fits in English is looked at on the device in
  the longest language the app ships. Avoid text inside images.
- **Whole sentences, one string each.** A sentence split across two strings, or a word
  reused in two places with two meanings (*Open* the verb and *Open* the state), cannot
  be translated correctly.
- **No abbreviations** in an app that is translated.
- **Direction.** In a right-to-left language, a placeholder holding a Latin name or a number
  must not scramble the sentence — leave the isolation to the platform's formatting, not to
  hand-inserted marks.

### 5. Run the passes
Run `writing-style`'s pass over what changed, `measure_copy.py` included where the files are
`.xcstrings` or `.json`. Then check each changed string against **its platform's file**:
capitals, full stops, the alert's button titles, "we", the touch verb.

Then **`copy-review`** (writing-track), kind *in-app strings*: the cold read, a screen at a
time — what each control does, what just happened, what to do now. For the first wording of
an interface it recommends another model's read, and waits for the user. Fix here what it
returns; it rewrites nothing.

### 6. Show it, and get it approved
Show the owner before and after, string by string, grouped by screen — not the whole
catalog — each with the control it labels and, where the app can be run, the screen
itself. **Ask which language to show**: the source, or a review copy in the owner's own
language beside it. A review copy is a reading aid; it is never the app's translation and
is not written into the catalog. Then wait: strings the owner has not seen are not
finished.

### 7. Every correction is asked one more question
When the owner corrects a string, fix it, check it again, and ask: **is this one string,
or a rule?** A correction that would apply to the next app is written down where it
belongs, in the same turn:

- how a sentence is built → `writing-style`'s `human-voice.md` reference;
- how this kind of product sounds → its voice card;
- a platform's form → that platform's rule file;
- a term → the glossary;
- this process → this file.

A line for a skill or its references is changed only in a checkout of `app-factory`, the
repo these plugins come from (`$APP_FACTORY` when set), by its
`docs/maintenance/4-changing-a-skill.md`. No checkout: put the rule in the report. Never
edit the installed copy; an update replaces it.

Say which file was changed, that the rule waits in the report, or that the correction was
about this string only.

**Then look for the same fault in the rest of the app**, in the same turn and without
being asked: one corrected string is a sample. Read the whole catalog, every language
beside its source, and check in the code which strings are still shown, so that text on
a removed screen does not fill the list. Show what was found as one table, today's text
beside the proposed one, and change it after the owner's yes. The same holds in an update
run, which otherwise leaves untouched strings alone: that yes adds those strings to the run. A fault
that is only in a translation goes on the table too, without a wording of yours, and is
handed to the localizer in step 8.

A string changed after the store screenshots were taken may be in one of them: name it
under Open.

### 8. Hand off the translation
New or changed source strings go to `apple-localization` (Xcode), `android-localization`
(Android) or `capacitor-localization` (any web layer: Capacitor, Tauri, React Native, a
Windows app with a web view), and so do the translations step 7 found faulty. Mark the changed keys so no stale
translation survives a changed meaning.

## Report

Given after the strings are approved and the translation is handed off, in the conversation, in
the user's language.

- **Read** — the string files found (the catalog, `strings.xml` or i18n file, at the
  repo's commit), the voice card, the profile or README for the terms, the platform rule
  files, and which screens were seen running and which were read from the views.
- **Approved** — the brief, and the strings as shown, in which language; or that they are
  still waiting to be seen.
- **Wrote** — the keys whose values changed, by screen; the glossary (a comment block or
  `strings-glossary.md`); comments added for translators; any code touched, with the
  user's yes.
- **Decided** — the one word kept for each concept and the word dropped; each string
  rewritten for its type (an error, a destructive confirmation, a permission prompt) and
  what was unclear before.
- **Sources** — each string: the view and control it labels; each error and permission
  prompt: the code path behind it, so the text says what the app does.
- **Open** — strings still hard-coded or concatenated; behaviour a string describes that
  the code lacks (the owner); changed keys awaiting translation; store screenshots
  that show a changed string, for the skill that captures them; prompts not yet
  checked by `app-store-review-compliance` or `play-store-compliance`;
  a rule waiting to be added to the factory.

The same entry is appended to `<slug>/content-log.md` in the hub, or to `CONTENT-LOG.md`
at the root of the app's repo when there is no hub.

## Boundaries

- **Changes string values, not behaviour.** Renaming a key, moving a hard-coded string into
  the catalog or adding a plural variant touches code: say so, and do it only with the
  user's yes.
- **Does not translate.** It writes the source; the localization skills translate it.
- **Does not decide what a feature does.** A string that describes behaviour the app does not
  have is a question for the owner, not a sentence to polish.
- **Does not judge review compliance.** A permission request and a purchase screen are
  written honestly here and checked by `app-store-review-compliance` (apple-track) or
  `play-store-compliance` (android-track).
- **A platform's rules are in its rule file, and only there.** A rule learned in a run is
  added to that file, not to this one.
- **Does not write the listing or the app's page.** `store-metadata-writer` and `page-copy`
  do, and their terms should match this glossary.
