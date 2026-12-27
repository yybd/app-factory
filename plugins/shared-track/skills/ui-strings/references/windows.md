# Windows — the form of a string in a Windows app

One of three platform rule files; their shared structure and how to maintain them is in
[platforms.md](platforms.md).

## 1. Capitals and full stops

All documented, in Microsoft's "Writing style" page for Windows apps.

- **Capitalise the start of every string** — every sentence, label and title — and proper
  nouns. Nothing else.
- **A full stop ends a full sentence** in a tooltip, an error message and a dialog. **No
  full stop** on a button, a radio button, a label or a checkbox.
- **Contractions** where they are natural.
- **No abbreviations in an app that is localised.**

## 2. Buttons and menus

- First word capital, no full stop (documented).
- *House:* a verb that names the result.

## 3. Alerts and dialogs

- A dialog interrupts: it is helpful and short, so the user can go back to what they were
  doing (documented).
- *House:* the buttons are the specific action and the safe choice, as on the other
  platforms. (The rest of the page's dialog section was not read.)

## 4. Errors and empty screens

All documented.

- **Never blame the user.** The app takes the responsibility.
- Say what went wrong as well as the app knows, what happens next, and a solution the
  user can really carry out. No unfamiliar terms.
- **The key point first**, no introduction: "Select filters to add effects to your image",
  not "If you want to add visual effects…".
- **Active voice**: "Restart the app to see your changes", not "The changes will be
  applied when the app is restarted".

## 5. Permission requests

A desktop app declares its capabilities in the package; the system asks for few of them
at run time. Where the app explains one, the rule is section 4's: what it is for, plainly.
(No Windows page on this was read.)

## 6. Purchases

A price is never a string. A non-game app on a PC may sell through the Store's purchase
API or a secure third-party one (Store policy 10.8.1); what the listing must say about a
purchase is in `store-metadata-writer`'s `microsoft.md` reference.

## 7. This platform only

- **"We" for the app, "you" for the user**: "We couldn't save your file to that
  location." Never "I" or "me" for the app (documented). **This is the opposite of
  Apple's rule.** A string shared by both platforms avoids the pronoun: "Couldn't save
  the file to that location."
- **"Select"**, which covers mouse, touch and keyboard. (From Microsoft's style guide;
  not re-read for this file.)
- The page describes the voice as warm and relaxed. The product's voice card decides how
  warm; the rules above hold either way.

## 8. Sources, and when they were read

**Opened and read on 2026-12-27:** Windows apps → Design → Writing style
(learn.microsoft.com/windows/apps/design/style/writing-style), to the start of its
dialogs section; Microsoft Store Policies 7.20, section 10.8.1.

**Not read:** the Microsoft Writing Style Guide; the rest of the dialogs section.
