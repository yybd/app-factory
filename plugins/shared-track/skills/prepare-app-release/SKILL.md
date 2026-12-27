---
name: prepare-app-release
description: >-
  Take an app all the way to released — the cross-store orchestrator above
  ship-apple-app and play-store-ship. Use when the user says "prepare the app for
  release/distribution", "הכן את האפליקציה להפצה", "ship this app", "release a new
  version", or asks for the whole path from a finished change to a live listing, on one
  store or several. It sequences identity, compliance, store metadata, media, the build and
  the upload, keeps the stores consistent, and hands off the website leg explicitly
  instead of doing it silently. Run it from the app's OWN repo — that is where the build
  and the git history are. It does not author copy, capture media, or upload listings
  itself; it drives the skills that own each of those and verifies their output. This is
  an app that ALREADY SHIPS; a first launch — no profile, no listing, no privacy URL yet
  — is `launch-app`, a different order of work rather than a smaller one.
---

# Prepare an App for Release — the cross-store orchestrator

> **Conversational language:** talk to the user — questions, summaries, reports — in the `conversational language` set in the hub `DATA.md` (`$APP_HUB/DATA.md`); fall back to the language the user writes in if it is unset. This sets the *conversation* language only.

## Prerequisites

- **Tools:** none beyond Claude Code — the build, upload and validators belong to the
  skills it drives; it runs from the app repo, where `xcodebuild` / `gradlew` are.
- **Credentials:** none held here; `ship-apple-app` and `play-store-ship` own theirs.
- **Hub (`$APP_HUB`):** optional — with one, media, store metadata and the changelog
  land there in steps 3 and 5 and `DATA.md` sets the conversational language;
  without one they land in the app repo's own `fastlane/` tree, which each owning
  skill selects for itself.
- **Other tracks:** `app-store-review-compliance`, `appstore-media`,
  `app-icon-generator`, `app-store-metadata`, `ship-apple-app`, `app-store-deliver`
  (apple-track); `play-store-compliance`, `play-store-media`,
  `android-icon-generator`, `play-store-metadata`, `play-store-ship`,
  `play-store-deliver` (android-track); `writing-style`, `copy-audit` (writing-track);
  the `$SITE` repo's own skill for the hand-off.

## Where this runs, and why it matters

**Run it from the app's own repo.** The build (`gradlew`, `xcodebuild`), the
simulator, the emulator, the binary and the git history that the release commit
lands in are all there, and none of them can move. Everything else this skill
touches is reached without moving:

| Leg | Where its files live | How it is reached |
|---|---|---|
| Code, version, build, binary, tag | the app repo | **here** — this is the cwd |
| Store metadata, changelog, media | the hub | written by path, by the skills that own them |
| The app's page on the site | $SITE, if there is one | **handed off** — see the last section |

A task that looks like it spans three repos is usually one session plus one
hand-off. Do not try to make it atomic.

## The order, and why it is this order

Each step's output is the next step's input, so running them out of order means
redoing work rather than merely doing it late.

1. **Identity** — `app-identity`. The name, subtitle / short description, and the
   README feature list. Everything downstream quotes these, so a name changed late
   invalidates metadata, media captions and the listing at once. Here it is a check
   that the README still matches what shipped.
2. **Compliance** — `app-store-review-compliance` (Apple) · `play-store-compliance`
   (Play). Before the build, because these change the project: a target API level,
   a permission, a privacy string, a demo mode. Finding them after archiving means
   archiving twice. **Support contact in the app, on the site and in every store, per
   `DATA.md`** (`### support mail`) — the compliance scan reports the in-app side; the
   store sides are checked by the metadata validators in step 5.
3. **Media** — `appstore-media` / `play-store-media`, and the icons
   (`app-icon-generator` / `android-icon-generator`) if they changed. Only when the
   UI actually changed; re-shooting an unchanged screen is waste.
4. **Version** — bump it in the project, and **read the current value from the file
   rather than from notes or memory**. Apple wants a build number higher than any
   uploaded; Play wants a versionCode higher than every code ever used. A fix that
   reports the same version name as the build it fixes leaves nobody able to tell
   which one they have. **Before the copy**, because the changelog's folder is named
   after this number — step 5 cannot write `changelogs/<versionCode>/` until this step
   has said what the versionCode is.
