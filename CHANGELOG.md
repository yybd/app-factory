# Changelog

One version across all eleven tracks, because they are not independent: a delivery script
runs `writing-track`'s copy measurer, `price-sync` reads `apple-track`'s credential
resolver. Per-track versions would need a compatibility matrix, and an unmaintained
compatibility matrix is worse than no version.

**A version is how an update reaches anyone.** `claude plugin update` acts when the
version moves, so a change that does not bump it is a change nobody receives.

This project follows [semantic versioning](https://semver.org). Before 1.0, a minor
bump may change a skill's behaviour; a patch fixes something without changing what a
skill does.

## Unreleased

- **Every change to a skill gets a second reader.**
  [docs/maintenance/4-changing-a-skill.md](docs/maintenance/4-changing-a-skill.md) says
  where a new rule belongs and what a reader outside the conversation checks. The commit
  carries a `Skill-review:` line, and a release stops on a change that has none.
  `ui-strings`, `page-copy` and `store-metadata-writer`, which turn a correction into a
  rule, now send it through that procedure, and never into an installed copy.
- **A sentence names what it is about.** `writing-style` has a new rule: "everything",
  "this", "it" and "nothing" are replaced by the thing, in the source language as well as
  the translation. "Everything happens on this Mac. Nothing is uploaded" becomes "Your
  recordings and transcripts stay on your Mac".
- **Explaining something the reader has not met.** `writing-style` has new rules for a
  format, a protocol or a new kind of document: say what it is, in terms the reader
  knows, before what it gives. For any text: keep the general statement when the example
  alone would be taken for the whole, and mark the example as one; replace a class word
  that raises a wrong question ("the program", said of code inside a file); and write
  "the" only where the reader can tell which one.
- **`ui-strings` treats one corrected string as a sample.** After a correction it reads
  the whole catalog in every language for the same fault, checks in the code which
  strings are still shown, and shows one table before changing anything. It also checks
  that a control quoted in a hint is spelled as on screen, and names the store
  screenshots a changed string appears in.
- **`translate-copy` sends a vague source sentence back** instead of translating it
  faithfully into a second vague one.
- **Update notes in Hebrew and Arabic read right to left.** `macos-direct-distribution`'s
  `make_appcast.sh` marks each language's notes with `dir="auto"`.

## 0.32.0

- **After a change, one command says what else to update.** `factory/what_to_update.py`
  reads what changed since the last release and lists the places it reaches — the
  changelog, the index in both languages, the orchestrators, a hub's own map of the
  skills, any file that still uses an old name — with what is done and what is not. A
  commit prints what is left. The table is in
  [docs/maintenance/3-updates.md](docs/maintenance/3-updates.md).
- **`privacy-scan` writes by `writing-style`.** It reads the rules before writing and runs
  the pass after, on every run. A disclosure is never shortened for style, and the fact
  check now comes after the pass. Writing the text needs `writing-track`; the scan does not.
- **A style rule reaches every writer, and that is checked.** `factory/check_style.py`
  fails when a skill that writes text does not read `writing-style`, or keeps a copy of
  its rules, or when a new skill has not said whether it writes.
- **`writing-style` has three more rules**, from corrections of product pages: "by itself"
  is written as the user's action and then the visible result; the main sentence holds
  one idea with an example of a real task; a sample is introduced by what it is and what
  is seen in it.
- **`store-metadata-writer`'s brief holds one idea.** The one thing a visitor must take
  away is what the user does and what they get, with an example, and is read alone before
  it is shown.
- **`page-copy`'s proof reads a price whose key has dots in it**, such as a
  subscription's product id.
- **`aso-keywords` gives way to the name.** A stronger search term that says less about
  what the app does goes to another field.
- **An app's name says what the app does, first of all.** `app-identity` now puts this
  before search: the store name says it alone, or is a brand with a short description,
  and is tested on a reader who sees only the name. It holds for released apps too: the
  skill gives the current name a verdict, says what each store lets you change and what
  the change touches, and can check several apps in one table. It still changes no name
  without you.

## 0.31.0

A minor: two skills do more than they did. The Linux build opens an AppImage on a bare
system and can pack it again, and a new version is compared with what the website
shows. Nothing stops working; [UPGRADING.md](UPGRADING.md) says what appears.

- **The AppImage path was run, and `linux-local-build` does what the run needed.** An
  AppImage is now opened in a second root — a Debian with no WebKit and no GTK — and
  passes only when the WebKit that ran came from inside the file. A script of the
  project (`LINUX_APPIMAGE_PREPARE`) takes out what may not be given, such as a GPL
  library, and the file is packed again; the x64 copy is opened under Rosetta with the
  AppImage mark cleared. A failed licence check now leaves its lists behind instead of
  losing them. `linux-direct-distribution` says what one app built for a release — the
  licence texts, a statement of what the bundler changes in the libraries, and the
  sources as one archive — and offers the deb's notice as the tested way for an
  AppImage to announce a version. Still not run: Tauri's updater on Linux, and
  publishing an AppImage.

- **A new version reaches the website too.** When a version goes live, `release-app` (step
  8b) and the skills that upload it (`macos-direct-distribution`, `ship-apple-app`,
  `play-store-ship`, `windows-direct-distribution`, `microsoft-store-ship`, `linux-direct-distribution`)
  compare the version beside each download link of your site with what is live, and ask
  before the site is published. It needs `$SITE` and a `versions` script in that repo;
  without them nothing changes. What the script has to do is in
  [the site contract](docs/contracts/site.md).

## 0.30.0

A minor: a new track. App Factory now ships outside the stores on Linux as well as on
the Mac and on Windows. Nothing stops working; [UPGRADING.md](UPGRADING.md) says what
appears.

- **A Linux track.** `linux-track` holds two skills. `linux-local-build` builds a Tauri
  app's deb and AppImage, for x64 and ARM, on a Mac with no GitHub Actions: in an
  Ubuntu 22.04 root kept inside a Parallels VM, so the packages run on older systems
  (the script prints the glibc each binary needs), x64 through Rosetta. It wakes the VM
  for as long as it runs, then installs each package, opens it as an ordinary user on a
  virtual screen, takes a picture and removes it. `linux-direct-distribution` publishes
  them from your own server: a deb that announces a newer version and opens the
  download page, an AppImage that updates itself through Tauri's updater, a publish
  script that refuses to write over a published version and reads every file back, and
  the three things the LGPL asks of whoever publishes an AppImage. Both came from a
  working deb release of one app.
- **What has been run and what has not is written in the skills.** The deb path was run
  on both architectures. **No AppImage has been built or published through these
  skills**: every AppImage step is marked not tested, and each skill's `LESSONS.md`
  lists the questions the first run settles. x64 was built and checked under Rosetta,
  never on an x64 computer. `linux_publish.sh` was run for its checks only; it has not
  uploaded a release.
- **A licence check of what an AppImage packs:** `appimage_licenses.py` maps every
  packed binary to the system package it came from, reads that package's copyright
  file, and exits 1 on the GPL, the AGPL, a binary no package owns, or a package it
  could not settle and no person approved. It writes the list of source packages at
  their exact versions. Not a legal review, and it says so in its output.
- **`release-app` reads a seventh route, direct for Linux** — from a
  `tauri.linux.conf.json` or a `deb` / `appimage` target, never from Tauri's default
  targets — and calls the two skills at its shipping step.
- **`enable.py` and the session-start offer propose the track** on
  `tauri.linux.conf.json`.
- **Small additions where Linux changes something:** `privacy-scan` scans a desktop
  app's update check per platform; `app-profile`'s template lists Linux; `ui-strings`
  says Linux has no rule file of its own; `store-metadata-writer`'s direct-channel notes
  are read by the Linux skill too; the keys contract has a place for Tauri's updater
  key. `app-identity` is unchanged: Linux has no store name to settle.
- Flathub, Snap, rpm and an apt repository are not covered.

- **`writing-style`: a sentence does not vouch for the text.** A new rule in
  `human-voice.md` §3, and a row in its table of tells: a sentence that says what the
  page will say, or how carefully it was checked, is deleted, and the evidence is
  written once, where the claim is made. From an owner's correction on a product page.

## 0.29.0

**This version needs something from you: read [UPGRADING.md](UPGRADING.md) before updating.**

- **Two skills in `apple-track` are renamed, so every platform's skill starts with its
  platform:** `localization-i18n` is now `apple-localization` and `app-icon-generator`
  is now `apple-icon-generator`, beside `android-localization`, `capacitor-localization`
  and `android-icon-generator`. Nothing in either skill changed but its name.
- **`app-store-deliver` is shorter: 565 lines to 390.** The steps, the commands and
  every stop stay in `SKILL.md`; the reasons and the cases moved to four new reference
  files — `staging.md`, `live-diff.md`, `deliver-run.md`, `review-attachment.md` — and
  into the two that existed. No sentence was dropped and no behaviour changed.

## 0.28.0

**This version needs something from you: read [UPGRADING.md](UPGRADING.md) before updating.**

- **Search is four skills: `seo-strategist` is split into `seo-measure` and
  `content-planner`, and `web-seo` no longer takes the reading.** `web-seo` owns whether
  a page *can* be found — markup, sitemap, indexability, crawler access — and is the one
  owner of a site's search health, at three points: the gate before a publish, the check
  after a new page ships, the weekly look at the live site. `seo-measure` owns whether it
  *is* found: the 28-day reading, the target, the verdict, the scorecard, and the dated
  knowledge with its refresh. `content-planner` owns what to make next: the backlog, the
  competitor read, the brief, the build checklist, the off-site board. The site's record
  is read as it is.
- **`audit.py --gate <file>`**: the audit as a publish gate. It fails only on a finding
  that keeps a page from being found (title, description, canonical, hreflang, sitemap,
  orphan, a `noindex` that is not a 404) and only when the finding is not already listed
  in the gate file, so a site with old faults can turn it on today.
- **`seo_state.py due`**: one line per clock — how old the last reading and the last
  live check are, and when each is next due. Nothing runs on a schedule; this is the
  reminder.
- **`article-writer`** follows the descriptor's `articles.source` outside the site's
  repo, and runs `articles.import_command` before the build.
- **`deploy.py` no longer deletes the copy it has just installed.** Pruning the plugin
  cache kept only the version the *first* entry in `installed_plugins.json` named; a
  track enabled per project has one entry per project, and when an older one came first
  the new version's folder was removed straight after the reinstall, leaving "installed
  copy is missing from disk". Every version any entry names is now kept
  (`factory/tests/test_deploy_prune.py`).
- **`page-copy`: the eyebrow may be 8 words**, up from 6. It carries the reader and the
  platform, and both pilot pages were approved at seven and eight.

## 0.27.0

**This version needs something from you: read [UPGRADING.md](UPGRADING.md) before updating.**

- **One release orchestrator: `release-app` replaces `launch-app` and
  `prepare-app-release`.** The two asked "first or update?" once, of the app, and an app
  live as a direct download and new in a store fitted neither. `release-app` asks per
  route, on every run. Its `plugins/shared-track/skills/release-app/scripts/read_routes.py` reads three sources for each of six
  routes — what the code builds (Xcode targets, Sparkle, an Android module, Expo, Tauri,
  electron-builder, NSIS, MSIX), what is live (the stores' public records, the download
  or feed URL, the page), what the hub records (the state file's `Routes` line, the
  profile's `Distribution` line, the page file) — and gives each route one of four
  states: not relevant, first, update, conflict. It changes nothing and signs in to
  nothing; a route it could not read live is classified from the record and marked
  unverified. The skill shows the table, waits, and runs the launch steps on a first
  route and the update steps on a live one, in one run. A conflict stops it. The
  Microsoft Store is a route like the others. `factory/tests/test_release_app_routes.py`
  pins the mixed case, a stale record, a dead URL, no network and no hub.
- **`page-copy` and `translate-copy` carry what two pilot pages taught:** the store's
  public record is read before writing; an app sold on two routes names both prices; a
  `Licence` slot per route; the reader is named in words; no picture twice; alt text is
  written from each language's own capture; a mixed-direction line is checked in the
  build. `human-voice.md`: a headline speaks in the same person as the page under it.
- **The README shows the path of one app, by role**, and reaches `docs/`.

## 0.26.0

**This version needs something from you: read [UPGRADING.md](UPGRADING.md) before updating.**

- **The skills describe one way of working: the migration fallbacks are gone.**
  `copy-audit` no longer falls back to the profile: a site is compared with an app's page
  file only, and an app that is on the site with no page file gets one finding that says
  so and names `content-flow`. The platform tracks now require `writing-track`: the
  translation step of `localization-i18n`, `android-localization`,
  `capacitor-localization`, `app-store-metadata` and `play-store-metadata` stops when
  `translate-copy` is not available instead of translating in place. `app-store-deliver`
  reads screenshots from the canonical media tree only, and an in-app purchase's
  `product.txt` as `key: value` lines only; a file in the earlier one-line form stops the
  creation of a product with a message. Sentences and code comments that told what a skill
  used to do were rewritten to say what it does. Every live app is to be run again through
  `content-flow`; a full run on a live app keeps its name and subtitle, its keyword
  experiments and its glossary.

- **Eight open questions decided, and every skill now says the same thing.** A Mac App
  Store export from an ordinary Xcode project is signed automatically, like iOS, with the
  App Store Connect key; a manual profile remains only for a Tauri Mac App Store build
  (decided 2026-12-27, not yet confirmed by a real Mac App Store export). The card
  sentence, the hero and the meta strings of an app's page have one source, the page file
  `page-copy` writes in the hub: the profile's Derived copy keeps store strings only, and
  `copy-audit` compares the site with the page file. Google Play's short description is
  `app-identity`'s, a new `Play short description` line in the README's identity block;
  the profile no longer holds it, and `store-metadata-writer` and `play-store-metadata`
  read it from the README. `launch-app` requires a hub: without `$APP_HUB` it stops and
  names `factory/init_hub.py`, and the state file kept in the app's repo is gone. The rule
  for an opening — the reader's problem, then how it is removed — moved from
  `app-store-metadata` into `writing-style`, where it holds for any store and for a page.
  `aso-keywords` drafts no visible copy: it hands `store-metadata-writer` the terms each
  visible field should carry, and why. `page-builder` no longer offers a language
  switcher that swaps text in the browser: one rule, a separate URL per language with the
  content in the served HTML.
- **A full read of all 55 skills, and what contradicted itself now says one thing.** iOS
  App Store export is automatic signing with the API key in all three skills that describe
  it; a missing `keystore.properties` fails
  `bundleRelease` in all three Android skills; the name and subtitle live in the README and
  the profile never holds them; a translation's meaning is `translate-copy`'s in every
  localization and metadata skill; App Review notes are written to the hub, where a sync
  does not delete them. Dead fallbacks, duplicated sections and one site's commands and
  product names are gone from generic skills. Removed: the older keyword audit script in
  `aso-keywords` (`allocate.py --check` runs the same audit) and the screenshots reference
  in `app-store-metadata` (nothing pointed at it, and it taught what `appstore-media` owns). Two scripts changed: `sync_from_hub.sh` (Apple) no longer
  advises untracking `fastlane/` in a repo with no hub, and `run-android.sh` finds `adb`
  under `$ANDROID_HOME`.
- **A new track, `writing-track`, and one path for everything an app says.** `writing-style`
  and `copy-audit` move into it from `shared-track`, so a repo that only writes — a website —
  loads the craft without the release skills. **A repo that enabled `shared-track` for
  `writing-style` must enable `writing-track` too**; `factory/enable.py` now proposes it
  wherever it proposes `shared-track` or `web-track`. Four new skills in it: `page-copy`
  (the words of an app's page, one file in the hub that a site builds from),
  `translate-copy` (what a sentence says in another language, and one glossary per app —
  each surface's translator calls it), `copy-review` (reviews one text and rewrites nothing;
  the only skill that sends a text to another model, and only on the owner's word) and
  `content-flow` (the order, in full or as an update that says which texts a change touches,
  with `plugins/writing-track/skills/content-flow/references/impact-map.md`).
- **New: `privacy-scan` (shared-track).** What an app's code does with data, with the
  evidence for each statement, and the policy text that follows — one file in the hub that a
  site builds its privacy page from.
- **Every skill ends with a Report.** What it read, what it wrote or changed, what is left
  open; a skill on the content path adds what it decided and where each sentence comes
  from, and appends the entry to the app's content log. The shapes are in
  `docs/contracts/content.md`, and `factory/check_skills.py` fails on a skill without one.
- `ui-strings` and `store-metadata-writer` end in `copy-review`; `localization-i18n`,
  `android-localization`, `capacitor-localization`, `app-store-metadata` and
  `play-store-metadata` hand the meaning of a translation to `translate-copy` and keep
  their own formats, limits and validators.

## 0.25.0

- **android-localization: the in-app localization of an Android project.** A new skill in
  android-track, with `plugins/android-track/skills/android-localization/scripts/scan_android_strings.py`
  (stdlib): every `res/values*/` against the default — keys missing, extra, empty or
  untranslated, format arguments that differ, plurals without a category the language needs,
  apostrophes aapt rejects, one language in two folders (`values-iw` and `values-he`), the
  per-app language list and the build's locale filter, keys used and never defined, literal
  UI text in Kotlin, Java and layouts. In a Capacitor, Tauri or React Native shell it says the
  interface text is in the web or JavaScript layer and audits the native layer only.
  `ui-strings`, `localization-i18n` and `capacitor-localization` now hand Android to it;
  tested by `factory/tests/test_android_localization.py`.

## 0.24.0

- **writing-style says what good copy sounds like.** Part A of
  `plugins/writing-track/skills/writing-style/SKILL.md` gains how clear, human prose sounds
  and a before/after table per defect; its third defect is now stiff spec voice, with drift
  between surfaces left to `copy-audit`.
- **Every caption and post reads writing-style before drafting.** `play-store-media` now
  reads it before writing screenshot captions, as `appstore-media` already did; `announce`
  no longer limits it to long drafts.
- **The release orchestrators run copy-audit before delivery.** `prepare-app-release` (step 5)
  and `launch-app` (stage 4) close the copy stage with it, and `APP-LIFECYCLE.md` shows it in
  the map; `writing-style` no longer carries the translation-against-English comparison there.

## 0.23.0

- **copy-audit settles a factual disagreement in the app's code.** When surfaces disagree
  on a count, a platform, a feature or a limit, step 3 of
  `plugins/writing-track/skills/copy-audit/SKILL.md` opens the app's source before naming the
  stale side, and the report says what the code shows and where; wording stays the owner's
  call, and a finding with no code to read is reported as unsettled.
- **copy-audit compares the website with the profiles.** With `$SITE` set (or `--site`),
  `plugins/writing-track/skills/copy-audit/scripts/audit_copy.py` reads the site's catalog
  cards, app pages and product sites and reports four new kinds: `site-copy` (a card or a
  page's meta description or hero that drifted from the profile's Derived copy, both
  wordings side by side, Hebrew against `profile.he.md`), `site-fact` (a language count, a
  price in no `prices.json` entry, an old name, a withdrawn app still shown), `site-lang`
  (a key, a number or an English–Hebrew sentence count one translation lacks) and, with
  `--map`, `site-map` — where each app was found and the evidence. An app is tied to a place
  only by evidence (its marketing URL through the hub's domain map, `site_paths`, a card's
  link, a suite page's `<prefix>_url`, a folder named after the slug); a place several apps
  share is checked for facts against all of them and for wording against none. Without
  `$SITE` the check is skipped and the report says so. The new code is
  `plugins/writing-track/skills/copy-audit/scripts/site_check.py`; tested by
  `factory/tests/test_copy_audit_site.py`.

## 0.22.0

A minor: the writing work is divided anew — one craft skill, a skill per surface, and a
separate audit (`docs/decisions/5-writing-system.md`). Anyone who invoked `copy-edit` by
name now invokes `writing-style`.

- **`copy-edit` is now `writing-style`, the one skill that knows how to write** — the style,
  the phrasing and the tone every copy-writing skill applies before it drafts and runs
  after. It does not draft a surface from nothing: its description now names the skill
  that does (`app-profile`, `app-identity`, `store-metadata-writer`, `article-writer`,
  `announce`). Kept from the owner's rewrite: facts before slogans, the spec and buyer
  registers with a jargon table, a check that every surface agrees, the Hebrew traps
  caught in real audits, ten gates before shipping. Restored from before it: a unit-count
  mismatch is a dropped or added claim and never a reason to split or merge; say plainly
  when no reader of a language checked it; who runs this, and when. New: an optional cold
  read by a fresh subagent given only the target text. Every reference in every track is
  renamed, `measure_copy.py`'s path included. Why: `docs/decisions/5-writing-system.md`.
- **Every copy-writing skill reads `writing-style` before it drafts**, not only at the end:
  `app-profile`, `app-identity`, `store-metadata-writer`, `app-store-metadata`,
  `play-store-metadata`, `appstore-media` (captions), `article-writer`, `announce`, both
  review responders, and the two localization skills (Part C, before translating).
- **New: `copy-audit` (shared-track) — do an app's surfaces agree?** It reads the profile,
  its translation and every store listing side by side and reports drift: a language count,
  a feature promised on a platform that lacks it, a renamed or withdrawn product still shown,
  a stale translation, a leaked placeholder. `plugins/writing-track/skills/copy-audit/scripts/audit_copy.py` does the mechanical
  part (locales per store, "N languages" claims, leaks, British spelling in `en-US`, and
  the profile pair's date, versions, pricing line and hosts); on the studio hub's 37 apps
  its first run reported 37 candidates. It reads and reports; fixes go through the skill
  that owns each surface. `writing-style` keeps only the leaks in the text it edits.
- **New: `ui-strings` (shared-track) — the source wording inside the app.** Buttons, errors,
  empty states, confirmations, permission prompts, notifications, settings and accessibility
  labels, written to their type and written to be translated (no concatenation, plurals
  through the platform, a comment where context is missing). It writes the source;
  `localization-i18n` and `capacitor-localization` translate it, and now say so.
- **Surface rules moved to the skill that writes the surface.** A subtitle never carries an
  unexplained acronym (`app-identity`); a description's first two lines say what the app
  does and for whom, headings name their content, release notes say what changed for the
  user (`store-metadata-writer`); a caption is 5–8 plain words with a verb, replacing the
  3–6 words `appstore-media` said before (`appstore-media`).

## 0.21.3

- **`microsoft-store-ship` covers the Submit button**: it sends at once, with no summary to
  confirm, and what the page shows afterwards.

- **`windows-local-build` and `microsoft-store-ship`: the real cause of `E0463`, and a fix
  that does not depend on luck.** It is `rust-objcopy`, which Cargo runs to strip, and not
  Xcode 27's linker as 0.15.0 said. The `-no_fixup_chains` wrapper only shifted the symbol
  count, and could break a proc macro that was fine. `win_local.sh build` and `msix.sh
  build` now leave host code unstripped (`CARGO_PROFILE_RELEASE_BUILD_OVERRIDE_STRIP=none`),
  and `WIN_HOST_LINKER` is gone. A Mac release with the same fault is malformed but runs;
  the skill says how to build and check one.

## 0.21.2

- **`microsoft-store-ship`: listings in many languages, the way that worked.** The text goes
  in by CSV and the pictures page by page; importing a folder of 78 got the site blocked.

## 0.21.1

- **`microsoft-store-ship` knows the forms from having filled them.** The 500-character limit
  on the `runFullTrust` reason, the two declarations that come ticked, the age
  questionnaire's follow-ups, keywords, and the listing import for many languages — with
  the block that a large one ran into. Also how to photograph the Windows app in a VM.

## 0.21.0

- **The Microsoft Store has a skill: `microsoft-store-ship`.** `windows-track` covered only
  the direct download, whose installer makes SmartScreen warn. The new skill takes a Tauri
  app to the Store as an MSIX, which the Store signs: the name and identity in Partner
  Center, a build without the updater, `makeappx` in a local VM, and an unsigned test
  package that is installed, started and checked there before anything is uploaded. Its
  first app showed why: a firewall rule for private networks only, a port picker that set
  off the firewall prompt, a 15-second limit on a sidecar that needed 40, and a blank
  grey taskbar icon all appeared only when the package ran.

- **`announce`: TidBITS Talk in the venue table** — no public sign-up (its login is a
  tidbits.com account, and the only "Join" link is the paid membership), learned when a
  drafted reply there could not be posted.

## 0.20.0

- **`announce` replies in existing threads.** It only wrote new posts; answering people
  who already asked about the problem a product solves — the mentions that put a name in
  front of readers and of the models answering them — had no skill. The new mode finds
  the threads (the Stack Exchange API, Discourse's `search.json` and `/t/<id>.json`;
  Reddit by hand, since it refuses automated reading), prefers ones that ask for an
  alternative over ones still fixing the original tool, and drafts `reply-*.md` files
  that answer in full without the product, end with one disclosure line and what was
  and was not tested, and name the product without a URL where links are refused.
  Posting is the owner's yes per reply, and never a sign-in, a CAPTCHA or a payment.
  Its channels reference gains a dated table of each venue's rules, verified or
  reported, from the first round (Stack Exchange, UniFi, TrueNAS, QNAP, AlternativeTo,
  awesome-mac, Reddit, V2EX, Zenn and Qiita). `check_drafts.py` reads replies: a thread
  line is required, and it warns on a missing disclosure and on two replies that share
  long passages. `seo-strategist`'s off-site reference points to it.

## 0.19.1

- **A paid direct build has a skill of its own: `direct-licensing`.** Selling a
  Developer ID build was one section of `macos-direct-distribution` and a reference
  that described a hosted provider's licence API, with Lemon Squeezy as its worked
  example. It did not cover an owner who sells through Paddle, which issues no keys,
  and issues them from a License Worker server of their own; and nothing said how a
  product that never existed at another provider gets the id an app checks. The new
  skill is that flow in order, each step naming who does it and how it is verified: the
  price, the Paddle product and price, the product on the licence server (which
  allocates the id), the row on the store page, the generated `LicenseConfig.swift` and
  its drift test, LicenseWorkerKit in the Direct target only, proof that the App Store
  build carries none of it, the tests, and the release checklist. It works against
  the production licence server alone, the only one a sale reaches.
  `scripts/licensing.py check` is the one read-only command that compares all five
  places a product is written and lists what it could not read instead of passing it;
  `create-paddle` and `create-server` make a missing product, and send nothing without
  `--apply`, which is run only on the owner's yes for that call. The skill names no
  installation: where the prices file, the catalogue, the store page and the secrets
  are comes from `licensing.json` in the hub. `macos-direct-distribution` now hands
  over to it and keeps its reference as the generic path for an app with no licence
  server. The trigger "מפתח רישיון" moved with the job.
- **`direct-licensing` after its first real use.** The app side may now be built before
  the product has its id, with one sanctioned stand-in (a configuration with no keys,
  `#warning` in Debug, `#error` in Release) and a list of what stays open. The store
  slug has a home: `store_slug` in the app's prices-file entry, which `check` compares
  with the store row's `id`, and with the Buy link in the app through the new
  `--link-source`. Step 8's proof on the Direct build says Release and names the Debug
  dylib; step 1's verify is a before-and-after diff; the client pin is `from: "0.3.1"`.
  A second process that already reads a shared flag may keep that channel, written
  from the licence status alone and verified on a signed build only.

## 0.19.0

- **A rendered product demo, as a hero pattern and as a build.** A product whose value
  is a behaviour — a window moving aside, a tab switching, a sync running — is shown
  better by its own interface redrawn in HTML, CSS and SVG and animated in the page than
  by a still screenshot. `page-builder`'s hero patterns gain pattern 7 with the rules that
  keep such a demo honest: everything shown exists in the released product, real
  screenshots stay on the page as proof, its fake text is hidden from assistive
  technology and crawlers, it stops for reduced motion, it never delays the page — and it
  is never used in a store listing, where a redrawn interface is a rejection.
  `frontend-design` gains a product-demo reference: drawing from a recording of the
  real app, structure, translated strings, theme, motion and weight, with a checklist.

## 0.18.0

- **`article-writer` writes the pages for people who are choosing, not only articles.**
  The strategist's backlog asks for alternatives pages, comparisons, landing pages for
  one use case and concept pages, and nothing wrote their words: `page-builder` decides
  structure, and `article-writer` excluded anything that was not an article. Its new
  §2a holds what those pages need — the competitor named exactly and sourced to its own
  page, a case for staying with it, comparison criteria stated before the verdict, the
  site's own stake declared, no doorway landing pages, one call to action. The product's
  own page and its store listing stay with the skills that own them.
- **Video briefs go to a video pipeline.** The strategist told the owner to record any
  video it proposed. A site descriptor can now name `video_pipeline` (a repo and its
  entry skill); the strategist writes the video brief as that pipeline's input, saves it
  beside the article briefs, and hands it to a session standing in that repo, since a
  repo's own skills load only there.

- **Every skill has a page of its own, generated from the skill.** `docs/skills/` holds
  an index and one page per skill: what it is, what it needs before it will run (its
  Prerequisites section, verbatim), the steps it works through, its scripts and
  references, where its work lands, and what it does not do. `SKILLS.md` had a paragraph
  per track and each track's README a line per skill; nothing answered those three
  questions for one skill. `factory/render_skill_docs.py` writes them and `ci.py` fails
  when a page is stale, so a page cannot disagree with the skill it describes.
- **A commit that changes a skill carries its regenerated pages.** `factory/hooks/pre-commit`
  runs both generators when a commit touches a skill or a plugin manifest and adds the
  track READMEs and `docs/skills/` to that commit — nothing else. It lives beside the
  commit-msg hook, so `deploy.py`'s `core.hooksPath` already turns it on.

## 0.17.1

- **`pagespeed.py` no longer needs a new secret.** The keyless quota was exhausted on its
  first real run. With the PageSpeed Insights API enabled on a project, an access token
  from an account or service account of that project works (scope `openid`), so a site
  that already reads Search Console through a service account measures Core Web Vitals
  with what it has: `PAGESPEED_ACCESS_TOKEN`, beside the existing `PAGESPEED_API_KEY`.

## 0.17.0

- **`web-seo` can see what the live site serves.** `live_check.py` requests every URL in
  every sitemap and reports what the offline audit cannot: an entry that redirects or
  does not answer 200, a `noindex` the host added, a canonical that is not the page's
  own, a redirect chain on the way in, JSON-LD that does not parse, and a type missing a
  property Google requires. With `--state` it fails when a sitemap has shrunk, which
  makes it the weekly regression check. `pagespeed.py` reads Core Web Vitals from
  Google's PageSpeed Insights API — field data where it exists, the lab run otherwise.
- **`seo-strategist` reads the competition and plans across every channel.** A new
  **compete** run names the queries a product should be found for, records what kinds of
  page hold each result page, finds the domains that recur, and puts our page beside
  theirs with `page_facts.py`; every gap becomes a backlog entry or is written down as
  not worth closing. The **plan** run now ends in one ranked backlog — fixes, product
  facts, alternatives and comparison pages, landing and concept pages, reference assets,
  articles, the store listing, video, and work on other people's sites — in nine tiers,
  each entry with its evidence, prize, effort and the skill that does it, and a video
  brief for the entries that are videos.

## 0.16.1

- **`seo-strategist` after its first real run.** On ten small sites, 60–100% of each
  site's impressions were on queries Search Console withholds, so "non-branded
  impressions" was a count of a handful of rows. Under a named share of 50%
  (`calibration.json`, `brand_split.min_named_share`) `seo_state.py propose` now sets
  the target on total impressions and says why; it also no longer proposes a threshold
  a site has all but reached. A new reference, `tools.md`, states what the skill needs to
  work at all (Search Console with API access or exports, a count of the conversion),
  what is free and recommended, and which paid tools are worth buying in what order —
  and setup now starts by checking it.

## 0.16.0

- **Two new skills in `web-track`: `seo-strategist` and `article-writer`.** `web-seo`
  audited pages and took the reading, and nothing above it said where a site should be,
  whether it was getting there, or what to write. `seo-strategist` sets an exposure
  target — non-branded impressions per 28 days, proposed from a measured baseline and
  approved by the owner — and gives each target one verdict per period (too early,
  blocked, on track, behind, below once, missed, met), so a page inside its window is
  left alone and only a blocked or missed target triggers work. It plans content from
  real demand, refuses a topic with no first-hand material, and writes the brief;
  `article-writer` writes from that brief, only from material that exists, in every
  language the site ships, and returns a claims ledger. Neither assumes an app.
  The strategist's knowledge of classic search, AI answer engines and agents is **dated**:
  its `knowledge.md` is distilled from six research reports of 2026-11-15 (kept in
  `docs/research/seo/`, outside the plugin, because they cite third-party sources by
  URL), its `volatile.json` lists the seventeen facts most likely to have moved
  with where to re-check each, and `volatile.py due` says which are overdue.
  `access_check.py` asks the live site whether AI search and user-triggered bots
  are refused at the edge; `seo_state.py` keeps readings, targets and actions.
- **`web-seo` knows a fifth state**: "crawled — currently not indexed" across many pages
  is sometimes Google's verdict on the whole site rather than a fault in any page. It
  also no longer reads rankings during a core update's rollout, and its check for a CDN
  rewriting `robots.txt` reflects the controls Cloudflare shipped on 2026-07-01 and
  2026-09-15. The site descriptor gains the keys the two new skills read (`state_dir`,
  `brand_terms`, `conversion_events`, `product_facts`, `voice`, `articles`,
  `offsite_board`).

- **`provision_iap.rb` can change the text of an APPROVED in-app purchase.** An approved
  product keeps two localization records per locale — the approved one, read-only, and a
  `PREPARE_FOR_SUBMISSION` draft in a newer `inAppPurchaseVersion`. The script kept one
  record per locale, patched the approved one, and App Store Connect refused it ("Cannot
  edit InAppPurchaseLocalization when it is in ACTIVE state"). It now compares against and
  writes to the draft; when there is none and the text changed, it stops and says so, and
  `--open-version` opens a new version to hold it.

## 0.15.0

- **`$KEYS_ROOT` has a new layout: `signing/`, `store-api/`, `services/`, `projects/`,
  `accounts/`.** The App Store Connect keys are in `store-api/appstoreconnect/<name>/`,
  the Play service account in `store-api/googleplay/`, Apple Ads in `store-api/appleads/`,
  each app's upload keystore in `signing/android/<app>/`, the Apple certificate backups
  in `signing/apple/`, the Sparkle key in `signing/sparkle/`. The resolvers
  (`plugins/*/shared/credentials.py`, `LAYOUT`) look there first and read the flat
  layout used until now as the **last** fallback, saying so when that is what answered;
  `factory/init_keys.py` creates the new one, writes a `credentials.json` template with
  its paths, and reports a legacy folder it finds. `docs/contracts/keys.md` has the map
  and the legacy table; every skill, reference, the FAQ and COMPATIBILITY name the new
  paths. Also: `credentials.json` may record the notary credential as an API key
  (`notary.key_id` + `p8`) instead of a keychain profile, and `notarize_dmg.py` uses it
  when no credential is passed.

- **`$KEYS_ROOT/APPLE.md` has a fixed structure, and `apple_creds.py init` writes it.**
  `apple-credentials/references/APPLE.md.template` is the map every installation shares
  (identity, certificates, API keys, other keys, profiles, profile policy, key backup,
  known traps, quick status). `init` fills what the machine shows — team from the
  certificates' OU, certificates with SHA-1 and expiry, keys and Issuer ID, manual
  profiles, backups matched by SHA-1, the off-machine copy — embeds the policy and
  backup text so the file stands alone, leaves `{{ASK: …}}` for what only the user
  knows, writes with umask 077, and refuses to overwrite an existing file (it lists
  what the file does not mention instead). The skill then resolves every marker and
  writes the prose in the user's language, keeping the template's section order.

- **`apple-credentials` carries the studio's provisioning-profile policy and key
  backup** (`plugins/apple-track/skills/apple-credentials/references/profiles-and-backup.md`): a manual profile only for a Tauri Mac
  App Store build (found by name, one per app, regenerated when a capability is added);
  iOS App Store export automatic for Capacitor and Tauri; capabilities in Xcode for
  Capacitor and in `project.yml` for Tauri, verified with `codesign` after every build;
  one `.p12` per certificate under `$KEYS_ROOT/apple-certificates/`, re-exported on
  every renewal. `check` names, per certificate in the keychain, the backup that holds
  its SHA-1 (or flags that none does), and warns when `$KEYS_ROOT` has no copy off the system disk.
  `code-signing-provisioning` and `ship-apple-app` point at it.

- **`apple-credentials` reads and keeps `$KEYS_ROOT/APPLE.md`.** When the owner's map of
  the Apple account exists (team, certificates with expiry, which App Store Connect key
  under `$KEYS_ROOT/appstoreconnect/<name>/` serves what, profiles, traps), the skill
  reads it first, reconciles it with `apple_creds.py check`, and reports what disagrees;
  it updates the file whenever it creates or renews a certificate, key, notary profile
  or capability (IDs, dates, locations — never a secret), and offers to create it when
  missing. The skills that defer to it point at the file as the first place to look.
  `check` now shows each certificate's SHA-1 and expiry (flagging expired or within 60
  days), lists keys under `$KEYS_ROOT/appstoreconnect/*/`, and finds installer
  certificates — `-p codesigning` had hidden them, so both `.pkg` rows read "missing"
  on a Mac that had one.

- **`windows-local-build` works around Xcode 27's linker, and builds llama.cpp's Vulkan
  backend.** Xcode 27's `ld` writes a corrupt LINKEDIT into release links with a macOS
  deployment target of 12+, so host proc macros fail to load and a cross build stops
  with `E0463` on a different crate each run. `win_local.sh build` now links host code
  through a `cc -Wl,-no_fixup_chains` wrapper, and the skill warns that the same bug
  silently damages Mac release binaries (`dyld_info -platform` shows it). A new
  `win_local.sh vulkan-sdk` builds a Windows Vulkan SDK from Homebrew for
  `llama-cpp-sys-2`'s `vulkan` feature, and `build` exports it. Also: a `cfg` in
  `build.rs` describes the host — read `CARGO_CFG_TARGET_OS`.

## 0.14.0

- **The listing URLs are checked on every update, not only the first.** A new App
  Store version copies the support and marketing URLs from the previous one, so a page
  changed in the hub — a rename, a new domain — never reached the store, and nothing
  looked at whether the pages still worked.
  - **`app-store-deliver`**: `pull_and_diff.rb` compares `supportUrl` and
    `marketingUrl` store-vs-hub, and fetches every support, marketing and privacy URL:
    it must answer 200, redirect only within its host, hold the element its
    `#fragment` names, and mention the app's current name. A failure prints `URL BAD`
    and fails the gate.
  - **`ship-apple-app`**: names that gate as where the URLs are proven current on an
    update, and makes `pull_and_diff.rb` exiting 0 a gate right before submitting.
- **A new App Store version starts with no promotional text.** Creating the version
  copies description, keywords and URLs but not `promotionalText`; a version filled
  field by field went into review with it empty in every locale. `ship-apple-app` now
  says to deliver the whole listing after creating a version.
- **Media from before a rename can no longer reach the store.** `sync_from_hub.sh`
  read every `<App>` folder under `media/apple/`, and an old folder left after a rename
  — same filenames, sorting last — would have replaced the live screenshots and preview
  with the previous product's. It and `pull_and_diff.rb` now refuse more than one
  `<App>` folder. The guard also matched hub media by basename alone, so per-locale sets
  reported STALE in every locale but one against a correct store; a locale's own file
  now comes first.

## 0.13.0

- **Support mail: one address, and every message says where it came from.** The skills
  now read a hub's `DATA.md` section `### support mail` (the support address, the
  subject formats, a per-app table of support URLs) and apply it on every surface. No
  skill holds an address or a domain; without the section they use the Contact email
  and warn. From a studio whose apps wrote to four addresses, whose Play listing named a
  personal one, and whose ~360 site links and 20 App Store support URLs sent mail with
  no subject.
  - **`app-store-review-compliance`**: `scan_project.py` reports `support_contact`,
    flagging an app with no contact at all, a `mailto` with no subject (the
    `mailto:\(supportEmail)` About window), and a contact address that is not the rule's
    (a foreign domain, a personal address).
  - **`app-store-metadata`**: the scaffold writes `support_url.txt` from the table (the
    app's page + `#contact`, never the studio home) and the review email from the rule;
    the validator warns when either differs. A language version of the same page passes.
  - **`play-store-deliver`**: new `play_contact.py` sets the Play contact email and
    website through `edits.details`, which `supply` never touches, and refuses to go on
    with no email. **`play-store-metadata`**'s validator reports both, and fails when
    the hub names no address.
  - **`store-metadata-writer`**, **`app-profile`**: the support URL comes from the table,
    not the generic default.
  - **`launch-app`**, **`prepare-app-release`**: one line — support contact in the app,
    on the site and in both stores, per `DATA.md`.
  - **`web-seo`** and **`content-site-structure`**: a mail link with no subject, or with
    a subject not URL-encoded (a raw `)` ends a Markdown link), is a warning. `web-seo`
    checks only the hub's support address when it knows it.
  - **`app-store-metadata` enforces the Marketing URL**: when the table has a row for
    the app, an empty `marketing_url.txt` or a home page that is not the app's is a
    validation error. It is the app's own page (the support URL without `#contact`);
    a language version passes, another page warns. Seven studio listings named the
    studio home.
  - `docs/contracts/hub.md`: the **Support mail** key. `factory/tests/test_support_mail.py`
    pins the reader and every check.

## 0.12.0

- **`page-builder`: say what it does before showing how well.** A product, and every
  part of one sold on its own, opens with a plain description of what it does (a concrete
  heading, one sentence, a short list of its tools in ordinary words) before screenshots,
  capability cards and advantages. From a writing app's paid-studio section, which opened on
  an abstract line and went straight to cards. **`copy-edit` §3d** now applies its
  one-glance test to whole sections and points to the rule.
- **`windows-local-build`, a second skill in `windows-track`.** A Tauri app's Windows
  installer built on a Mac with no GitHub Actions: cross-compiled with cargo-xwin and
  NSIS, then installed, self-tested without a window (`--selftest`), screenshotted and
  rolled back to a clean snapshot in a local Parallels VM through `prlctl exec`. One
  script, `win_local.sh`, with every app-specific name read from the project or a
  variable. It records what is hard to find: `makensis` dies with `std::bad_alloc`
  without a UTF-8 locale; `prlctl exec` sometimes fails before running anything and a
  retry clears it; `snapshot-list` prints ids, not names; the VM may see only some of
  the Mac's folders; `ring` (via rustls) does not build for arm64 under cargo-xwin, and
  native-tls fixes it — and suits filtering networks that re-sign HTTPS. It says what UTM cannot do, and what a VM cannot show (speed on
  real x64, WebView2 on an offline Windows 10, Windows 7 and 8). It came from a working
  setup in one app, where x64 and arm64 builds gave identical self-tests.
- **`windows-direct-distribution` points at it** for building without Windows CI and
  for the one test on Windows.

## 0.11.0

A minor: `web-seo` reads GA4 through an MCP server, and `copy-edit` tests every line
against a reader who has never used the product.

- **`copy-edit` §3d — the ordinary reader, one glance.** A store page, a caption and a
  release note must be understood on the first read by someone outside the project: no
  telegraphic fragments, no image in place of the fact, no inside references, no feature
  names used as plain language.
- **`web-seo` reads GA4 through Google's `analytics-mcp` server** when the session has
  it: which tool answers which question, the property from the descriptor, the range
  ending yesterday, and how to install it once per machine. Without it, the reading
  falls back to an export or the UI as before. No client ships in the plugin.

## 0.10.1

A patch: the keyword limit is counted the way App Store Connect counts it.

- **`aso-keywords` counts the keyword limit in characters**, Hebrew included. Apple's
  reference says 100 bytes; App Store Connect accepted and App Review approved a Hebrew
  field of 84 characters (155 bytes), verified 2026-10-23. Counting bytes had packed every
  Hebrew field to half its room. `calibration.json`, the allocator, SKILL.md, the guide and
  the plan say so; the field-audit eval now plants a Hebrew plural pair instead.

## 0.10.0

A minor: `aso-keywords` becomes an ASO analyst — research with data, scoring, field
packing and a feedback loop — and it works fully with **no Apple Ads account**.

- **Research from free data** in `plugins/apple-track/skills/aso-keywords/scripts/`:
  `hints.py` (App Store autocomplete — seeds expanded, and a popularity proxy from how
  early each term is suggested), `serp.py` (the store's own results for iPhone and Mac:
  rating counts, title matches, our rank).
- **Deterministic scoring and packing**: `score.py` (relevance gate, popularity,
  difficulty, chance, priority, bands) and `allocate.py` (the keyword field of every
  locale a storefront indexes, counted in bytes — Hebrew is two a letter), from
  `calibration.json`.
- **The feedback loop**: `track.py` rank snapshots, `review.py` experiments recorded
  before a version ships and reviewed 28 days on, with verdicts that feed the next study;
  `LESSONS.md` for what the method learns.
- **Optional enrichments, detected**: `apple_ads.py` (Apple's own popularity — head terms
  only, measured 2026-10-23) and `asc_analytics.py` (App Store search impressions per
  app). Stdlib only; signing through the `openssl` binary.
- The plan and the live measurements: `docs/decisions/4-aso-analyst.md`.

## 0.9.5

A patch: `announce` says how a post should sound, not only how it is laid out.

- **A Voice section** in `plugins/announce-track/skills/announce/SKILL.md`: said the way
  the author would say it to a colleague, concrete over abstract, no marketing words or
  exclamation marks, honest about limits and cost, read aloud before it ships — with the
  App Factory launch thread's opening before and after, the one the owner asked to make
  "more human, fitting X".
- **Each channel's register** in `plugins/announce-track/skills/announce/references/channels.md`: X conversational
  with a hook, LinkedIn professional but personal with five hashtags at most, Hacker News
  plain and modest with limits up front, Reddit the lesson first under the subreddit's
  showcase rule, cross-posts in the article's own voice.

## 0.9.4

A patch: `announce`'s draft checker counts an X post the way X does.

- **X's weighted count** in `plugins/announce-track/skills/announce/scripts/check_drafts.py`:
  a character outside the light ranges (Latin, Hebrew and most scripts below U+1100,
  spaces, dashes, quotes) counts 2, an emoji counts 2 however many code points build it,
  and the text is NFC first. The launch thread's second post, three `•` bullets, passed
  the checker at 278 and was refused by X at 281; the checker now says 281.

## 0.9.3

A patch: `announce` teaches the shape of an announcement post, learned from the owner's
edits to the App Factory launch post on LinkedIn.

- **The order a post is built in** (`plugins/announce-track/skills/announce/SKILL.md`):
  the reader's pain in concrete steps; what the thing is, end to end, as the main point;
  the details; the author's why later, not first; what it cost and that it is given
  away, in the owner's words; and a closing invitation to try it, fork it, improve it.
- **The cost line by channel** (`plugins/announce-track/skills/announce/references/channels.md`): on LinkedIn, X and general
  subreddits; left out on Hacker News and technical subreddits, where it reads as
  marketing. HN closes with "pull requests that improve a skill are welcome".
- **A feature list is made from the repo, not the article** — the launch drafts missed
  the licence-key paywall because the article predated it.

## 0.9.2

A patch: the licence-key reference carries code for Keygen and Gumroad, not only a
description of what would change.

- **`Keygen` and `Gumroad` conform to `LicenceProvider`** beside `LemonSqueezy`. Keygen:
  `validate-key` scoped to the product (a node-locked key with no machine yet is a good
  key), a machine created under `Authorization: License <key>` with a SHA-256 of the
  Mac's hardware UUID as its fingerprint, deleted by id, and `FINGERPRINT_TAKEN` read
  as "already active here". Gumroad: the counter off on every call but activation, the
  app's own activation limit, refunds, chargebacks and ended subscriptions refused, and
  deactivation through the owner's server or, without one, on this Mac only.
- **One `LicenceHTTP` helper for all three**: a 4xx with a JSON body is an answer; no
  network, a 5xx, or a body that is not JSON is "offline" — so a captive portal or an
  outage never locks a paying user under the re-validate policy.
- Each provider's code was run against a mocked HTTP layer — 42 scenarios, including
  wrong product, revoked key, limit reached, offline and the seat given back — and
  typechecked; none of it has been run against the live services, and the reference
  says so.

## 0.9.1

A patch: the licence-key reference fits whichever provider issues the keys.

- **A provider contract** in `plugins/apple-track/skills/macos-direct-distribution/references/licensing.md`:
  the five things the app needs from a licence provider — check without spending a
  seat, activate with a per-Mac handle, deactivate with the key alone, name the product,
  say why a key is no good — all with the licence key as the only credential, or else a
  server the owner runs holds the secret.
- **Lemon Squeezy, Keygen, Gumroad and Paddle Billing compared against it**, checked
  against each one's API documentation on 2026-10-21: Gumroad counts uses and cannot
  decrement them without the seller's token; Paddle Billing issues no licence keys at
  all (Classic did); Keygen's licence-key auth depends on the policy.
- **The Swift sketch is provider-neutral**: a `LicenceProvider` protocol, the app's
  side (`Licence`: order, Keychain, policy) written once against it, and Lemon Squeezy
  as the one implementation, with what Keygen, Gumroad and a self-issued key change.
  Typechecked. The rules speak of the product id rather than Lemon Squeezy's
  `variant_id`, and the checklist adds that re-validation spends no seat.

## 0.9.0

A minor: `macos-direct-distribution` covers selling the direct build, and
`app-store-deliver`'s IAP script reads prices and `product.txt` it used to miss.

- **Selling the direct Mac build with a licence key** — a new
  `plugins/apple-track/skills/macos-direct-distribution/references/licensing.md`, pointed to from the skill and
  from the `DIRECT`-flag seam in `xcode-target.md`. A merchant-of-record hosted checkout
  (Lemon Squeezy worked through; Paddle and Gumroad in a line), the key by email,
  activation through the public licence API with no secret in the app, the Keychain
  rather than `UserDefaults`, and deactivation to move Macs. Two policies for the owner
  to choose — re-validate on launch (lock only on an explicit rejection, never on a
  network failure) or activate-only (offline, at the cost of a refunded key that keeps
  working). A strict `meta.variant_id` match, so a key for another product in the same
  store does not unlock; no activation until the variant id is configured; the price
  on the checkout page, not in the binary; and none of it in the App Store build,
  which Guideline 3.1.1 forbids by name — `#if DIRECT`, or a Cargo feature checked in
  `build.rs`. A Swift sketch and a test checklist. The description says so, in both
  languages.
- **`provision_iap.rb` pages through price points.** It read the first 200, so any USA
  price above about $24.49 aborted with "no USA price point". It now follows the next
  link's `cursor` as a param beside `filter[territory]` and `limit` — following the link
  as a path through the tunes client drops the query, and page two came back unfiltered
  and repeating — and stops after 25 pages or a repeated cursor.
- **`provision_iap.rb` reads `product.txt` as it is documented**: `key: value` lines,
  `reference_name:` and `type:`. It read the first line as "name · type", so a product
  authored the documented way was created with `product_id: …` as its reference name.
  The old first-line format still works; `type:` now sets the type of a product being
  created (`--type` overrides), and a type the script cannot create stops it before
  anything is written. `app-store-metadata` and the `app-store-deliver` reference now
  describe the same layout `store-metadata-writer` did, with an example.

## 0.8.2

A patch: where a posted draft records that it was posted.

- **A draft owns its status, in a comment line.** `announce` records a post as
  `<!-- Status: posted <date> · <url> -->` in the draft itself, not in the campaign
  README — that line is what a hub's stats reader counts, and 0.8.1 said the README,
  which would have dropped every post from the count. The hub contract says the same, in
  both languages. Notes, headings and labels go to the README; the draft keeps only what
  is pasted.
- **`check_drafts.py` checks what is pasted**: `<!-- -->` comments are removed before the
  channel checks, so a status line is not counted against X's 280 or read as Markdown,
  and a draft with no status line gets a warning. Cross-posts are still checked raw —
  their front matter must come first.

## 0.8.1

A patch: where `announce` keeps its drafts, and the hub contract that says so. No
skill's behaviour changes beyond that.

- **`announce` writes into the hub.** With `$APP_HUB` set, a campaign's drafts go to the
  hub's `campaigns/` — `<slug>/campaigns/<campaign>/` for an app,
  `<area>/<project>/campaigns/<campaign>/` for a project that is not one, and
  `<area>/campaigns/<campaign>/` for several — and are committed there with the live URL
  once posted. Without a hub they stay in a git-excluded `launch/`. Drafts written to the
  repo were moved into the hub by hand once already; this makes that the default.
- **The hub contract names `campaigns/` and `media/social/`**, and `<area>/` for projects
  that are not apps — they existed in practice and on no page. Its count of skills that
  read `$APP_HUB` is recounted: 33 of 42, not 32 of 39. The Hebrew tree catches up with
  the English one (`profile.<lang>.md`, `release-notes/`).

## 0.8.0

A minor: `announce` behaves differently. It can now publish the drafts it writes — only
when asked, one confirmed post at a time, in a browser the user is already signed in to.
Handing the drafts over stays the default. 42 skills in nine tracks.

- **Publishing, opt-in.** A new final step: after the checker passes, the user chooses
  between pasting the drafts themselves and having Claude post them, in Claude in Chrome
  or the desktop app's built-in browser pane. Each post is filled, shown with a
  screenshot, and posted only after an explicit yes for that post; a yes does not carry
  to the next post or to its first comment. Then the post and comment are checked on the
  live page and the URL and date are recorded next to the draft. It never signs in, types
  a password, creates an account or accepts terms — a login page is the user's.
- **Lessons from posting by browser**, in `channels.md`: file inputs that open a native
  picker (use the browser tool's upload, do not click), line breaks typed with the
  channel's own key and counted afterwards, and an @mention at the start of an English
  comment that flips it right-to-left in a Hebrew LinkedIn UI.
- **`check_drafts.py`** fails Markdown in a LinkedIn draft — LinkedIn shows it as typed —
  and warns on a comment that starts with an @mention.
- **English trigger phrases** in the skill's description beside the Hebrew ones — "write
  a launch post", "draft a LinkedIn post", "announce the release" and others.

## 0.7.0

A minor: a new track. App Factory can now announce what it ships — the drafts, checked
per channel, and never posted. 42 skills in nine tracks. No existing skill behaves
differently.

- **An announce track.** `announce-track` holds one skill, `announce`: the posts that
  announce a release, a launch or an article — a Show HN title and first comment, Reddit,
  LinkedIn, an X or Bluesky thread, dev.to and Medium copies — written from one source of
  truth into a folder excluded in `.git/info/exclude`, never posted. `check_drafts.py`
  checks them against what each channel enforces or silently breaks: an HN title past 80
  characters, Markdown in an HN comment, a post over X's 280 (URLs counted as 23), a
  cross-post whose front matter is not first, has no `canonical_url`, carries more than
  four dev.to tags or a relative link; `--links` fetches every URL. It came from
  announcing RepoGuards by hand, where the first three of those were each got wrong once.
  A track of its own because it loads in repos that are not apps.

## 0.6.1

- **`upload_library_assets.rb` uploads.** Its first real run, for one app's header in two
  locales, was refused at the reservation: the relationship is `assetLibrary`, not the
  `appAssetLibrary` the script sent. Fixed; both locales then uploaded, processed and were
  placed on the header and search results, and a re-run reuses the asset instead of
  uploading it again. The reference now records the name and the `ACTIVE` placement state
  Apple's documentation does not list.

## 0.6.0

A minor: the App Store's October 2026 marketing surfaces — the product page header, the
search results asset, and iPhone Duo screenshots — from storyboard to upload. Nothing that
worked before behaves differently; the sync now holds Duo stills back from `deliver`, which
could not send them anyway.

- **The sizes, once.** `shared/apple-specs.json` gains the two Duo displays and a
  `creative_assets` block (header 21:9 and 16:9, search results a 3:2 *range* and the same
  16:9), and the generated size table renders them. The size checker accepts both ends of a
  range and nothing in between that a document writes by hand.
- **`appstore-media` produces them.** A `creative/` folder in the media tree, a creative row
  in the storyboard, Apple's asset rules beside the hard rules, and `frameshot.py` presets:
  `duo_outer` / `duo_inner`, and three banner presets (`header21x9`, `search3x2`,
  `universal16x9`) with the caption beside the device on the reading side, kept inside a
  centred safe area and shrunk to two lines. `verify_assets.py` checks `creative/` against
  the header and search rules — including 30-or-60 fps and no audio requirement — instead of
  failing it as a wrong screenshot size.
- **`app-store-deliver` sends them.** `upload_library_assets.rb` drives the App Asset
  Library: reads Apple's reference data at run time, reuses an asset already uploaded,
  places it per locale (version, CPP or PPO treatment), and `--submit` sends assets to
  review without a version — the only road onto a version that is already live. Its first
  read-only run against a live library found two things the documentation does not say:
  placement groups are named by store (`IPHONE_APP_STORE`, `ANY`), not platform, and a 21:9
  header fits inside the 3:2 search range unless the ratio is checked. Both are handled
  and written down in `plugins/apple-track/skills/app-store-deliver/references/asset-library-api.md`. Uploads themselves have not run
  yet; the first one is the test.
- **Compliance and shipping know.** `app-store-review-compliance` carries the asset rules
  (no prices, URLs, other platforms or unearned awards in a banner); `ship-apple-app` lists
  Duo as required from April 2027 for builds on the iOS 27.1 SDK, and the creative assets
  as an optional row.

## 0.5.0

A minor: a new track. App Factory now ships outside the stores on Windows as well as on
the Mac — 41 skills in eight tracks. No existing skill behaves differently, except that
`launch-app` now routes a Windows release instead of calling it unmanaged.

- **A Windows track.** `windows-track` holds one skill, `windows-direct-distribution`:
  WinSparkle wired into a Tauri app and loaded at runtime, so a missing DLL costs the
  updater and never the app; the NSIS installer signed with the same EdDSA key as
  Sparkle on the Mac; and a Windows appcast of its own, because a Mac release that
  regenerates `appcast.xml` would wipe a Windows item silently. Two scripts: the DLL,
  pinned to 0.9.4 and checksum-verified, and the signed one-item feed. No Authenticode.
  It came from a working setup in one app, and an update installed on a real Windows
  machine has not been seen yet, so the skill makes that its last step before "done".
- **`enable.py` proposes it** on `tauri.windows.conf.json`, `*.nsi` or `*.wxs`, and the
  session-start hook offers it. A Tauri app's `index.html` no longer proposes
  `web-track`: it is the app's UI, not a site, which is the rule Capacitor already had.
- **`launch-app` routes a Windows release to it.** The route table and the paragraph
  after it still said the factory had no skill for Windows; they now name
  `windows-direct-distribution`, and what it leaves out: Authenticode and a Store route.
- **CI runs with RepoGuards beside it.** The workflow clones `yybd/repo-guards` (main)
  next to the checkout, so `test_init_hub` runs its 27 checks and `test_portability` its
  anchors half on every push — before, the first verified nothing and the second skipped
  half, and the run was green anyway. Only the product-name half still skips, on purpose.
- **The first eval suite**, in `plugins/apple-track/evals/`, for
  `app-store-review-compliance`: it fires in English and on the Hebrew phrase its
  description quotes, nothing fires on an unrelated request, and on a fixture with a
  camera and no `NSCameraUsageDescription` it names the key. `factory/run_evals.py` runs
  it on a copy of the track, because `defaultEnabled: false` keeps the track itself out
  of the eval sandbox. Not in CI: it costs model usage.

## 0.4.4

A patch, from the second stranger re-test. No blockers were found; these are the places
where the docs and the tools still disagreed.

- **Every Python, shell and Ruby script answers `--help`**, as QUICKSTART says. Twenty-three
  did not — counted from the files this release changes: the three Pillow scripts stopped on "Pillow is required" before printing
  their usage, `verify_assets.py` read `--help` as a file name, `capture_*.sh` and
  `run_diagnostics.sh` knew only `-h`, and the rest ignored the flag — `run-android.sh`
  and `read_app_identity.sh` went straight to work and exited 1. Each now prints its
  header and touches nothing. `check_scripts.py` fails a shell script that does not
  handle the flag.
- **`measure_copy.py` on a missing path** says so in one line, instead of a
  `FileNotFoundError` traceback. QUICKSTART's example points it at
  `fastlane/metadata`, which a fresh app does not have.
- **`init_keys.py` without `$KEYS_ROOT`** no longer says "not set, no folder" and then
  "✓ it is there". When the folder exists at `~/app-keys` but the variable is not set,
  it fails and prints the line to add — the skills read only the variable, so the old
  check passed on a setup that did not work.
- **`init_keys.py --create`** no longer makes a folder literally called
  `android/<app>-keystore/`; it makes the literal part of each slot.
- **QUICKSTART** says to add the `env` key *inside* the existing
  `~/.claude/settings.json`, not to paste a whole file — pasted as one, it replaced the
  `enabledPlugins` that `install` wrote. It also says to open `claude` from the app's
  root.
- **`enable.py`** prints the command you ran (`$AF/factory/enable.py`), not the plugin
  copy's path, and `--check` says when no track is on machine-wide.

## 0.4.3

A patch, from a stranger-install test that followed README and QUICKSTART to the letter
in an empty home directory. No skill behaves differently on a machine that was already
set up; a new one now ends up the way the docs say.

- **Tracks no longer load on the whole machine after install.** Claude Code 2.1.283's
  `claude plugin install` switches a plugin on at user scope, ignoring the tracks'
  `defaultEnabled: false` — so every installed track loaded in every directory, and
  `enable.py --check` said nothing. QUICKSTART, the FAQ and `factory-setup` now add
  `claude plugin disable <track>@app-factory --scope user` after the install, which
  leaves each repo's own settings in charge; `enable.py` prints those lines and
  `--check` fails while a track is on machine-wide.
- **`init_keys.py --create` works without RepoGuards.** With no `$KEYS_ROOT` and no
  registry it failed, contradicting QUICKSTART. It now makes `~/app-keys` and prints the
  exact `env` line to point the skills at it.
- **`enable.py` no longer prints a `marketplace add` for a marketplace that exists** —
  running it replaced a GitHub install's source with a local folder, silently.
- **`measure_copy.py` compares translations when given files, not only a folder.**
  `fastlane/metadata/*/description.txt` gave "0 candidates" and exit 0.
- **Errors and help that say what to do:** `init_hub.py` names `$APP_HUB` and the command;
  `check_name.py --help` says it queries Apple's search API.
- **QUICKSTART:** keeping `$AF` past one terminal, committing `.claude/settings.json`, a
  deterministic check (`claude plugin list` / `details`), where each skill's scripts live
  and how to run them by hand, and a full `env` example for `KEYS_ROOT`.

## 0.4.2

A patch: five places where a script did less than its skill said, found by reading
every skill against its scripts for the launch articles.

- **`code-signing-provisioning`: expired profiles are judged against today.**
  `diagnose_signing.py` compared expiry with a date written into the script, so a
  profile that expired after that day was never flagged. The skill also claimed an
  entitlements-vs-profile cross-check the script never ran; it now says so and tells
  you to read the profile's `Entitlements` yourself.
- **`appstore-media`: a failing UI test is reported again.** `capture_ios.sh` piped
  `xcodebuild` through `grep … || true`, so its exit status was always 0 and the
  "test exited non-zero" warning could not fire. It reads `PIPESTATUS` now. The help
  text's default locales also matched the code's (`en-US`).
- **`app-store-deliver`: a version in review stops `pull_and_diff.rb`.** It printed
  "metadata is FROZEN" and then exited 0 when nothing differed — "safe to deliver" to
  any caller reading the exit code. It exits 3 now.
- **`play-store-deliver`: the sync enforces Play's length limits.** The skill said an
  over-limit field stops the upload; the sync only checked that fields existed.
  `sync_from_hub.sh` now runs `validate_metadata.py` and stops on an error.
- **`android-icon-generator`: the store icon lands where it is uploaded from.** The
  documented `--play-icon` path was one `play-store-deliver` never reads.

## 0.4.1

A patch: no skill does anything different. Grove, the optional multi-repo layer, is
now called RepoGuards (its 0.2.0), and every reference here follows.

- **The anchor is `$REPO_GUARDS`.** `$GROVE` is still read, and RepoGuards 0.2.0 still
  writes it, for one release.
- **The module that finds it is `factory/repo_guards.py`** (formerly grove.py). It finds the checkout beside this
  repo as `repo-guards` (a fresh clone) or `cross-repo-guards` (an older one), and
  imports `guards_repo` from it — so it needs RepoGuards 0.2.0 or later.
- **The commands are `/repo-guards:deploy` and `/repo-guards:register-project`.**
- Links point at `github.com/yybd/repo-guards`; the old address redirects.

## 0.4.0

A minor bump: two Android skills do something they did not do before. The first
release from the public repository.

- **`play-store-ship` (android-track): `--draft`.** An app that has never been
  published accepts only draft releases — the commit fails with HTTP 400 "Only
  releases with status draft may be created on draft app." `publish_aab.py --draft`
  creates one (exclusive with `--rollout`), and the error now names the flag.
- **`play-store-deliver` (android-track): one-time products through
  `monetization.onetimeproducts`.** The `inappproducts` resource the reference
  described answers 403 "Please migrate to the new publishing API" for every app. The
  reference is rewritten around the working flow — `convertRegionPrices`, a patch with
  `allowMissing`, then activating the purchase option — and the new
  `play_iap.py` runs it from the hub, stopping first when the default listing
  language or the price is missing.
- **The product-name check reads the whole tree, in any case.** It scanned `plugins/`
  only, case-sensitively, and treated `_` as part of a word — so a name inside a video
  filename in a script comment, and one inside a lower-case domain in a decision record,
  both passed. It now reads every tracked file, and the commit-message hook shares the
  same matcher. The two it found are gone.

## 0.3.0

A minor bump: one skill changed what it does, and a new one was added. The content
architecture of a multilingual site stopped being a convention every site is measured
against and became a scaffold you ask for by name.

- **`content-site-structure` (web-track) — new, and it runs only when you ask for it.**
  It lays down the tree (`text/<lang>/` for prose, `data/` for records, `media/` for
  files, `i18n/<lang>.json` for UI strings), a `locales.json` manifest, an Astro engine
  that renders all of it at build time, and a validator. Its description says NOT
  baseline, NOT default, and the skill itself checks four things before writing a file:
  the user asked by name, no site is already in the tree, the site is not catalog-driven,
  and Astro is acceptable. Any one of those failing stops it — there is no partial
  scaffold of "the parts that are safe anyway".
- **It asks before it writes `locales.json`.** Four questions, two of which cannot be
  taken back: what a missing translation does (fail the build, render the default
  language with a visible notice, or hide the page — silence is not an option), and
  whether the default language lives at `/` or `/<lang>`. The second reaches every
  address the site will ever have indexed.
- **`page-builder` no longer prescribes a content tree.** Its step 8 declared
  `text/<lang>/`, `data/` and `media/` a baseline for every project — and a site
  already in this track keeps its prose in key/value i18n catalogs, so the pre-delivery
  checklist had been failing a live site since the day it was written. What remains is
  the principle: prose and UI strings are authored outside the markup, each in its own
  place, and no markup inside a translation value. The checklist now tests that, not
  one particular tree, and adds captions per language.
- **`frontend-design` says where content comes from.** The skill that actually writes
  the markup never mentioned it, so the convention died at the hand-off from planning.
  It now says to find the project's arrangement before writing markup — and to say so
  rather than invent one when there is none.

- **Commit messages are checked like files that ship, because they are.**
  `factory/check_commit_message.py` runs on `commit-msg` and refuses a message naming a
  machine path, a live URL or App Store id, or a product from the maintainer's list. The
  patterns are now defined once and imported by `tests/test_portability.py`, which asks
  the same three questions of shipped files. Where the name list is absent it says so
  and passes; `--no-verify` still skips it.
- **`deploy.py` installs that hook**, as its own step before verification.
  `core.hooksPath` is per-clone git config and is never committed, so a fresh checkout
  has the check off and nothing says so — the exact silence `deploy.py` exists for.

## 0.2.1

A patch: nothing changed what a skill does. Two documented claims were corrected after a
real release contradicted them, and a CI check stopped failing on work that was fine.

- **`pull_and_diff`'s `STALE` was documented as if it meant something.** It compares
  media by byte size, and Apple re-encodes every PNG it serves — so a pixel-perfect set
  reports STALE on every file. On one release it fired eighteen times and was wrong
  eighteen times. `app-store-deliver` now says to rule out re-encoding first, and gives
  the check that actually decides: download the live asset through its
  `imageAsset.templateUrl` and hash the decoded pixels, not the bytes.
- **A missing `keystore.properties` does not produce an unsigned AAB — `bundleRelease`
  dies.** `android-credentials` promised the quiet failure; the loud one is a bare
  `java.lang.NullPointerException (no error message)` at `:app:signReleaseBundle` that
  names neither signing nor the keystore, and sends you looking at the artifact instead
  of at the missing file. Both outcomes are now written down, with the NPE named as the
  first thing to trace back to this cause.

- **CI was failing on a check that passed everywhere it was written.** `check_scripts.py`
  exempts Pillow from the import check — a build runner has nothing installed — and then
  ran `--help` anyway, which the three image scripts refuse to answer without it. The
  exemption now covers both halves: a declared dependency that is genuinely absent makes
  a script "checked statically only", reported by name, never failed on. It is narrow —
  a real fault in those scripts still fails wherever Pillow is installed, which is every
  machine that runs the skill. And the runner now installs Pillow, so the gate exercises
  all 57 rather than 54.

## 0.2.0

A minor bump rather than a patch: several skills changed what they do, not only how
well. The changelog folder moved to `changelogs/<versionCode>/<locale>.txt`,
`prepare-app-release` swapped two steps, and `enable.py` now ships inside the
`factory-setup` plugin (`factory/enable.py` is a shim, so existing instructions still
work).

### What a stranger following QUICKSTART hit, fixed

- **`init_keys`, `init_hub`, `check_urls` read `$KEYS_ROOT` / `$APP_HUB` before grove.**
  They said "grove is not on this machine" to a reader the page had just told did not
  need it. The message, when it does appear, now says grove is optional and what to set
  instead. The dashboard still needs grove and says why.
- **`credentials.py --keystore <app>`** exists. `play-store-ship` had invoked it since
  0.1.0; the function existed and the flag did not.
- **One changelog shape**: `changelogs/<versionCode>/<locale>.txt`. `store-metadata-writer`
  said flat, `publish_aab --notes-dir` reads a folder. `prepare-app-release` bumps the
  version *before* writing the changelog whose folder is named after it.
- `stage_release.sh` works from the project, not from inside the plugin cache.
  `asc_common.rb` no longer swallows the argument after a boolean flag (`--force
  --locales en-US` uploaded a preview to every locale). `verify_assets.py` fails on a
  path that does not exist instead of passing with "0 checked". `frameshot.py` says
  Pillow is missing instead of a traceback. The localisation scan no longer counts
  `id:`/`on:`/`to:` as languages.
- **`enable.py`** honours a `false`, enables a monorepo app in the directory the session
  opens in, does not propose `web-track` for a Capacitor app's own `index.html`, reports
  enabled-but-not-installed as a failure, and warns about the CLI's "enable it with
  `claude plugin enable`" hint, which enables globally.
- **The setup hook** prints the real path of `enable.py` (a GitHub-added marketplace is
  cloned whole into `~/.claude/plugins/marketplaces/`), speaks up when the tracks are
  enabled at the git root and the session opened below it, and names a settings file
  that exists and does not parse.
- Skills stopped describing what does not ship: `web-seo`'s `snapshot.py`, `price-sync`'s
  live store read.

### The hub stopped being assumed

- **Standalone works in Ruby too.** `asc_common.rb` aborted without `$APP_HUB`, so all
  seven App Store helpers died in the mode both deliver skills promise — including the
  step they call MANDATORY. `ASC.tree` now returns the hub when there is one and the app
  repo's own `fastlane/` when there is not, and both `pull_and_diff` guards run in either
  mode.
- **`## Prerequisites` at the top of every skill** — tools with their install commands,
  credentials and how they are found, whether the hub is required/optional/unused, and
  which other plugin's skills it leans on. Four of 39 had one.
- `launch-app` writes its state file to the repo without a hub; `play-store-media`,
  `play-store-ship`, `android-icon-generator` and `prepare-app-release` each gained the
  second path.
- **`DATA.md` is no longer described as where a credential lives** (11 places). The
  resolvers ranked it third and called it legacy; the prose said otherwise.
- One owner for Play graphics (`play-store-media`). `deliver_iap.rb` removed — an exact
  subset of `provision_iap.rb`. `notarize_dmg.py store-creds` removed — a fallback for a
  skill in the same plugin. `apple_creds.py check` asks the resolver instead of four
  folders of its own.

### Being installable by someone else

- **`enable.py` ships inside the `factory-setup` plugin**, so it is on any machine that
  installed the marketplace. `factory/enable.py` stays as a shim.
- **QUICKSTART's first line works**: `claude plugin marketplace add yybd/app-factory`,
  and `$AF` for the checkout it creates.
- **[FAQ.md](FAQ.md)** — a glossary of the eight words this project uses in a particular
  way, plus how to update, how to turn a track off, and what the CLI's "enable it with
  `claude plugin enable`" hint actually does (it enables globally).
- **[SECURITY.md](SECURITY.md)** — what is handled, what is checked, how to report.
- **`factory/bump_version.py`** — the version in all eight places, and the release steps
  printed rather than run. [CONTRIBUTING.md](CONTRIBUTING.md#releasing) documents them.
- `APP-LIFECYCLE.md` is a product map again: eight steps, both shapes, only skills that
  ship. The studio run-book it was is
  [`docs/decisions/3-studio-flow.md`](docs/decisions/3-studio-flow.md).
- `factory/deploy.py` is marked the maintainer's tool (it needs grove), reinstalls what
  `update` left stale, and `factory/README.md` indexes every script with that column.

### New checks

- **A missing or malformed `## Prerequisites`** (`check_skills --strict`): the four
  lines are fixed, and the hub one must say `not used` / `optional` / `required` —
  which is the word a person without a hub is looking for.
- Two descriptions sharing a **trigger sentence** without quoting it (`check_skills`) —
  three pairs were, and are not now. A shared boundary sentence is a note, not a failure.
- A **script named in a skill that ships nowhere** (`check_skills`).
- A test that ran **zero checks** is shown as `·` with "NOTHING VERIFIED", not `✓` (`ci.py`).
- **Product names**, from a list outside the repo (`~/.claude/.app-factory/fingerprints.txt`),
  because a name in prose has no shape a regex can find; skipped loudly when there is
  no list (`test_portability`). Its first run found one more.

## 0.1.0

The first version that exists as a version. Everything before it was a git SHA, which
is what `claude plugin update` fell back to — so "is it up to date" had no answer a
person could read.

Six tracks, 38 skills: Apple (16), Android (9), cross-store (7), web (3), Capacitor (2),
design (1).

### The install stopped assuming one machine

- **One credential resolver per track**, asked in a documented order: the environment,
  then `$KEYS_ROOT/credentials.json`, then the folder convention, then a studio hub's
  `DATA.md` for an installation that predates the JSON. Three mechanisms answered this
  before and they did not agree — one of them read an identifier out of labelled prose
  in a markdown file, which no other developer has.
- **The hub is optional.** Both delivery skills promised a mode where the repo's own
  `fastlane/` is the source of truth; no script implemented it, so it failed at the
  first command. It works now, and is selected automatically when there is no hub.
  Verification runs in both modes — only the copying is conditional.
- **The Android track stopped assuming Capacitor.** Native is the default; a hybrid
  project is an explicit branch. Both Gradle DSLs are read, and the JDK version is taken
  from the project's own toolchain rather than hardcoded.
- **No default language.** The localisation scan discovers a project's languages from
  its own translation tables instead of searching for Hebrew, and capture, templates and
  fonts take the locale from the app.
- **`price-sync` and `web-seo` ship their scripts.** Both drove tools that lived in a
  private repo, so for anyone else both skills began with a command that did not exist.

### Skills got a shape, and a checker that enforces it

- Every description is within budget, says when to use the skill and what it is **not**
  for, and carries trigger phrases in both languages. Ten were over budget; the largest
  was 2,675 characters — a document, loaded in every session that enabled the track.
- Every skill has a `Boundaries` section. Twenty had none, and overlap is what a library
  this size produces on its own: three skills claimed the screenshot job.
- `factory/check_skills.py` enforces all of it, including the failure that is invisible
  on screen: a hyphenated word split across lines, which a folded YAML scalar turns into
  two words and a skill name that matches nothing.

### Single sources for things written many times

- Apple's accepted media dimensions, in one JSON the scripts read and the reference
  table is generated from. Seven copies had already disagreed about which iPhone family
  a size belongs to.
- The certificate table, read by both signing skills instead of written out twice.
- Each track's README is generated from the skills it holds.

### Fixed

- `reviews.py` and the dashboard's store column referred to a name their module never
  defined; the Play reviews skill could not run at all, including `--help`.
- The dashboard read a registry path that exists only where someone had made it a
  symlink by hand, so it could not run on a fresh clone.
- Around 25 script references resolved only from a directory a session is never in.
- Seven shipped scripts defaulted to a path under one person's home directory.
- The Play metadata scripts did not understand the layout their own skill sends them to,
  and created `images/icon/` as a directory where `supply` reads `images/icon.png`.
- The hub contract, its initialiser and the skills described three different trees.
- `app-profile` resolved the hub with `git rev-parse`, so from an app repo it wrote the
  profile into the wrong repository.
- Contradictions between skills: the media/copy order, which skill uploads, the Play
  changelog shape, and an in-app-purchase limit that was wrong by 120 characters.

### Licensing

- `frontend-design` is Apache-2.0, derived from `anthropics/skills`; its licence and a
  notice of what was changed now ship beside it.
- `web-design-guidelines` is MIT, © 2025 Vercel Labs, and says so.
- Both plugin manifests previously claimed the work as MIT and ours.

### Checkers

Four were green while every one of the above was true. Each now catches its own blind
spot, and each was verified by reintroducing the bug it was written for:

| | was | now |
|---|---|---|
| `check_scripts` | parse and imports | also runs `--help`, which is what catches a missing attribute |
| `test_portability` | `.md` and `.json` | every shipped file, plus real app names and store ids |
| `check_references` | anchored paths only | relative paths resolved against the citing file |
| `check_bilingual` | documents with a language line | also those without one |
