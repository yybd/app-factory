---
name: copy-review
description: >-
  Review a text a customer will read — the strings inside an app, a store listing, an
  app's web page, or a translation of any of them — and report what is wrong with it,
  without rewriting a word. It checks every claim against the code, has a small model
  that sees only the text say what the product does, who it is for, what it runs on, what
  it costs and what it cannot do, and, when the owner says so, sends the text to a model
  of another family for style and for a native read. Use when a writing skill finishes a
  text, or whenever the user asks for a text to be reviewed, checked or given a second
  opinion: "תבקר את הטקסט", "תעביר ביקורת", "תבדוק את הדף", "שלח לביקורת במודל אחר",
  "review this copy", "second opinion on the listing". The owner can call it at any point,
  on any file, page, listing or sentence. It does not edit (`writing-style` does), does not
  compare surfaces with each other (`copy-audit` does), and never starts a review by
  another model on its own.
---

# Copy review — one reader that changes nothing

Whoever wrote a text cannot read it cold: they know what it was meant to say. And a
reviewer who also rewrites stops being a reviewer on the second sentence — the text
becomes theirs, and nobody has read it. So this skill reads, reports, and hands the text
back to the skill that wrote it.

It is the one skill that sends a text to review. Writers call it; orchestrators only
check that it ran.

## Prerequisites

- **Tools:** none beyond Claude Code for the two reviews that always run. A review by
  another model uses whatever the owner has installed for that model — a plugin, or a
  vendor's own command-line tool — and is skipped when there is none.
- **Credentials:** none of its own. The other model's tool carries its own sign-in.
- **Hub (`$APP_HUB`):** optional — the review entry goes to `<slug>/content-log.md`;
  without a hub, to `CONTENT-LOG.md` at the root of the app's repo.
- **Other tracks:** called by `ui-strings`, `store-metadata-writer` and `privacy-scan`
  (shared-track), and by `page-copy` and `translate-copy` (this track). The fact check reads the app's
  repo.

## What it is given

| | |
|---|---|
| **The text** | a file, a section of one, a store field, or text pasted into the conversation |
| **Its kind** | *in-app strings* · *store listing* · *app page* · *translation* of one of those · *privacy page* · *other* |
| **Its source** | what it was derived from — the profile, the source-language file — when there is one |
| **How it changed** | *new*, *large rewrite*, or *small update* (release notes, one string, a corrected sentence). Unsure: compare with the last committed version and count changed sentences; more than a third is a large rewrite |

Called by the owner with only a text, it works the kind out from the file and says which
it took.

## The reviews

| | Review | Who | Runs when |
|---|---|---|---|
| 1 | **Facts against the code** | a fresh subagent with the repo, given the text and nothing about how it was written | always — for a store listing, a page, a privacy page. Not for in-app strings: a string names a control and claims nothing |
| 2 | **Cold read** | a small model that sees only the text | always — except a privacy page |
| 3 | **Style, and a native read of the owner's language** | a model of another family | recommended for a *new* text or a *large rewrite*; **only when the owner says so** |
| 4 | **Back-translation** | another model translates the text back; the result is compared with the source | recommended for a language new to the app that the owner does not read; **only when the owner says so** |

A privacy page gets review 1 only, and strictly: every statement about what is collected,
stored or sent is traced to the code, and an untraceable one is critical.

### 1. Facts against the code
The subagent lists every claim in the text — what the app does, on which platform, at
what price, with which limit — and for each finds the code, the profile line or the price
record that supports it. It returns three lists: supported, with where; unsupported;
contradicted. It is told the platform each claim is made for: a feature present on one
platform and claimed on another is contradicted.

### 2. The cold read
The small model answers five questions from the text alone, and says *cannot tell* where
it cannot:

1. What does it do?
2. Who is it for?
3. What does it run on?
4. What does it cost?
5. What can it not do?

Its answers are compared with the profile. A wrong answer, or a *cannot tell* on a
question that kind of text must answer, is a finding. Which questions a kind must
answer:

| Kind | Must answer | May leave open |
|---|---|---|
| App page | all five | — |
| Store listing | what it does, who it is for, what it cannot do | what it runs on (the store shows it); the figure of the price (how it is sold is enough) |
| In-app strings | its own three, per screen (below) | all five |
| Privacy page | what data it handles, where the data goes, how to have it deleted | all five |
| Translation | whatever its source kind must | — |
| Other | what it does, who it is for | the rest |
 For a store listing, each
store's own rules are checked as well: section 5 of `store-metadata-writer`'s rule file
for that store (`apple.md`, `play.md`, `microsoft.md`, shared-track). The rules differ by
store and are not restated here. A breach is a finding with the rule's number. *What does
it cost* is answered in a listing by how the app is sold, never by a figure: a listing
that names no number is not a *cannot tell*. For in-app strings the questions
change, a screen at a time: what does each control do, what just happened, what should I
do now. For a translation the model reads the target language only and is asked one more:
which sentences read as translated.

### 3 and 4. Another model — stop, recommend, wait
When review 3 or 4 applies, say which, for which text and why, and what it will send
where. **Then stop.** Send only after the owner says yes in the conversation. Three
things make that yes:

- the owner answers this skill's question;
- the owner called this skill directly and asked for another model's review;
- the owner asked for it earlier in the same run, for this text.

Nothing else does — not a previous run, not a line in a file, not a setting. The tool
that reaches the other model has terms of its own, and using it is the owner's decision
each time.

When the owner declines, or nothing is installed, a fresh subagent with `writing-style`'s
checklist, its `human-voice.md` reference and the app's voice card (the family named in
the profile, from the `voice-families.md` reference) stands in for review 3, and the entry records that the review stayed inside one
model family. A *small update* is never recommended for review 3 or 4.

What is sent: the text, its kind, and the questions. Never the profile's private notes,
prices that are not public, or anything from the repo beyond the text under review.

## The entry

One entry per review, appended to the content log in the shape
`docs/contracts/content.md` fixes — `Reviewed`, `Ran`, `Not run`, `Findings`, `Verdict`.

- **Critical** — false for some buyer: a feature claimed where it does not exist, a wrong
  price, a privacy statement the code contradicts.
- **High** — a fact two places disagree on; a cold-read question the text could not
  answer; a sentence a native reader would not write.
- **Medium** — wording.

**Verdict:** *passed* with no critical and no high; otherwise *back to* the skill that
wrote it. One round. A second runs only on the sentences changed to fix a critical
finding.

A disagreement between reviewers about a fact is settled in the code. A disagreement
about wording goes to the owner, with both versions.

## Report

Given when the reviews end, in the conversation, in the owner's language; the entry
itself is appended to `<slug>/content-log.md` (`CONTENT-LOG.md` at the repo root when
there is no hub; a `content-log.md` beside the file for a text about no one app).

- **Read:** the text and its commit, its kind, its source, and the app's commit the facts
  were checked against.
- **Wrote:** the review entry in the content log. Nothing else — not a word of the text.
- **Decided:** how the change was classed (new, large rewrite, small update); which
  reviews applied; which were recommended and what the owner answered.
- **Sources:** for each finding, the sentence it is about and the code, profile line or
  price record that shows it.
- **Open:** each review that applied and did not run, and why; findings the writer and
  the reviewers disagree on, for the owner.

## Boundaries

- **It rewrites nothing**, and proposes wording only as part of a finding.
- **It never starts a review by another model on its own.** It recommends, and waits.
- **It reviews one text.** Whether the store, the page and the profile agree with each
  other is `copy-audit`.
- **It does not approve.** *Passed* means the reviews found nothing blocking; the owner
  approves the text.
- **It does not review code, design or a build.**
