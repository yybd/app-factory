*English · [עברית](2-copy-system.he.md)*

# 2 — The copy system: who writes what, who hands what to whom, and where each rule lives

**Type:** a map for maintenance. **Status:** in effect 2026-12-27.

This is the one page that shows the skills that write about an app as a system. Each
skill's own `SKILL.md` is the authority for what it does; this page says how they fit, and
where to make a change so that it is made once. When this page and a skill disagree, the
skill is right and this page is fixed in the same commit.

---

## 1. The principle

**One writer per surface decides what is said. One file per store or platform decides
the form. One file decides how a sentence is built, and one how each kind of product
sounds.** Nothing else restates any of them: a skill that needs a rule points at its
home.

| Question | Its one home |
|---|---|
| What the app is, does and is for | `<slug>/profile.md` in the hub — `app-profile` |
| The name, subtitle, Play short description | the app repo's README identity block — `app-identity` |
| How a sentence is built; what reads as machine-written; Hebrew phrasing | `plugins/writing-track/skills/writing-style/references/human-voice.md` |
| How each kind of product sounds | `plugins/writing-track/skills/writing-style/references/voice-families.md` — five cards |
| Which family an app belongs to | the profile's header line `- **Voice family:** <key>` |
| What a store allows, shows and rejects | `plugins/shared-track/skills/store-metadata-writer/references/` — `apple.md`, `play.md`, `microsoft.md`, and the guide `stores.md` |
| What interface text looks like on a platform | `plugins/shared-track/skills/ui-strings/references/` — `apple.md`, `android.md`, `windows.md`, and the guide `platforms.md` |
| What a term is called, in every language | `<slug>/glossary.md` in the hub — `translate-copy` |
| The slots of an app's page and their limits | `plugins/writing-track/skills/page-copy/references/page-template.md` |

---

## 2. The three writers

They work the same way, on purpose: **a brief the owner approves → the text → the
checks → the text shown for approval, in the language the owner chooses → for each
correction, "one sentence or a rule?"**.

| | In the app | The app's page | The stores |
|---|---|---|---|
| Skill | `ui-strings` (shared-track) | `page-copy` (writing-track) | `store-metadata-writer` (shared-track) |
| Reads | the profile, the code, the strings shipped | the profile | the profile, the README identity block, the media |
| Its brief | platforms, glossary, voice, what is wrong today | reader, the one thing, voice, terms, full blocks, media needed | reader, the one thing, voice, terms, per store, left out, media needed |
| Form comes from | its platform file | `page-template.md` | the store's rule file |
| Writes | the app's string catalog, in the app repo | `<slug>/site/page.md` | `<slug>/store/brief.md`, and each store's fields under `<slug>/store/` |
| Other languages | the platform's localization skill → `translate-copy` | the site's translator → `translate-copy` → `page.<lang>.md` | `app-store-metadata` / `play-store-metadata` → `translate-copy`; for the Microsoft Store the writer calls it |
| Review | `copy-review` | `copy-review` | `copy-review`, against section 5 of the rule file |
| Then | a build carries it | the site's own skill builds from it | the delivery skills send it |

**The app's words lead.** A term decided in `ui-strings` goes into the glossary; the page
and the listing follow it.

**No writer keeps a list of banned words or a voice of its own.** The voice is the card;
the patterns are in `human-voice.md`.

---

## 3. The stores

| | App Store | Google Play | Microsoft Store |
|---|---|---|---|
| Rule file | `apple.md` | `play.md` | `microsoft.md` |
| Words written by | `store-metadata-writer` | `store-metadata-writer` | `store-metadata-writer` |
| Files stored and validated by | `app-store-metadata` | `play-store-metadata` | the writer itself |
| Keywords | `aso-keywords` researches the field; the writer gets its terms | none | seven phrases, written by the writer in each language |
| Screenshots | `appstore-media` | `play-store-media` | `microsoft-store-media` |
| Captions | on the image — `appstore-media`, from the brief's terms | on the image — `play-store-media` | a text field — the writer, from the media skill's `shots.md` |
| In-app purchase text | the writer; `app-store-metadata` builds the folder | the writer | the writer (`addons/`) |
| Sent by | `app-store-deliver` (run by `ship-apple-app` after its upload) | `play-store-deliver` | `microsoft-store-ship` |

Without a hub there is no profile and no brief. `app-store-metadata` and
`play-store-metadata` then write directly, in the repo's own tree, and hold to the same
three stops. The Microsoft Store has no writer without a hub: `microsoft-store-ship`
says so, and adapts another store's text only with the owner's yes.

---

## 4. The order, and who holds it

```
app-identity → app-profile (asks the voice family)
      │
      ├─ ui-strings ──► localization skill ──► translate-copy          in the app
      ├─ page-copy  ──► site's translator ──► translate-copy           the page
      ├─ privacy-scan                                                   the privacy text
      ├─ appstore-media · play-store-media   (answers "Media needed")  the media
      └─ aso-keywords ─► store-metadata-writer ─► app-store-metadata   the stores
                                               ─► play-store-metadata
                                               ─► its own Microsoft files
                    every text ──► copy-review
                    all of them ─► copy-audit ──► delivery, by name
```

