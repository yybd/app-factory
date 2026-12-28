# The platform rule files — what they are, and how to keep them

One writer decides **what a string says**: the term, the action, the consequence. A
platform decides **its form**: which letters are capital, where a full stop goes, what an
alert's button is called, what a permission request must contain. That second half is
three files, one per platform, and nothing else in the factory repeats what they hold.

| File | Platform | Strings live in |
|---|---|---|
| [apple.md](apple.md) | iOS, iPadOS, macOS (Swift, SwiftUI) | `*.xcstrings`, `Localizable.strings`, `Info.plist` / `InfoPlist.xcstrings` |
| [android.md](android.md) | Android (Material) | `res/values/strings.xml`, `<plurals>` |
| [windows.md](windows.md) | Windows (Fluent) | the app's resource or i18n files |

The writer reads only the files of the platforms the app runs on.

**A web, Capacitor or Tauri app** follows the platform its window appears on. When one
string file serves several platforms, it cannot be capitalised two ways: the brief records
which convention the shared file follows, and the default is sentence case, because
Android and Windows ask for it everywhere and Apple lets an app choose a style per element
as long as it is kept. Strings the system itself shows — an Apple purpose string, an
Android rationale — always follow their own platform's file.

**Linux has no file here.** Its desktops do not share one guideline — GNOME's and KDE's
differ — and an app built for all of them cannot follow both. A Linux window uses the
convention the brief records for the shared string file.

## Every file has the same eight sections, in this order

1. **Capitals and full stops** — per element.
2. **Buttons and menus.**
3. **Alerts and dialogs.**
4. **Errors and empty screens.**
5. **Permission requests** — what the system shows, and what the app must supply.
6. **Purchases** — what a purchase screen must say.
7. **This platform only** — who "we" is, the verb for a touch, what has no counterpart.
8. **Sources, and when they were read.**

## How sure each line is

- **documented** — the platform's own guideline says it. It is a rule.
- **house** — the platform is silent or allows a choice, and this is ours. It can change.
- **not established** — figures that circulate without a study behind them: how many
  characters a notification shows, how much longer German runs, which wording raises
  opt-in. None is written as a rule. A length is checked on the device, in the longest
  language the app ships.

## How to maintain them

- **A platform changed its guideline:** edit that file, in its section, and update the
  date in section 8.
- **App Review, Play or certification refused a string:** add the rule to section 5 or 6
  of that platform's file, with the guideline number and the date.
- **The owner corrected a string:** the writer asks whether it is one string or a rule
  (its step 7). A rule about a platform's form goes here; a rule about wording goes to
  `writing-style`'s `human-voice.md` reference; a term goes to the glossary.
- **A new platform:** a file with the same eight sections, a row in the table above and a
  row in the writer's "Platforms" table.
- **Removing one:** delete the file and its two rows.
- **What does not go here:** how a sentence is built (`human-voice.md`), how a kind of
  product sounds (`voice-families.md`), translation (`translate-copy` and the platform's
  localization skill), whether a permission is justified at all
  (`app-store-review-compliance`, `play-store-compliance`).

## The three platforms side by side

For orientation only; the files are the authority.

| | Apple | Android | Windows |
|---|---|---|---|
| Buttons | Title Case, no full stop | Sentence case | First word capital |
| Titles, labels, menu items | the app chooses one style per element and keeps it | Sentence case | First word capital |
| A single sentence in a dialog | full stop | no full stop | full stop |
| "We" for the app | avoid | not stated | use it |
| Alert button for a specific action | the verb, never OK | not read | the action, specific |
| The cancelling button | always "Cancel" | not read | the safe choice, stated |
| Touch verb | tap (click on a Mac) | tap | select |
