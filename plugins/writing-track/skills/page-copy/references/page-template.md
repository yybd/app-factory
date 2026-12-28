---
generated_by: page-copy
derived_from:
  - profile.md@<commit>
  - prices.json@<commit>
app_commit: <commit>
app_version: <version>
date: <YYYY-MM-DD>
lang: en
facts:
  # Each fact is written once, here. A slot names it in braces — {price}, {min-os} — and
  # the site fills it in. A fact that is not true of this app is left out, not left empty.
  price: prices.json → <key>     # the site prints the number; this file never holds one
  price-direct: prices.json → <key>   # a second route with its own price, when there is one;
                                      # each route under Get it names the price it charges
  model: <free | one-time purchase | free with a paid upgrade>
  trial: <length, or leave out>
  min-os: <macOS 14 · iOS 17 · Windows 10 · Android 10 — the ones it runs on>
  devices: <how many devices one purchase covers, or leave out>
  updates: <what a purchase includes in updates, or leave out>
  refund: <the refund term, or leave out>
  # No version here: it changes with every release. The site reads it from what is live.
---

# <App name>

## Brief

<Not published. The owner approves it before a sentence of the page is written.>

- **Reader:** <who arrives, and from where: a search, the store, a link from a friend>
- **Today:** <what they do now without the app — the steps, in their words>
- **One thing:** <the single sentence they should be able to repeat after the first screen>
- **Proof:** <the strongest thing that can be shown, and the media file that shows it>
- **Doubt:** <what stops this reader from downloading, and where the page answers it>
- **Action:** <the one thing the page asks for>
- **Search terms:** <the terms this page should be found by, and where each came from>
- **Voice:** <the app's voice family and its card, as read from `writing-style`'s `voice-families.md`, and
  any line this app changes>
- **Terms:** <the few nouns the page turns on, and the reader's word for each in every
  language the page ships in — above all another company's product: "Apple Reminders →
  he: יומן המשימות של אפל; the official name תזכורות once, in the subhead". Approved by
  the owner; recorded in the app's glossary.>
- **Full blocks:** <the features that get a block of their own, in order — approved by the owner>
- **Listed only:** <the features that go in "More features">
- **Left out:** <what the app does and the page does not mention, and why>
- **Second story:** <optional · something the app also does for a different reader, who
  it is, and why it stays on this page — see "Also for">
- **Media needed:** <each block or slot with nothing to show: what the picture must
  show, on which platform and in which languages — the request the media skill works from>

## Hero

- **Eyebrow:** <optional · the category or the platform, when the headline does not name it>
- **Hero headline:** <required · what it does, or what it is and what it runs on>
- **Subhead:** <required · one sentence: how it does it, and for whom>
- **Primary action:** <required · what the click does: "Download for Mac">
- **Secondary action:** <optional · another route in, or a way to see more>
- **Facts:** <required · two to four, by name: {model} · {price} · {trial} · {min-os}>
- **Shows:** `media/<file>` — <required · what is on the screen, in one sentence: the alt text>
- **Caption:** <optional · what the viewer should notice>

## Proof

<Optional. Only what a visitor can check: a store rating with its count, a named review
with a link, a public repository, an award. Leave the section out when there is none.>

- **Item:** <the fact> — <where it can be checked>

## Features

- **Heading:** <required when the section has one on the page · stands alone, names what
  is below: "A day of tasks, start to finish">

### <What the feature does, as a task: "Preview every filename before renaming">

<What the user does, and what happens. One or two sentences.>

- **Shows:** `media/<file>` — <what is on the screen: the alt text>
- **Caption:** <optional · what to notice>
- **Limit:** <only when the claim misleads without it: "Local folders only.">
- **Platforms:** <all | the ones it exists on>

## More features

- **Heading:** <as above — every heading a visitor reads is a slot in this file>

<Optional. What does not earn a block of its own. Nothing that already has one.>

- <Name> — <one clause, when the name needs one>

## Compared with

<Optional. Only when a visitor will ask why not the tool they already have.>

### <The question, as the visitor would ask it>

<What the other tool does, and what this app does that it does not. Two or three sentences.>

## Also for

<Optional. A second thing the app does, for a different reader than the page's own. One
section, after the page has finished with its one thing and before Get it; its heading
names that reader's task, and its overline names the reader. It gets one block — never
more room than the main story — and nothing in the hero. When it grows past a block it
is a page of its own, and this section becomes a sentence and a link.>

- **For:** <who this is for: "Narrators, podcasters and audio editors">
- **Heading:** <their task>

### <What it does for them, as a task>

<What they do, and what the app does.>

- **Shows:** `media/<file>` — <the alt text>
- **Limit:** <when the claim misleads without it>

## How it works

<Optional. Only for an app with a process: three steps, first action to result.>

1. <The first thing the user does.>
2. <What the app does with it.>
3. <What the user ends up with.>

## Get it

<When the app is free with a purchase inside it, two lines before the routes say what
each side holds — the reader's first question about such an app:>

- **Free:** <what works without paying>
- **Paid:** <what the purchase adds, and when the app first asks for it>

### <The route: "Mac — direct download">

- **Action:** <what the click does>
- **Price:** {price} · {model}   <the fact this route charges: {price} or {price-direct}>
- **Requires:** {min-os}<, and any hardware or permission a visitor must know before buying>
- **Includes:** <{devices} · {updates} · {trial}, and what happens when the trial ends>
- **Refund:** {refund}
- **Licence:** <optional · a route with a licence key: how the key arrives, how many devices, and that it does not unlock the other route>

## Maker

<Optional. In the first person, and only what is true: why it was built, what was left out
on purpose, who answers support. Two to four sentences.>

## Questions

<Optional. Only what is still open after the page above. A question the page already
answers is deleted here, not repeated.>

### <A question that was really asked.>

<The answer first, then the condition.>

## Closing

- **Heading:** <optional · the outcome, in a few words>
- **Action:** <the same as the hero's primary action>
- **Facts:** <the same facts as the hero>

## Meta

- **Title:** <App name — what it is, for which platform>
- **Description:** <one or two sentences, with one hard fact>
- **Card sentence:** <one sentence for a catalog card — this is its only source>
- **Preview image:** `media/<file>`
