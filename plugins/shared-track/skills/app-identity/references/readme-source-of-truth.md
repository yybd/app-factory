# The project README as the source of truth

The app repo's own `README.md` is the **single source of
truth** for the app's identity and story: the chosen names, the subtitle, Google
Play's short description, the ranked feature list, the **current version**, and the **per-version changelog**.
Everything else — the App Store listing, the keyword field, the screenshot
captions, the release notes — is *derived* from it. This skill owns it: it writes
it after the naming conversation, and keeps it the one place those facts live.

With a hub, `app-profile` runs *after* `app-identity` and builds `<slug>/profile.md`
from this README's feature ranking, the code and market research. The profile never
carries the names, the subtitle or the Play short description: they stay here, in one
place.

## Structure this skill maintains

Keep the README readable for humans first — it's still a developer's README —
but make sure these pieces are present and accurate, because they're what gets
lifted downstream: the identity block, the current-version label, the ranked
feature list, and the per-version changelog.

### 1. Identity block (top of the file)

```markdown
# <On-device display name>

<One- or two-line factual description: core function + platform.>

- **App name:** <on-device display name — what users see under the icon / in the menu bar>
- **App Store name:** <listing title, ≤30 chars; says what the app does, alone or as brand and description, e.g. "Quicknote: Templates Keyboard">
- **Subtitle:** <one-liner under the name, ≤30 chars>
- **Play short description:** <Google Play's line under the title, ≤80 chars — the subtitle's promise at its own length>   ← only if the app ships on Google Play
- **Microsoft Store name:** <the name reserved in Partner Center>   ← only if the app ships there and the reserved name differs from the App name
- **Platform:** <e.g. macOS 14.6+ / iOS 17+>
- **Bundle id:** `<com.acme.app>`
- **Built with:** <stack, one line>
- **Pro:** <one-time / subscription> (`<product id>`) — <what it unlocks>   ← only if the app has a paid/Pro tier
```

The fields and their order are fixed; include `Play short description` only when
the app ships on Google Play, and `Pro` only when the scan found a
paid/premium IAP tier (StoreKit product / `.storekit` config) — drop it for a
fully-free app. The **App name** here must match what `read_app_identity.sh`
reports from the build settings — if they disagree, the README is wrong or the
rename is incomplete; reconcile them. The **App Store name** and **Subtitle** are
the decided values that `app-store-metadata` will write to `name.txt` /
`subtitle.txt`; the **Play short description** is the one `play-store-metadata`
writes to `short_description.txt`. It is kept here and nowhere else.

**Filled example** (an invented app that ships on both stores — note the `Play short
description` line, and the `Pro` line, since it has a Pro IAP):

```markdown
# Quicknote

An iPhone and iPad keyboard that keeps the replies you send over and over and fills
them in from the message you are answering.

- **App name:** Quicknote
- **App Store name:** Quicknote: Templates Keyboard
- **Subtitle:** Fills from the message you got
- **Play short description:** A keyboard that fills your saved replies from the message you got
- **Platform:** iOS 17+ / iPadOS 17+ / Android 10+
- **Bundle id:** `com.example.quicknote`
- **Built with:** SwiftUI + a custom keyboard extension, fully on-device
- **Pro:** one-time non-consumable (`com.example.quicknote.pro`) — unlimited templates, iCloud sync between devices
```

### 2. Ranked feature list (with the current-version label above it)

A `## Features` section, hero feature first, each feature an honest one-line
claim (group into subsections if the app is large). This is the **screen story**
`appstore-media` lifts and the raw material for `app-store-metadata`'s
description. Rank by what a buyer cares about, not by code structure.

**Directly above the feature list, show the current version** — the version the
listed features describe. It's a one-line label (optionally with a short theme):

```markdown
**Version 2** · <optional one-line theme of this release>

## Features

### <Group>
- **<Feature>** — <what it does, concretely; the benefit, no hype>.
```

The version label is set by the skill's Version step, and only changes when the
developer confirms a version bump (see §3). Its value must match the top entry of
the Version history.

Truthfulness rule: this becomes listing copy. Every line must trace to something
the app actually does. No invented claims, no marketing inflation — if you can't
ground it, it's a question for the developer, not a guess.

### 3. Version history (changelog)

A `## Version history` section, **newest version on top**, with a **precise** entry
per version of what users got. Only the skill's Version step writes here, and only
when the developer confirms the version changed — *not* on every run.

```markdown
## Version history

### v2 — <one-line theme> (current)
- **Added:** <new user-facing feature>.
- **Changed:** <what changed and how it differs for the user>.
- **Removed:** <anything dropped>.

### v1 — initial release
- <the features the app shipped with>.
```

Rules:
- **One entry per version, newest first.** The top entry's version must equal the
  current-version label above the feature list (§2).
- **User-facing only.** Document what changed *for the user* (added / changed /
  removed), in the app's own wording — not internal refactors, file moves, or
  commit messages.
- **Append, never rewrite.** Past entries are the record of what the app did then;
  leave them intact when adding a new one. Derive a new entry's delta by diffing the
  freshly-detected feature list against the previous entry, then confirm with the
  developer.
- **Seed honestly.** On the first version-aware run, if no history exists, seed it
  with the current version as the first entry; mark anything earlier as "not tracked"
  rather than inventing past releases.

## How downstream skills consume it

| Skill | Reads from the README | Produces |
|-------|----------------------|----------|
| `aso-keywords` | App name + Subtitle | optimized name/subtitle + the 100-char keyword field |
| `app-store-metadata` | App Store name → `name.txt`, Subtitle → `subtitle.txt` | the App Store metadata files, stored and validated |
| `play-store-metadata` | App Store name → `title.txt` (the same listing title, unless a `Play title` line says otherwise), Play short description → `short_description.txt` | the Play metadata files, stored and validated |
| `store-metadata-writer` | the ranked feature list and the newest version-history entry, beside the profile | the descriptions, promotional text and release notes of every store |
| `microsoft-store-ship` | App name, to check it against the name reserved in Partner Center | nothing here: that store's name is reserved, not typed, and carries no keyword tail |
| `appstore-media` | the ranked feature list | the screen story / screenshot captions |
| `app-profile` (with a hub) | the ranked feature list, as an authored input | `<slug>/profile.md` (enriched with code scan + market research; no name, no subtitle, no Play short description) |

## Maintenance rules
- **Don't clobber.** If a README already exists, update the identity block and
  reconcile the feature list; preserve the developer's existing prose, structure,
  and any sections (build instructions, project layout, license) that aren't
  identity/features.
- **Keep it in sync with the build settings.** Whenever the display name changes
  in Xcode, update the `App name` line here (and vice versa) — they are the same
  fact in two places and must not drift.
- **Version is developer-confirmed, not auto-bumped.** Never add a `## Version
  history` entry or change the version label just because the skill ran or because
  `MARKETING_VERSION` moved — only when the developer says the version changed.
  Not every run is a release.
- **One source of truth.** Resist duplicating the names, the subtitle or the Play short description into other docs;
  point them at the README instead.
