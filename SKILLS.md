*English · [עברית](SKILLS.he.md)*

# Skills and tracks

The rule that decides where a skill lives: **a skill needed while working on an app
lives in the factory, inside the track it belongs to; a skill needed only while standing
inside one particular project lives in that project.**

For how loading and deployment work, see [HOW-IT-WORKS.md](HOW-IT-WORKS.md). For the skills
that drive other skills, and the order they run them in, see
[ORCHESTRATION.md](ORCHESTRATION.md).

**For one skill** — what it is, what it needs before it will run, and the steps it works
through — see its page under [docs/skills/](docs/skills/README.md). Those pages are
generated from the skills themselves; this file is the map of how they fit together.

---

## The tracks

Skills are grouped into tracks, and a track is enabled **per repo**, in that repo's own
`.claude/settings.json` — written by `factory/enable.py`, or from one central registry
when RepoGuards is installed.

**The guards are not here.** `RepoGuards` is its own marketplace and is **optional**. It
decides where tracks load from one central registry, which is the right answer once you
work across several repos. Without it, `factory/enable.py` enables tracks per repo.

| Track | Skills | Intended for |
|---|---|---|
| `apple-track` | 17 | app repos |
| `android-track` | 10 | app repos |
| `shared-track` | 7 | app repos **and** the hub |
| `writing-track` | 6 | wherever customer-facing text is written — app repos, the hub, the website. Required beside `apple-track`, `android-track`, `capacitor-track`, `windows-track` and `linux-track` |
| `web-track` | 7 | the website |
| `capacitor-track` | 2 | app repos |
| `design-track` | 1 | apps and the site alike |
| `windows-track` | 4 | desktop app repos that ship on Windows |
| `linux-track` | 2 | desktop app repos that ship on Linux |
| `announce-track` | 1 | any repo you announce from — an app's, a tool's, a site's |
| `factory-setup` | 1 | **everywhere** — see below |

*Counted from disk, and checked: `factory/check_skills.py` fails when a number written
here stops matching what is on disk. Copied counts were wrong repeatedly, which is why
they are no longer trusted to a person's memory.*

---

### Apple track — 17

`ship-apple-app` · `app-store-deliver` · `app-store-metadata` ·
`app-store-review-compliance` · `app-store-reviews-responder` · `apple-credentials` ·
`code-signing-provisioning` · `apple-app-store-screenshots` · `appstore-media` ·
`apple-bug-flow-review` · `apple-hig-design-review` · `notarize-and-distribute` ·
`macos-direct-distribution` · `direct-licensing` · `apple-icon-generator` · `aso-keywords` ·
`apple-localization`

**Note:** several of these look generic — an icon generator, localization — and are not.
They are specific to Apple's system: `.xcstrings`, ASO fields that exist nowhere else.

### Android track — 10

`play-store-ship` · `android-credentials` · `play-store-compliance` ·
`play-store-metadata` · `play-store-media` · `android-icon-generator` ·
`play-store-deliver` · `play-store-reviews-responder` · `android-run-device` ·
`android-localization`

### Shared track — 7

* **Cross-store tooling:** `release-app` (the release orchestrator: every route, first or
  update) · `app-identity` (deciding the name for every store) · `ui-strings`
  (the text inside the app).
* **Hub skills:** `app-profile` · `store-metadata-writer` · `price-sync` · `privacy-scan`
  (what the code does with data, and the policy text that follows from it).

The hub skills run while you work on an app but write straight into the hub, which is
why they must be shared rather than living in either place.

### Writing track — 6

Everything a customer reads, wherever it ends up. Separate from the shared track because
a website writes copy too, and has no use for release order or prices.

* **The craft:** `writing-style` (how every sentence is written and edited).
* **The writers:** `page-copy` (the words of an app's page, one file in the hub that the
  site builds from) · `translate-copy` (what a sentence says in another language, and the
  app's glossary — called by each surface's own translator).
