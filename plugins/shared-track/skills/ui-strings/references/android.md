# Android — the form of a string in a Material app

One of three platform rule files; their shared structure and how to maintain them is in
[platforms.md](platforms.md).

## 1. Capitals and full stops

All documented, in Material 3's style guide (English).

- **Sentence case everywhere**: titles, headings, labels, menu items, navigation, app
  bars and buttons. Only the first word and proper or branded names are capitalised.
  **No Title Case.**
- **No full stop on a single sentence** in a label, a tooltip, a list item, the body of a
  dialog or a link. Full stops when there are several sentences, or one long one.
- **Contractions** are used; "do not" only where the emphasis is wanted.
- **Exclamation marks**: not for an empty screen or an everyday task.
- **An ellipsis** shows an action in progress or cut-off text. Not on a button or a menu
  item that opens a dialog.
- No colon after a heading. No "e.g." or "etc."; spell the words out.

## 2. Buttons and menus

- Sentence case, no full stop, no ellipsis (documented).
- *House:* a verb that names the result, as on the other platforms.

## 3. Alerts and dialogs

- **Say the consequence**, in neutral and direct words: what will happen if the user goes
  on, and how to undo it. No warning that sounds alarming or condescending, and nothing
  that pushes the user's choice (documented).
- *House:* the button repeats the action ("Delete"), and the other one is "Cancel".

## 4. Errors and empty screens

- Specific titles and headings that describe the topic, because people scan (documented).
- *House:* what happened, why if it helps, what to do — the writer's own rule; Material's
  page read here does not add to it.

## 5. Permission requests

- The system's dialog has no text of ours. What we write is the **rationale**: a screen
  or line of our own, shown in context when the user starts the feature that needs the
  permission (documented).
- **It can always be cancelled**; the user is never blocked (documented).
- **When the permission is refused, the feature says so and the rest of the app goes on**
  (documented). So a string is needed for the refused state too: what does not work, and
  where to turn it on.

## 6. Purchases

- A price is never a string; it comes from Play at run time.
- What a subscription screen must state is Play's subscriptions policy, not read here:
  `play-store-compliance` checks it.

## 7. This platform only

- **"Tap"**, never "click".
- **Plurals through `<plurals>`**, with every form the language has.
- Text may be shown at 200% font scale; a label that fits only at the default size does
  not fit. (Not re-read for this file.)

## 8. Sources, and when they were read

**Opened and read on 2026-12-27:** Material Design 3 → Content design → Style guide (UX
writing best practices; Grammar and punctuation); Android Developers → Request runtime
permissions.

**Not read:** Material's pages on notifications and on each component; Play's
subscriptions policy.
