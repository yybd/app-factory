# Apple — the form of a string on iOS, iPadOS and macOS

One of three platform rule files; their shared structure and how to maintain them is in
[platforms.md](platforms.md).

## 1. Capitals and full stops

- **Buttons: Title Case, no ending punctuation** (documented).
- **An alert title that is a complete sentence**: sentence case with its punctuation. **A
  fragment**: Title Case, no ending punctuation (documented).
- **Alert informative text, purpose strings**: complete sentences, sentence case, a full
  stop (documented).
- **Everything else**: Apple asks the app to choose a capitalisation style for each kind
  of element and apply it consistently; Title Case reads as formal, sentence case as
  casual (documented). *House:* titles and menu items in Title Case as the system's own
  apps have them, descriptions and messages in sentence case.

## 2. Buttons and menus

- Almost always a verb. Plain over clever: "Send", not "Let's do it!" (documented).
- A link says where it leads, never "Click here" — a screen reader reads it alone.
- A multi-step flow keeps one word for moving on ("Continue" or "Next", not both) and
  ends with "Done".

## 3. Alerts and dialogs

All documented.

- **Use an alert sparingly.** Not for information alone, not at launch, and not for a
  common destructive action that can be undone. An alert is for an uncommon destructive
  action that cannot be undone.
- **The title** says what happened, in what context and why, completely and briefly. Not
  "Error", not an error number, not more than two lines.
- **Informative text** only when it adds something.
- **Do not explain the buttons.** If the text and the titles are clear, nothing more is
  needed.
- **Button titles**: one or two words that describe the result, a verb tied to the alert's
  text: "View All", "Reply", "Ignore", "Erase", "Delete". **"OK" only in an alert that is
  purely informational**; never "Yes" and "No". **The button that cancels is always
  "Cancel".**
- **Tone**: direct and neutral. Not oblique, not accusing, and not hiding how serious the
  situation is.

## 4. Errors and empty screens

- Shown next to the problem. No blame, and what to do to fix it: "Choose a password with
  at least 8 characters", not "That password is too short" (documented).
- No "oops!" or "uh-oh" (documented).
- A text field's error tells how to enter it correctly, beside the field.
- **An empty screen** says what to do next and gives the button for it. Nothing crucial
  lives there, because the empty state goes away (documented).
- **Settings**: the label is practical; the description says what happens when the
  setting is on, and the reader infers the opposite. To send someone to a setting, give a
  button or link, not a description of where it is (documented).

## 5. Permission requests

- **The purpose string** is shown by the system after the app's name and before the
  buttons. It is **one brief, complete sentence** that says how the app uses what it asks
  for: active voice, sentence case, a full stop (documented). Apple's own pair: "The app
  records during the night to detect snoring sounds." is right; "Microphone access is
  needed for a better experience." is vague, and "Turn on microphone access." gives no
  reason.
- App Review asks that purpose strings "clearly and completely" describe the use of the
  data (guideline 5.1.1(ii)). An upload with a missing or empty string is refused
  (ITMS-90683); a string that explains nothing is flagged (ITMS-90738). The last two are
  from developers' reports, not read on an Apple page.
- **Ask when the feature is used**, not at launch, unless the app cannot work without it.
- **A screen of our own before the system alert** has one button, and it is not called
  "Allow": "Continue" or "Next" (documented).

## 6. Purchases

- Before asking a customer to subscribe, say clearly what they get for the price
  (guideline 3.1.2(c)).
- A restorable purchase has a restore mechanism (guideline 3.1.1); the button is "Restore
  Purchases".
- **A price is never a string.** It comes from the store at run time, in the buyer's
  currency.
- What a subscription screen must show besides this (length, renewal, how to cancel) is in
  Schedule 2 of the developer agreement, which was not read here:
  `app-store-review-compliance` checks a paywall.

## 7. This platform only

- **Avoid "we".** It is unclear who it is: "Unable to load content", not "We're having
  trouble loading this content" (documented).
- **Possessives sparingly**: "Favorites", not "Your Favorites". When they are used, one
  point of view throughout (documented).
- **The verb follows the device**: "tap" on iPhone and iPad, "click" on a Mac. One string
  shared by both avoids the verb ("Choose a folder").
- **An accessibility label** names what the control does, without its type: "Share", not
  "Share button" — VoiceOver adds the role. (Not re-read for this file.)

## 8. Sources, and when they were read

**Opened and read on 2026-12-27:** Human Interface Guidelines — Writing, Alerts, Privacy
(requesting permission); App Review Guidelines 3.1.1, 3.1.2(c), 5.1.1.

**Not read:** HIG Accessibility; Schedule 2 of the Apple Developer Program License
Agreement; the upload error texts.
