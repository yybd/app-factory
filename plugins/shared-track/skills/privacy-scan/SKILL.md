---
name: privacy-scan
description: >-
  Read an app's code for what it really does with data — permissions, entitlements, the
  privacy manifest, third-party SDKs, the hosts it contacts, what it stores and where —
  and write the result as one file in the hub (`<slug>/privacy.md`): the findings with
  their evidence, and the privacy text that follows from them. Use when an app needs a
  privacy policy, when a release adds a permission, an SDK, a network call, sync, accounts
  or purchases, when a store's privacy questionnaire has to be answered, or when the user
  asks whether the privacy page is still true: "סרוק את הפרטיות", "מדיניות פרטיות
  לאפליקציה", "האם דף הפרטיות עדכני", "נוסף SDK", "מה האפליקציה אוספת". It does not build
  or publish the page (a site's own skill does, from this file), does not fill a store's
  form (`app-store-review-compliance`, `play-store-compliance`), and is not legal advice.
---

# Privacy scan — what the code does with data, written down once

A privacy page is the one text where a wrong sentence is not a weak sentence but a false
statement. And it goes stale silently: a release adds a crash reporter, and the page
still says nothing leaves the device. So the page's words are not written on the site.
They are derived here, from the code, each statement beside the evidence for it, and
rechecked whenever the code changes.

## Prerequisites

- **Tools:** none beyond Claude Code and `grep`.
- **Credentials:** none.
- **Hub (`$APP_HUB`):** optional — with one, the file is `<slug>/privacy.md`. Without
  one, a `privacy.md` kept in the app's own repo, under its docs.
- **Other tracks:** `app-store-review-compliance` (apple-track) and
  `play-store-compliance` (android-track) answer the stores' own privacy forms from this
  file; a site's skill builds the public page from it. **writing-track is required** to
  write or change the text: `writing-style` is how every sentence is written, and
  `copy-review` checks it. The scan and its table need neither.

## Workflow

### 1. Scan every platform the app builds
Record each finding with the file and line that shows it.

**Apple**

| Look at | For |
|---|---|
| `Info.plist`, every target | each `NS*UsageDescription` key |
| `*.entitlements` | sandbox, network client and server, iCloud containers, keychain groups, app groups |
| `PrivacyInfo.xcprivacy` | collected data types, tracking, tracking domains, required-reason APIs — authoritative where present |
| `Package.swift`, `Podfile` | third-party SDKs; analytics, crash, ads and attribution SDKs by name |
| Source | purchases, cloud sync, location and geocoding, calendar, contacts, notifications (local or push), every hostname contacted, web views, keychain, local storage |

**Android** — `AndroidManifest.xml` permissions, `build.gradle` dependencies, the data
safety declarations if the repo holds them, network security config, every hostname.

**Web and cross-platform** — `package.json`, `pubspec.yaml`, the desktop shell's config;
cookies, local storage, service workers, every hostname, every third-party script.

**A desktop app that asks whether a newer version exists** — a Sparkle or WinSparkle
feed, Tauri's updater, a version file a Linux deb reads: the host it asks, how often,
and what the request carries beyond itself. Each platform's build may ask a different
host.

**A server the app talks to**, when its code is at hand — what it logs and keeps.

### 2. One table, and the owner confirms it
Capability → evidence → what the policy must say. Put in front of the owner anything the
code cannot settle: a hostname whose purpose is unclear, an SDK that may or may not be
initialised, whether a server keeps logs, who the contact address is. **Nothing is
written before this is confirmed.**

### 3. Write `privacy.md`
`references/privacy-template.md` is the shape: the findings table, then the text.

**Before writing a sentence, read the `writing-style` skill** (writing-track; invoke it by
name), Parts A and C, and its `human-voice.md` reference — on every run, an update
included. The earlier `privacy.md` was written to the rules of its day and is not a source
for them. When the skill is not available in the session, stop here and say so: the track
is enabled for this repo (`factory-setup`) and the step is run again. Two things differ
from other copy:

- **The statement comes first.** A style rule never removes, merges or softens a
  disclosure, and never drops a platform, a host or a condition to make a sentence
  shorter. Where the two pull apart, the accurate sentence stays, in plainer words.
- **No voice card.** A policy sounds the same in every product family: plain and neutral.

- **Always:** the short version; data collection; personal information; changes to this
  policy; contact.
- **Only when the scan found it:** location, calendar, contacts, notifications, sync,
  purchases, each third-party service with a link to its own policy, network connections
  by destination, local storage and how to delete it, children.
- **Per platform**, where the platforms differ. A sentence true on one and false on
  another is written twice.
- **Concrete:** what stays on the device, named. Not "your data is safe".
- The short version is the paragraph people read. It is written last and must be true
  with no qualifier the body adds.

### 4. On an update — compare before writing
Scan again and compare with the findings recorded in the file. Report what was added,
what was removed, and which sentences that changes. **A finding that disappeared is
confirmed with the owner before its sentence is removed** — code that moved is not code
that is gone.

### 5. The pass, then the review
Run `writing-style`, Part B, over the sentences this run wrote or changed. A sentence the
code still supports and that only predates a style rule is not rewritten on the way: name
it, and change it when the owner asks.

Then, because an edited sentence can stop being true, `copy-review` (writing-track), kind *privacy page*: the fact check only, strictly. A
statement it cannot trace to the code is critical. No review by another model.

## Report

Given when the file is written, in the conversation, in the owner's language; the same
entry is appended to `<slug>/content-log.md` (`CONTENT-LOG.md` at the repo root when
there is no hub).

- **Read:** the app's repo at its commit, each platform scanned and each not scanned,
  the previous `privacy.md` when there was one, and `writing-style`.
- **Wrote:** `privacy.md` — the findings table, and each section of the text written,
  changed or removed.
- **Decided:** what the owner confirmed in step 2, in their words; which optional
  sections apply and why.
- **Sources:** for each statement in the text, the file and line that shows it.
- **Open:** hosts and SDKs whose purpose is unconfirmed; platforms not scanned; what a
  store's own form will ask that this file does not answer.

## Boundaries

- **It writes one file**, and publishes nothing. The page on the site is built from it.
- **It states what the code does.** It does not decide what the law requires, and says so
  in the file. A regulated case — health, children, payments the app handles itself — is
  flagged for a lawyer.
- **It adds no selling.** A privacy page is the address a store links to; nothing about
  pricing, offers or where to buy goes into it.
- **It does not fill a store's questionnaire**; it gives the compliance skills what they
  need to.
- **It never removes a disclosure on its own.**
