*English · [עברית](UPGRADING.he.md)*

# Upgrading

What stops working when you move to a newer version, how you notice, and what to do.
The [changelog](CHANGELOG.md) says everything that changed; this page says only what
needs something from you. Newest version first.

## How to upgrade

```bash
claude plugin marketplace update app-factory
```

```bash
claude plugin update <track>@app-factory
```

Run the second line once per track you have installed, then open a new session: a
running session keeps the skills it loaded. If you work from a checkout of this repo,
`python3 factory/deploy.py` does all of it, and `python3 factory/deploy.py --check` says
what is still behind.

## 0.31.0 → the next version

### 1. `privacy-scan` needs `writing-track` to write the text

- **You notice:** in a repo with `shared-track` alone, the scan and its table run, and the
  skill stops before writing `privacy.md`'s text.
- **Do:** enable `writing-track` in that repo (`factory-setup`), and run the step again.

## 0.30.0 → 0.31.0

Nothing stops working. Two things appear.

### 1. An AppImage build makes a second root, and opens the file there

`linux-local-build` now opens an AppImage in a Debian that has no WebKit and no GTK,
instead of in the root it was built in.

- **You notice:** the first AppImage build takes longer and the VM gains a folder,
  `/srv/bare-<arch>` (1.5 to 2 GB). The picture is `<arch>.appimage.png`.
- **Do:** nothing. `LINUX_BARE=skip` goes back to opening it in the build root, which
  proves less. To take a GPL library out before the file is packed, point
  `LINUX_APPIMAGE_PREPARE` at a script of your own; the skill has an example.
- **Know before relying on it:** a file that was packed again is not the file Tauri
  signed. An app that uses Tauri's updater signs it afterwards.

### 2. After an upload, the skills compare the version with your website

`release-app` (step 8b) and the skills that upload a version check what your site
shows beside each download link, and ask before the site is published.

- **You notice:** one more question at the end of a release — only when `$SITE` is set
  and that repo has a `versions` script. Without them nothing changes.
- **Do:** nothing, or write the script: [the site contract](docs/contracts/site.md)
  says what it has to do.

## 0.29.0 → 0.30.0

Nothing stops working. Two things are new, and one of them shows up without being
asked for.

### 1. A new track: `linux-track`

`linux-local-build` and `linux-direct-distribution` — a deb and an AppImage, built on a
Mac in a VM and published from your own server.

- **You notice:** nothing, until you enable it. `python3 factory/enable.py` proposes it
  in a repo that has a `src-tauri/tauri.linux.conf.json`.
- **Do:** in such a repo, run `enable.py`, run the
  `claude plugin install linux-track@app-factory` line it prints, and commit the
  repo's `.claude/settings.json`.
- **Know before relying on it:** the deb path has been run, and an AppImage has been
  built, checked and opened. Tauri's updater on Linux has not — its steps are written
  from Tauri's documentation and say so.

### 2. `release-app` reads a seventh route: direct for Linux

- **You notice:** the table `release-app` shows has a "direct, Linux" row. In a repo
  with a `tauri.linux.conf.json`, or a `deb` or `appimage` target named in
  `tauri.conf.json`, it comes out as *first* until the state file's `Routes` line
  records where the package is live.
- **Do:** if the app already ships on Linux, add it to the `Routes` line —
  `direct Linux: live at <url of the package>` — and the row becomes *update*. If the
  config is there and the app does not ship on Linux, say so when the table is shown.
- **A Tauri app with the default targets** gets no Linux row: only a config that names
  Linux counts.

## 0.28.0 → 0.29.0

### 1. Two skills in `apple-track` have new names

`localization-i18n` is `apple-localization`; `app-icon-generator` is
`apple-icon-generator`. Each platform's skill now starts with its platform.

- **You notice:** `/localization-i18n` and `/app-icon-generator` are not found.
- **Do:** call them by the new name. Your own notes or `CLAUDE.md` lines that name the
  old ones: rename them. A script of yours that runs one of their scripts by path
  (`…/skills/localization-i18n/scripts/…`) needs the new folder name.
- **Nothing else changed** in either skill, and nothing in your app's files.

## 0.27.0 → 0.28.0

### 1. `seo-strategist` is two skills: `seo-measure` and `content-planner`

Measuring and planning run at different paces, and one skill did both. `seo-measure`
takes the 28-day reading, holds the target and gives the verdict; `content-planner`
keeps the backlog, reads the competitors and writes the brief. `web-seo` no longer
takes the reading: it owns whether a page can be found, and nothing else.

- **You notice:** `/seo-strategist` is not found. "Are we on target" and "how is the
  site doing in Google" load `seo-measure`; "what should we write" and "brief this"
  load `content-planner`.
