*English · [עברית](5-writing-system.he.md)*

# 5 — how the writing work divides between skills

**Type:** a decision, with the plan that follows from it. **Status:** decided by the owner
on 2026-12-21; steps 1–4 built the same day (`writing-style`, the task skills, `copy-audit`,
`ui-strings`); the hub (step 5) and the release (step 6) are open. **Dated.** Where this disagrees with the skills as they
ship, the skills are right. How the copy skills divide the work today is kept in
[docs/maintenance/2-copy-system.md](../maintenance/2-copy-system.md).

---

## What prompted it

An edit to `copy-edit` (uncommitted on 2026-12-21) turned it from an editing pass into
"write, edit, and audit" every kind of customer-facing copy. The content was good: start
from facts, a table of what each surface is for, the split between spec and buyer copy, a
cross-store consistency audit, and a table of Hebrew translation traps caught in real
audits. But the scope collided with the skills that already write each surface, and
`factory/ci.py` failed on it: the description no longer said what the skill is not for.

The owner's requirement, in their words: **a skill for every task, and one skill that
knows how to write** — the style, the phrasing, the tone.

## The decision — four layers

| Layer | Holds | Where |
|---|---|---|
| **1. Voice** — what this studio sounds like | banned words, tone, the studio's own jargon, the map of which skill writes which surface | the project's `PRODUCT.md` (data, not a skill) |
| **2. Craft** — how text is written | everything true of every text on every surface in every language | **one skill, `writing-style`** (renamed from `copy-edit`) |
| **3. Task** — what is written, where, in what shape | inputs, structure, character limits, file location, validator, delivery | one skill per surface |
| **4. Consistency audit** — do the surfaces agree | profile ↔ its translation ↔ every store ↔ the site: language counts, features, platform limits, renamed products, leaked placeholders | **a separate skill** (new) |

### Layer 2 — `writing-style`

It keeps what applies everywhere: the two-halves test (parsed on the first read; the reader
knows what the app does *for them*), facts before slogans, spec register vs buyer register,
jargon, the machine tells and spec voice, the order of edits, target-language writing (the
cold read with the source out of sight, the Hebrew traps, alignment across locales), and
`measure_copy.py`.

**Task skills call it twice:** before drafting (the principles) and after (the pass).
Today they call it only at the end. It owns no surface: it does not decide content and does
not write a listing, a profile, a page or a post from nothing. Its description says so, and
names the skills that do.

**Renamed** because "copy-edit" tells the model *editing*, and the skill's name is what
decides when it loads.

### Layer 3 — the task skills

They exist, except one:

| Surface | Skill |
|---|---|
| The product profile | `app-profile` |
| Name, subtitle, one-liner, README | `app-identity` |
| Store listing text, both stores | `store-metadata-writer`; per store `app-store-metadata`, `play-store-metadata` |
| Screenshot storyboard and captions | `appstore-media` |
| A site page's structure | `page-builder` |
| A site page's words | `article-writer` |
| Launch and release posts | `announce` |
| Replies to store reviews | `app-store-reviews-responder`, `play-store-reviews-responder` |
| **In-app strings — the source wording** | **none.** `apple-localization` and `capacitor-localization` translate strings and find hard-coded ones; nothing writes the English a button or an error says |

**Surface rules move to their surface.** The rows of the new surface table in `copy-edit`
go to the skill that owns that surface — "a subtitle never carries an unexplained acronym"
to `app-identity`, "a caption is 5–8 plain words with a verb" to `appstore-media`. Each rule
lives once; `ci.py` already reports a sentence copied between two skills.

### Layer 4 — the consistency audit

A separate skill because it is triggered differently: "check the whole portfolio" or
"do the stores agree", not "write this". It reads every surface of an app side by side and
reports drift; fixing goes back through the task skill that owns the surface. `price-sync`
already does exactly this for prices, and stays the owner of prices.

## What was rejected

- **One skill that writes everything** (the edited `copy-edit`). It would load on the same
  requests as `store-metadata-writer` and the others, and a model that picked it would skip
  their validators, the hub layout and delivery.
- **Craft rules copied into every task skill.** Twenty skills in this repo already point at
  `copy-edit`; copies would drift the day one is edited.
- **A cross-model review step (Antigravity / Gemini) on every text.** Driving `agy` from a
  third-party agent on a consumer plan is against Google's terms, with account suspension
  named, and most users of a public skill do not have it. What it would buy — a reader not
  anchored on the writer — is had for nothing from a fresh subagent given only the target
  text. That cold read becomes an optional step in `writing-style`; a cross-model review
  runs only when the user asks for one.

## The cost, counted on 2026-12-21

- `copy-edit` is named in **51 files** in this repo outside the generated `docs/skills/`
  (119 occurrences), **20 of them skills** in six tracks, and in **12 files** in the hub.
- The hub's `PRODUCT.md` still points at `~/.claude/skills/copy-edit/`, a user-level copy
  from before the skill moved into `shared-track`. That pointer is already stale.
- `plugins/shared-track/skills/store-metadata-writer/places.json` runs `measure_copy.py` by
  path — a rename that misses it fails at release time, not at load.

The rename goes through `factory/check_references.py` before it is committed. A migration
once broke 39 references across two repos, one of them inside an `import`.

## Build order

1. `writing-style`: the rename and every reference in this repo; craft content kept, surface
   rows moved out, the dropped rules restored (a unit-count mismatch is a dropped or added
   claim, never a reason to split or merge; say plainly when no reader of a language checked
   it; who runs this and when), the site repo's name removed, the description with what it is not for.
2. The task skills: each calls `writing-style` before drafting and receives its surface's
   rules.
3. The consistency-audit skill, from §3d of the edited `copy-edit`.
4. In-app strings: a task skill, or a step in `apple-localization` — decided when built.
   **Built as its own skill, `ui-strings` (shared-track):** the source wording is the same
   craft on Apple, Android and Capacitor, and Android has no localization skill to hold it.
5. The hub: `PRODUCT.md`'s map and its stale path, in the hub's own commit.
6. CI, a minor version bump (behaviour changes), deploy, a new session to check it loads.