| Who | Holds |
|---|---|
| `content-flow` | the order of the texts, which texts a change touches, and the wait at every stop |
| `release-app` | a release, per route: it reads what the code builds, what is live and what is recorded, then runs the launch steps on a first route and the update steps on a live one — compliance, the binary, the privacy URL, version, build, sending, the state file. It calls `content-flow` for the texts, a full run or an update run by the route's state |
| `microsoft-store-ship` | the Microsoft Store's package and submission, at `release-app`'s shipping step |

---

## 5. Where a correction goes

Every writer ends a correction with the same question. The answer decides the file:

| What the correction teaches | Where it is written |
|---|---|
| How a sentence is phrased, in any language | `human-voice.md` |
| How this kind of product sounds | its card in `voice-families.md` |
| How this one app differs from its family | the profile, under `### Voice — differs from the family` |
| A term | `<slug>/glossary.md` |
| A store's limit or rejection | that store's rule file, with its source and date |
| A platform's convention | that platform file, with its source and date |
| How a writer works — its brief, a slot, the order of its steps | that writer's `SKILL.md` or template |
| A fact about the app | the profile, or the README identity block — never the text that quoted it |

---

## 6. How to change the system

Each of these is described in full where it lives; this is the index.

| Change | Where the steps are | What else moves |
|---|---|---|
| Add, change or remove a **voice family** | `voice-families.md`, *How to maintain it* | the profiles that name the key |
| Add or remove a **store** | `stores.md` (the store writer's guide), *How to maintain them* | the writer's *The stores* table; section 3 here; `SKILLS.md` *Who owns what*; `content-flow` stage 7 |
| Add or remove a **platform** for interface text | `platforms.md` (the in-app writer's guide), *How to maintain them* | the writer's *The platforms* table |
| Update a **store rule** after the store changes it | read the store's own page; change the line, its mark and section 8 of the rule file | nothing — no other file holds it |
| Add a **writer** for a new surface | a new skill with the five stops of section 2 | section 2 here; `content-flow`'s table; `copy-review`'s list of callers; `SKILLS.md` |
| Change the **page's slots** | `page-template.md` | the site skill's slot-to-markup map, in the site's repo |

**Certainty marks.** A line in a rule file is *documented* (read on the store's or
platform's own page, dated), *observed* or *house* (ours, said so), or *not established*
(listed so nobody turns it into a rule). A new line without a mark is not added.

---

## 7. The checks

| Check | Catches | Does not catch |
|---|---|---|
| `python3 factory/ci.py` | a skill naming a skill that does not exist, a missing section, generated pages out of date, the two languages of a document drifting in structure | two skills that both claim one topic |
| `copy-review`, on each text | a wrong fact, a question a cold reader cannot answer, a breach of the store's rules | — |
| `copy-audit`, on an app | the profile, the stores and the site disagreeing; with `--strings`, a glossary term the app or a listing does not use | what a string inside the app claims; the privacy text |
| A read of sections 1–3 of this page against the skills | a second home for a rule, a writer restating a store rule | — |

**The last row is done by a person or a session, not a machine.** Do it after any change
to a writer, a rule file or an orchestrator. Three greps find most of what goes wrong:

```bash
grep -rn "both stores\|two stores" plugins/ --include=SKILL.md
grep -rn "Banned:\|banned words" plugins/ --include=SKILL.md
grep -rn "PRODUCT.md" plugins/ --include=SKILL.md
```

The first should return only lines about two stores in one delivery session; the second
nothing; the third only lines that call `PRODUCT.md` the family table.

---

## 8. Known gaps

Named so nobody takes the map for complete.

- **The update window's notes have not been through a real release.** The writer
  leaves them in `store/direct/`, and both appcast scripts embed them; nobody has yet
  looked at the window Sparkle or WinSparkle draws from them.
- **A native Windows app's strings** (`.resw`) have no localization skill. A web layer
  — Capacitor, Tauri, React Native — is `capacitor-localization`'s.
- **`copy-audit` compares terms, not claims,** between the app's strings and the
  listing; what a string claims is checked by `copy-review` on that text alone.
- **Screenshots and the Microsoft Store's listing have no orchestrator**:
  `microsoft-store-media` and `microsoft-store-ship` are run on their own.
- **The limits not yet read on a store's own page** are listed in section 8 of each rule
  file.

## 9. Decisions recorded here

Owner's decisions of 2026-12-27, each written into the file that owns it:

| Decision | Where it lives |
|---|---|
| Apple release notes have one place in a hub: `release-notes/<version>/` | `app-store-metadata`'s scaffold script and spec |
| A price found in store text or on listing media is reported, not synced | `price-sync`, step 4 |
| Nothing about how the app is sold goes on a screenshot | `apple.md` §5 (house), `appstore-media`'s caption guide |
| A reply to a review opens with the thing the person said | `human-voice.md` §3; both reviews responders |