- **Do:** nothing to install — both are in `web-track`. Your own notes or `CLAUDE.md`
  lines that name `seo-strategist`: rename them by what they ask for.
- **Your record is untouched.** The state directory (`state_dir` in the site's
  descriptor) keeps the same files; `seo-measure` reads `readings.jsonl`, `targets.json`
  and `actions.jsonl` as they are, and `content-planner` reads `backlog.md`, `briefs/`
  and `competitors/`.
- **Scripts moved with their owner.** `seo_state.py` and `volatile.py` are in
  `seo-measure`; `page_facts.py` in `content-planner`; `access_check.py` in `web-seo`.
  A command you saved with the old path needs the new one.

### 2. A gate before a publish, if you want one

`web-seo`'s `audit.py --gate <file>` exits 1 only on a **new** finding that keeps a page
from being found. To turn it on for a site: run it once with `--gate-write` to record
what is there today, commit the file, and put the command in front of the site's
publish step. Nothing changes for a site that does not.

### 3. When is the next reading due?

`seo_state.py due` (in `seo-measure`) prints how old the last reading and the last live
check are and when each is next due. Nothing runs on a schedule; this line is the
reminder, and `web-seo`, `seo-measure` and `release-app` print it.

## 0.26.0 → 0.27.0

### 1. `launch-app` and `prepare-app-release` are one skill: `release-app`

The two release orchestrators overlapped, and neither fitted an app that is live in one
place and new in another. `release-app` replaces both: on every run it reads each route
— App Store, Google Play, Microsoft Store, direct for Mac, direct for Windows, the site —
from the code, from what is live and from the hub, and runs the launch steps or the
update steps per route.

- **You notice:** `/launch-app` and `/prepare-app-release` are not found, and a prompt
  such as "launch my app" or "prepare the release" now loads `release-app`.
- **Do:** nothing to install — it is in `shared-track`, which you already have. Use
  `release-app` wherever you used either. Your own notes, scripts or `CLAUDE.md` lines
  that name the old skills: rename them.
- **A launch in progress:** the state file is the same file in the same place,
  `<slug>/README.md` in the hub, and `release-app` reads it. Its `Routes` line is now
  compared with what is live on every run. A route that went live and was never closed
  in the file comes out as a *conflict*: the skill shows the three sources and asks; say
  the route is live, and it closes it in the file.
- **An update with no hub** still runs. A run in which a route is released for the first
  time needs a hub, as `launch-app` did.
- **The Microsoft Store** is now a route like the others: `release-app` reads it and
  calls `microsoft-store-ship` at its shipping step. Running that skill on its own still
  works.

## 0.25.0 → 0.26.0

This version moves every word about an app onto one path — written in the hub, reviewed,
then built — and removes what was kept for the older layout. Most of the list below is
one-time work per repo or per app.

### 1. Two skills moved to a new track: enable `writing-track`

`writing-style` and `copy-audit` left `shared-track` for the new `writing-track`, which
also holds `page-copy`, `translate-copy`, `copy-review` and `content-flow`.

- **You notice:** `writing-style` or `copy-audit` is not offered in a repo where it used
  to be; a localization or store-metadata skill stops at its translation step and says
  `translate-copy` is not available.
- **Do:** in each repo that has `shared-track`, `web-track` or a platform track, run
  `python3 factory/enable.py` (it now proposes `writing-track`), run the
  `claude plugin install writing-track@app-factory` line it prints, and commit the
  repo's `.claude/settings.json`.
- **If you call the copy measurer from your own script:** `measure_copy.py` is now under
  `writing-track`'s `writing-style` skill, not `shared-track`'s.

### 2. Translation needs `writing-track`

`localization-i18n`, `android-localization`, `capacitor-localization`,
`app-store-metadata` and `play-store-metadata` no longer decide what a translated
sentence says. They hand the strings to `translate-copy` and place what comes back.
There is no "translate here instead" path.

- **Do:** enable `writing-track` beside every platform track (item 1).

### 3. The README identity block gains a field; the profile loses strings

The name and subtitle live in the app's README only. Google Play's short description
joins them, and the profile no longer holds it, nor the site's card sentence, hero line
and meta description.

- **You notice:** `store-metadata-writer` or `play-store-metadata` reports no Play short
  description for an app that ships on Google Play.
- **Do:** run `app-identity` on the app; it adds `Play short description` to the README
  identity block. In the profile's *Derived copy*, delete the card sentence, the short
  description and the hero tagline, and add the new `Promo line` (up to 170 characters),
  which the App Store's promotional text is written from — or run `app-profile` again
  and let it do both.

