*English · [עברית](content.he.md)*

# The content contract — report, log, stamp, review

**What this is.** Four small shapes that every skill on the content path keeps, so that
anyone — the owner, another skill, another model — can check a text without replaying the
session that wrote it: what a skill says when it finishes, where that is recorded, how a
derived file names its source, and what a review leaves behind.

**Status: planned.** It follows from [decision 6](../decisions/6-content-flow.md). No skill
carries it yet; `factory/check_skills.py` will enforce the first shape once they do, and
this paragraph goes when it does.

**The content path** is every skill that writes, translates, reviews or places text a
customer reads — the profile, the app's page, the store listing, the strings inside the
app, a privacy page, an article — and the orchestrators that drive them.

---

## 1. The report — what a skill says when it finishes

Every skill has a `## Report` section, after its steps and before `## Boundaries`. It
names what that skill reports, in its own terms; it is not boilerplate copied between
skills.

A report answers five things, in this order:

| | |
|---|---|
| **Read** | the sources it worked from, each with the commit it was at |
| **Wrote** | each file, and which part of it |
| **Decided** | each choice a reader could have made differently, and why |
| **Sources** | for each main sentence: where in the source it comes from, down to the code when it is a fact |
| **Open** | what it could not settle, and who can |

It is said in the conversation, in the owner's language. A skill on the content path also
writes it to the log.

A skill outside the content path — one that signs, builds or uploads — keeps the section
and the first, second and last lines: what it read, what it changed, what is left open.

## 2. The log — `<slug>/content-log.md`

One file per app, in the hub. **Append-only, newest last.** An entry is never edited; a
correction is a new entry that names the one it corrects.

```
## 2026-12-27 · page-copy · app 1.3 (a1b2c3d)
Read:     profile.md@c5fda51 · the app's README · prices.json
Wrote:    site/page.md, sections 1–8
Decided:  opened with the sync problem, not the backup one — the profile ranks it first
Sources:  "syncs the moment a file changes" ← profile.md, Key features 1 ← FSEventsWatcher.swift
Open:     section 7 — no real questions yet
```

The heading is the date, the skill, and the app's version with its commit. With no hub,
the log is `CONTENT-LOG.md` at the root of the app's repo. A text that is about no one
app — an article, a post — is logged in a `content-log.md` beside the file itself.

## 3. The stamp — how a derived file names its source

A file that one skill derives from another file opens with front matter:

```
---
generated_by: page-copy
derived_from:
  - profile.md@c5fda51
app_commit: a1b2c3d
app_version: 1.3
date: 2026-12-27
---
```

| Key | |
|---|---|
| `generated_by` | the skill that wrote it |
| `derived_from` | each source file, with the commit of the repo that holds it at the time |
| `app_commit`, `app_version` | the app's code the facts were checked against |
| `date` | the day it was written |

**A file whose format has no room for front matter** — a JSON dictionary, a store's
plain-text field — is stamped by a `_stamp.json` beside it, with the same keys and the
file names it covers.

**A file is stale** when a file in its `derived_from` has a commit newer than the one
recorded, or when the app's code has moved in a way the update run classifies as touching
it. Stale is a finding, not a failure: the update run shows it and the owner decides.

**A stamp is never written by hand**, and a file with a stamp is never edited by hand. The
fix for a wrong sentence is in its source.

## 4. The review entry

`copy-review` writes one entry per review into the same log:

```
## 2026-12-27 · copy-review · site/page.md
Reviewed: site/page.md@b03c711 — the app's page, English
Ran:      facts against the code (fresh subagent) · cold read (small model, text only)
Not run:  another model's read — recommended for a new page; the owner declined
Findings:
  critical  §4 "exports to PDF" — no PDF code in the Android target
  high      cold read could not say what it costs
  medium    §2 two sentences make the same point
Verdict:  back to page-copy — 1 critical, 1 high
```

| Line | |
|---|---|
| `Reviewed` | the file and its commit, and which of the three texts it is |
| `Ran` | each review, and who did it — the model family is named |
| `Not run` | each review that applied and did not run, and why. Never left out |
| `Findings` | severity, where, what. **Critical:** false for some buyer. **High:** a fact two places disagree on, or a question the cold read could not answer. **Medium:** wording |
| `Verdict` | *passed*, or *back to* the skill that wrote it |

`copy-review` rewrites nothing. An orchestrator moves on only when the newest review entry
for a text is *passed* and is newer than the text.

---

## Without a hub

Every shape works in the app's own repo: the log at `CONTENT-LOG.md`, stamps on the files
under `fastlane/` and wherever the page's words are kept. What is lost is the one place
where several apps are read side by side — nothing in these four shapes depends on it.