* **The readers:** `copy-review` (reviews one text and rewrites nothing; the only skill
  that sends a text to another model, and only on the owner's word) · `copy-audit`
  (whether the surfaces agree with each other).
* **The orchestrator:** `content-flow` (the order, in full or as an update that says
  which texts a change touches). See [ORCHESTRATION.md](ORCHESTRATION.md).

### Design track — 1

`frontend-design`. Entirely generic, and needed anywhere a user interface is built —
HTML/CSS inside a Capacitor app or on the site.

### Windows track — 4

`windows-direct-distribution` · `windows-local-build` · `microsoft-store-ship` ·
`microsoft-store-media`

* **`windows-direct-distribution`** — a Windows installer, downloaded from your own
  server, that updates itself through WinSparkle, signed with the same EdDSA key as
  Sparkle on the Mac, with a feed of its own. The Windows half of
  `macos-direct-distribution`. No Authenticode signing, by design for now.
* **`windows-local-build`** — the same installer built on a Mac with no GitHub
  Actions: cross-compiled with cargo-xwin and NSIS, then installed and self-tested in a
  local Parallels VM, x64 and arm64 side by side.
* **`microsoft-store-ship`** — the Microsoft Store, as an MSIX the Store signs: the name
  and identity from Partner Center, a build without the updater, a package installed and
  checked in the VM, and the submission filled up to the Submit button.
* **`microsoft-store-media`** — the pictures of a Microsoft Store listing: desktop
  screenshots in every listing language, the 300×300 tile and the hero art, captured
  from the app running in the VM and fitted to the Store's rules. Captions are a text
  field there, written by `store-metadata-writer`.

A track of its own because a repo that ships only on Windows has no use for the
seventeen Apple skills.

### Linux track — 2

`linux-local-build` · `linux-direct-distribution`

* **`linux-local-build`** — a Tauri app's deb and AppImage, for x64 and ARM, built on a
  Mac with no GitHub Actions: inside an Ubuntu 22.04 root kept in a Parallels VM, so the
  packages run on older systems, then installed, opened as an ordinary user,
  photographed and removed. For an AppImage it lists what was packed and under what
  licence, and fails on the GPL and the AGPL.
* **`linux-direct-distribution`** — the two packages published from your own server: a
  deb that says a newer version exists and opens the download page, an AppImage that
  updates itself through Tauri's updater, the upload order that never writes over a
  published version, and what the libraries an AppImage packs oblige its publisher to.

Two skills and not one, for the reason Windows has two: the first builds and checks
with no credential and publishes nothing; the second holds the signing key and the
order in which things go up. **The deb path has been run, and the AppImage has been built and opened
on a bare system; Tauri's updater on Linux and publishing an AppImage have not**, and
both skills mark each step that is written from documentation alone. Flathub, Snap
and rpm are not covered.

A track of its own, like Windows: there is no store here, and a repo that ships only
on Linux has no use for the others.

### Announce track — 1

`announce`. The posts that announce a release, a launch or an article — Hacker News,
Reddit, LinkedIn, X, Bluesky and dev.to/Medium copies — written from one source of truth
into the hub's campaigns folder (a git-excluded folder when there is no hub), then checked against each channel's mechanical rules by
`check_drafts.py`: an HN title past 80 characters, Markdown in an HN comment, a
cross-post whose front matter is not first or that has no canonical URL, Markdown in a
LinkedIn post. It posts only when asked — one post at a time, each after an explicit yes,
in a browser the user is already signed in to — and never signs in or creates accounts.
A track of its own because it loads in repos that are not apps at all.

### Web track — 7

`page-builder` · `web-design-guidelines` · `web-seo` · `seo-measure` ·
`content-planner` · `article-writer` · `content-site-structure`. Page structure, SEO, and site review — plus
the content-site scaffold, which is the one skill here that runs **only when the user
asks for it by name**: it writes a repo's whole content tree, so it must never start
because a site happened to be mentioned.

Search is four skills, because the four run at different paces. `web-seo` owns whether
a page *can* be found: it audits the markup, the sitemap and crawler access, repairs
them, and is the gate before a publish, the check after a new page, and the weekly look
at the live site. `seo-measure` owns whether it *is* found: every 28 days it takes the
reading, records it, and judges it against an exposure target the owner approved; it
also carries a dated account of how classic search, AI answer engines and agents pick
sources, and re-checks the facts in it that are likely to have moved. `content-planner`
decides what to make next — one ranked backlog from real demand and from what
competitors hold — and writes the brief. `article-writer` writes from the approved
brief — only from material that exists, in every language the site ships — and returns a
claims ledger. Nothing runs on its own: one command says when the reading and the live
check are next due. None of the four assumes an app: a site with no product in a store
uses them the same way.

### `factory-setup` — 1

`factory-setup`, and one `SessionStart` hook. **This is the only track that is on
everywhere**, and that is exactly what it is for: a repo where nobody enabled a track
loads no skills, and looks identical to a repo where the skills decided they were not
relevant. Both are silence. The hook says so once per repo, and the skill turns the
right tracks on.

With RepoGuards installed, its `register-project` and `deploy` skills do the same job from a
central registry, for someone working across many repos. Neither is required.

### Local skills

A project can carry skills of its own, in its `.claude/skills/`. A site repo might hold
`add-app-to-site`, `translate-site`, `reference-page` — each edits only that site's own
assets, so there is no reason for them to load in the factory or in an app.

A local skill should declare what it owns in that repo's `.claude/owns.json`, so a
session standing elsewhere is refused rather than silently bypassing it. The factory
reports any local skill that no declaration covers.


---

## Apple ↔ Android: what is mirrored, and what is not

| Role | Apple | Android |
|---|---|---|
| Build and upload | `ship-apple-app` | `play-store-ship` |
| Certificates and signing | `apple-credentials` + `code-signing-provisioning` | `android-credentials` — one, because Android has no provisioning profiles |
| Store policy | `app-store-review-compliance` | `play-store-compliance` |
| Listing files | `app-store-metadata` | `play-store-metadata` |
| Listing delivery | `app-store-deliver` | `play-store-deliver` |
| Media | `appstore-media` (produce) + `apple-app-store-screenshots` (conform one image) | `play-store-media` — one, because Play has no per-device size table |
| Icons | `apple-icon-generator` | `android-icon-generator` |
| Reviews | `app-store-reviews-responder` | `play-store-reviews-responder` |
| ASO | `aso-keywords` — the hidden 100-character field | none: Play has no keywords field. Its visible copy is written by `store-metadata-writer`, to the rules in its `play.md` reference |
| Getting a build onto a device | — | `android-run-device` |
| Design review | `apple-hig-design-review` | **a gap.** No Material or Android accessibility review exists here |
| Bug and flow review | `apple-bug-flow-review` | `capacitor-bug-flow-review` covers a web shell; **native Android is a gap** |
| In-app localization | `apple-localization` | `android-localization` for `strings.xml`; `capacitor-localization` for the JS and HTML of a web shell |
| Distribution outside the store | `macos-direct-distribution` (the target and its updates) + `notarize-and-distribute` (each release) + `direct-licensing` (a paid build) | — Android ships through Play here. Windows and Linux each have a track of their own |

**The two gaps are real and named on purpose.** A parity table that quietly omitted
them would read as completeness. Where a skill exists on one side only, that side's
skill says so in its Boundaries.

**Why some roles are one skill and some are two.** Each split was decided from what the
work actually is, not from symmetry. Apple has two credential skills because creating a
certificate and diagnosing a build that will not sign are different jobs with different
inputs; Android has one because there is one artefact. Apple has two media skills
because producing a set and conforming a single image are different scales of work.

## Who owns what

One topic, one owner. Everything else draws from it. This is the table that decides
which skill to reach for when two look plausible — and each skill's own `Boundaries`
section says the same thing from its side.

| Topic | Owner | Who draws from it |
|---|---|---|
| The app's name, subtitle, Google Play short description, and the README identity block | `app-identity` | every metadata, ASO and media skill; runs before all of them |
| The product profile everything is written from, and which voice family the app belongs to | `app-profile` | the three writers — `ui-strings`, `page-copy`, `store-metadata-writer` — and `translate-copy`, `copy-review`, `appstore-media` |
| Listing text for every store — App Store, Google Play, Microsoft Store — from one brief the owner approves | `store-metadata-writer` | `app-store-metadata` and `play-store-metadata` store and check their store's files; `microsoft-store-ship` reads the Microsoft files the writer wrote |
| What each store allows, shows and rejects | `store-metadata-writer`'s rule files — `apple.md`, `play.md`, `microsoft.md` | every skill that names a store rule points there; none restates it |
| The per-store files and their validation | `app-store-metadata` · `play-store-metadata` | the two delivery skills read what they produce. The Microsoft Store has no such skill: the writer writes its files |
| Uploading a listing | `app-store-deliver` · `play-store-deliver` · `microsoft-store-ship` | nobody — they are the send surface |
| Building, signing and uploading a binary | `ship-apple-app` · `play-store-ship` · `microsoft-store-ship` | nobody |
| The canonical media tree | `appstore-media` | `apple-app-store-screenshots` writes into it; the delivery skills stage from it |
| The Microsoft Store's screenshots and images | `microsoft-store-media` | `store-metadata-writer` writes their captions; `microsoft-store-ship` uploads them |
| What the update window of a direct download says | `store-metadata-writer` (the notes, in `store/direct/`) | `macos-direct-distribution` · `windows-direct-distribution` put them in the appcast; `linux-direct-distribution` in the AppImage's feed |
| Building a Linux package, and the list of what an AppImage packs with its licences | `linux-local-build` | `linux-direct-distribution` publishes only a package it checked |
| Publishing a Linux package, its update notice and its update feed | `linux-direct-distribution` | `release-app` calls it at the shipping step |
| The 100-character keyword field | `aso-keywords` | `app-store-metadata` writes what it decides; `store-metadata-writer` gets the terms each visible field should carry, and writes the copy |
| Certificates and credentials | `apple-credentials` · `android-credentials` | every skill that signs or uploads |
| A price, everywhere it appears | `price-sync` | nobody — and it never changes one |
| A paid direct build, from checkout to licence key | `direct-licensing` | `macos-direct-distribution` hands over to it; `price-sync` propagates the price it records |
| How every customer-facing sentence is written | `writing-style`, and its `human-voice.md` reference | every skill that writes copy reads it before drafting and runs it after |
| How each kind of product sounds | `writing-style`'s `voice-families.md` reference — five cards | every writer reads the card the profile names. A project's `PRODUCT.md` only assigns apps to families, and may add a card |
| The source wording of the strings inside the app | `ui-strings` | `translate-copy` writes it in each language; `apple-localization` · `android-localization` · `capacitor-localization` place it |
| What each platform's interface text must look like | `ui-strings`' platform files — `apple.md`, `android.md`, `windows.md`; Linux has none, and follows the shared file's convention | `ui-strings`; the two compliance skills judge the result |
| What a sentence says in another language, and the app's glossary | `translate-copy` | every surface's translator hands it the strings and writes what comes back |
| The words of an app's web page — its card sentence, hero and meta strings included | `page-copy` | the site's own skill builds from it; it never writes them. `copy-audit` compares the site with it |
| A review of any customer-facing text | `copy-review` | every writing skill calls it; it rewrites nothing |
| What the app does with data, and the privacy text | `privacy-scan` | the site builds the page from it; the two compliance skills fill the store forms |
| Whether an app's surfaces agree with each other | `copy-audit` | nobody — it reports, and the owner of each surface fixes |
| The order a release happens in | `release-app` (per route: a first or an update) | it drives the rest |
| The order the texts are written in, and which texts a change touches | `content-flow` | the two release orchestrators call it at their copy stage |

How the copy skills hand work to each other, where each rule lives and how to change
one: [docs/maintenance/2-copy-system.md](docs/maintenance/2-copy-system.md).

---

## The Capacitor path

Capacitor apps are web apps in a native shell, and Apple's standard quality skills —
which look for `.strings` files and native UI — do not apply to them. Hence a dedicated
track:

* **`capacitor-localization`** — checks strings in JavaScript and in HTML templates,
  catches silent translation failures (a Hebrew key shown to an English user), and
  verifies that language templates are siblings rather than merely adjacent.
* **`capacitor-bug-flow-review`** — QA for the seam between the web app and the mobile
  shell. It carries a catalogue of known Capacitor traps (no Web Share in the Android
  WebView, the familiar performance bottlenecks) and how to inspect the WebView from a
  desktop browser.