5. **Copy and metadata** — **`content-flow`'s update run** (writing-track). It compares
   the code with what each text was written from and says which texts this release
   touches — the strings in the app (`ui-strings`), the profile, the page (`page-copy`),
   the privacy text, the listing — and which it does not; each writer then stops for its
   brief and shows its text. For the listing that is `store-metadata-writer`, for every
   store the app is in, with `app-store-metadata` / `play-store-metadata` storing and
   validating the files. Where writing-track is not enabled, or there is no hub, call
   `app-store-metadata` / `play-store-metadata` directly: they author in the repo's own
   `fastlane/` tree. **The changelog for THIS
   versionCode / build must exist before the upload**, not after. **Then `copy-audit`**
   on this app, when the release changed more than one surface (a name, a feature, a
   language, a price, a platform): it reports where the profile, the stores and the site
   now disagree, before step 7 sends any of it. Fixes go back through the skill that owns
   the surface.

   > **Media before copy, when the media is changing.** Captions and store text quote
   > the screenshots, so writing the copy first means rewriting it. When step 3 is
   > skipped because nothing visual changed, the two are independent and the order does
   > not matter.
6. **Build, upload, publish** — `ship-apple-app` · `play-store-ship`. These own the
   archive/AAB, the upload and the track. Let them do it; do not hand-roll the API.
   `ship-apple-app` runs `app-store-deliver` itself after the upload; do not run it a
   second time in step 7.
7. **Deliver the listing** — `play-store-deliver`, and `app-store-deliver` when step 6 did
   not run it (a listing-only change), whenever the listing itself changed. For an app
   in the Microsoft Store, `microsoft-store-ship` (windows-track) sends that listing; it
   is run on its own, after this step. They gate on the hub being complete — both the media
   and the per-locale text — which is the safety net for steps 3 and 5.

## Several stores at once

The stores share the decisions and share nothing else. Keep **one** name, one
feature list, one release story; let each store's skills shape the fields, because
the shapes genuinely differ, as `store-metadata-writer`'s rule file for each store
records. An app that
is also in the Microsoft Store has a third listing, written by `store-metadata-writer`
in the same pass and sent by `microsoft-store-ship` (windows-track), which this skill
does not sequence: say so in the report, so the third store is not left on the older
text.

Release them together only if that is what the user wants. There is no technical
need: they review independently and on different clocks.

## The website leg — hand off, do not reach

The app's page on the site is **not** part of this session, for two separate
reasons, and it is worth saying both:

- **Timing.** The page's words are written in the hub (`page-copy`, in step 5) and the
  site builds from them; what the page says about a new version should go live when the
  version does, which review decides — hours to days later.
- **Ownership.** The site's skills load only inside the website repo. Writing there from here would silently bypass them,
  and the boundary guard refuses it on purpose.

So finish here, tell the user plainly what remains, and give them the exact next
step: reopen in the website repo (or `change_directory` there once the listing is
live) and run the site's own skill, which copies the page from the hub.

## Report at the end

Said in the conversation, in the user's language, when the session's leg is finished.

- **Read** — the version and build number as read from the project file, the README, and
  per store what is live and what is in review.
- **Wrote** — the version bump in the app repo; what each skill driven wrote, by repo: the
  metadata and the changelog for this versionCode, media, compliance fixes.
- **Decided** — which stores and which track, together or apart; each step skipped and why
  (media when no screen changed, `copy-audit` when one surface changed).
- **Sources** — the reports of the skills driven, each by its content-log entry; the
  release notes go back to the README's newest version-history entry.
- **Open** — the first blocker now: a review pending, a failing validator, or the website
  leg with its precondition.
- **That review is a wait, not a step** — Play and Apple both review, neither
  exposes a status field worth polling, and the honest signal is the store page.
- Every repo that got a commit, and whether each was pushed.

The same entry is appended to `<slug>/content-log.md` in the hub, or to `CONTENT-LOG.md`
at the root of the app's repo when there is no hub.

## Boundaries

- **Not a first launch.** An app that has never shipped needs `launch-app`, which
  covers the surfaces that do not exist yet — the store record, the privacy page, the
  web presence.
- **It orchestrates; it does not author.** Copy, media, compliance fixes and the
  upload each belong to the skill named at that step.
- **It hands the website leg off explicitly** rather than doing it silently: the
  site's skills load only inside the site's own repo.