### 4. An app's page is written in the hub, and `copy-audit` compares with it

The words of an app's web page are `page-copy`'s, in `<slug>/site/page.md` (and
`page.<lang>.md` per language). `copy-audit` compares the site with that file and with
nothing else.

- **You notice:** `copy-audit` reports one `site-copy` finding for every app that is on
  the site and has no `site/page.md`, and compares none of that page's wording. Facts —
  price, language count, an old name — are still checked.
- **Do:** run `content-flow` on the app (or `page-copy` alone). An app whose profile
  marks it withdrawn gets no finding.

### 5. `launch-app` needs a hub

It read its routes from the profile, which lives in the hub, so "optional" was never
true. The `LAUNCH.md` file in the app's repo is no longer written or read.

- **You notice:** `launch-app` stops at once when `$APP_HUB` is not set.
- **Do:** `python3 factory/init_hub.py --create`, then start the launch again. A launch
  that was in progress in a `LAUNCH.md`: copy its state into the hub file `launch-app`
  creates, and delete the old one.

### 6. Every skill reports, and a text is reviewed before the next stage

Each skill ends with a `Report`; the ones that write customer-facing text append it to
`<slug>/content-log.md` in the hub (`CONTENT-LOG.md` in the app's repo when there is no
hub) and stamp the file they wrote. `store-metadata-writer`, `ui-strings` and
`page-copy` end in `copy-review`, and an orchestrator moves on only when the newest
review of a text says *passed*. The contract is
[docs/contracts/content.md](docs/contracts/content.md).

- **You notice:** a new `content-log.md` per app; `content-flow` or a release
  orchestrator stopping on a text that has no review, or whose review is older than the
  text.
- **Do:** nothing to set up. Commit the log with the text it describes. A review by a
  model of another family runs only when you say so.
- **If you keep your own skills in a fork:** `factory/check_skills.py` now fails a
  `SKILL.md` with no `## Report` section before `## Boundaries`.

### 7. `aso-keywords` hands over terms and drafts no copy

Step 6 gives `store-metadata-writer` the terms each visible field should carry; step 5
proposes a name and subtitle, and `app-identity` decides them. The older audit script
is removed.

- **You notice:** a command or note of yours that runs `analyze_keywords.py` fails.
- **Do:** use `allocate.py --check --metadata <root> --cc <storefront>`; it runs the
  same audit.

### 8. Apple: store export signs automatically, and two older layouts are not read

- **Export.** An App Store export — iOS, and a Mac App Store build from an ordinary
  Xcode project — uses `signingStyle: automatic` with `-allowProvisioningUpdates` and
  the App Store Connect API key. A manual profile remains only for a Tauri Mac App Store
  build. The Mac half was decided on 2026-12-27 and not yet confirmed by a real export:
  if yours fails, the manual profile recipe is still in `code-signing-provisioning`.
  **Do:** remove `signingStyle: manual` and the `provisioningProfiles` map from an
  export options file you keep for those two cases.
- **Screenshots.** `app-store-deliver`'s sync no longer reads a flat
  `store/apple/screenshots/<locale>/` folder in the hub. **You notice:** the sync warns
  that a locale would ship no screenshots. **Do:** move the images into the app's media
  tree, where `appstore-media` writes them.
- **In-app purchases.** `provision_iap.rb` creates a new product only from a
  `product.txt` of `key: value` lines with `reference_name:`. **You notice:** it stops
  and names the missing line. A product that already exists in App Store Connect is not
  affected. **Do:** run `store-metadata-writer` to rewrite the file, or add the line.
- **Review notes.** `app-store-review-compliance` writes them to
  `<slug>/store/apple/metadata/review_information/` in the hub, where a sync does not
  delete them. **Do:** move notes you kept only in the repo's `fastlane/` tree.

### 9. Web: one rule for languages, and the site says what its commands are

- `page-builder` no longer offers a language switcher that swaps text in the browser.
  Each language has its own URL and its content is in the served HTML. A page already
  built the other way keeps working; the skill will not plan a new one like it.
- `web-seo` names no site's commands. **You notice:** it reports a missing sitemap or a
  stuck deploy without naming the command that fixes it. **Do:** add `sitemap_command`,
  `verify_command`, `analytics_script` and `conversion_events` to the site's
  `.claude/seo-site.json`, as [site-descriptor.md](plugins/web-track/skills/web-seo/references/site-descriptor.md) lists them.

### What is deliberately not rewritten when you run an app again

Running `content-flow` on an app that is already live keeps three things as they are:
the name and subtitle (`app-identity` changes them only with you), the keyword fields
and their experiment record (`aso-keywords`), and the app's glossary (`translate-copy`).
