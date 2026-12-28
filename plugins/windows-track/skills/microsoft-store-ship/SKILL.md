---
name: microsoft-store-ship
description: >-
  Take a Windows desktop app (Tauri first) to the Microsoft Store as an MSIX, from a
  Mac: reserve the name in Partner Center, build without the updater, pack with
  Microsoft's tools in a local VM, prove that the package installs, starts and gets
  through the firewall, then fill the submission page by page up to the Submit button.
  Use when the user wants an app on the Microsoft Store or Windows Store, asks for an
  MSIX, a Partner Center submission, or how long certification takes, or says "חנות
  וונדוס", "להעלות לחנות של מיקרוסופט", "חבילת MSIX". It does NOT write the listing
  copy (store-metadata-writer does), does NOT build the direct-download installer or its updater
  (windows-direct-distribution), and never presses Submit without the owner's yes.
---

# Ship a Windows app to the Microsoft Store

The Store takes an **MSIX** or a link to an EXE/MSI installer. Take the MSIX: the Store
signs it, free, so nobody sees a SmartScreen warning. An EXE or MSI has to be
Authenticode-signed with a certificate you buy. Tauri does not make an MSIX; the script
here does, around the exe that `cargo-xwin` already cross-compiles on a Mac.

Five things carry the weight, each explained in [references/msix.md](references/msix.md):

1. **The package must carry the identity Partner Center assigned**, letter for letter.
2. **No updater in the build.** The Store updates the app.
3. **An app that listens on the network needs a firewall rule in the manifest, for all
   profiles.** Windows 11 calls a new home network public.
4. **Install it before submitting.** Packing proves nothing: every fault found on this
   skill's first app appeared only once the package ran.
5. **The first submission is made in Partner Center, by hand.** The API works only after.

## Prerequisites

- **Tools:** on the Mac `brew install llvm imagemagick`,
  `cargo install --locked cargo-xwin`, `rustup target add x86_64-pc-windows-msvc`, Node
  (`npx`), `python3`. Parallels Desktop with a Windows 11 VM, running and signed in —
  `makepri` and `makeappx` run only on Windows. The script fetches them once from
  Microsoft's BuildTools NuGet package.
- **Credentials:** a Partner Center developer account, signed in to in the user's own
  browser. No key is needed for a first submission.
- **Hub (`$APP_HUB`):** optional — with one, the listing text is read from
  `<slug>/store/microsoft/<locale>/`, where `store-metadata-writer` wrote it; without
  one there is no writer for this store's text: say so, and adapt the text written for
  the other stores only with the owner's yes, showing it before it is filled in.
- **Other tracks:** `store-metadata-writer` (shared-track) and `writing-style` (writing-track) for
  the listing copy. In this track, `windows-local-build` explains the cross build and the VM,
  and `microsoft-store-media` makes the screenshots and images.

## Workflow

### 1. Does the repo already have a script?

Look for `*msstore*` or `*msix*` beside the other release scripts, and run that one if it
exists. Otherwise use [scripts/msix.sh](scripts/msix.sh) from the app's directory:

```bash
bash ${CLAUDE_PLUGIN_ROOT}/skills/microsoft-store-ship/scripts/msix.sh --help
```

If another session may be working in the same checkout, build in a `git worktree` of its
own: a Store build leaves its web bundle and sidecars where a direct build would pick
them up. `cp -cR` clones `node_modules` there at no cost in disk; where the web bundler
keeps its cache under `TMPDIR` (Metro does), give that build a `TMPDIR` of its own.

### 2. Reserve the name

Partner Center → Apps and games → New product → **MSIX or PWA app** → Check availability.
**Reserving needs the owner's yes**: it creates a product in their account, and the name
is released if nothing is submitted within three months. A product made as "EXE or MSI
app" is another type; do not reuse it for an MSIX.

Then Product management → **Product identity**, and copy the three values.

### 3. Add the Store build to the project

```bash
msix.sh init
```

- `src-tauri/msstore/identity.json` — the three values, the Store ID and the app's
  languages (`en-US` first). They are public: every copy of the package carries them.
- `src-tauri/msstore/AppxManifest.xml` — delete the firewall block, or uncomment it and
  name each exe that listens beyond `127.0.0.1`, sidecars included.
- `src-tauri/tauri.msstore.conf.json` — a `null` drops a resource the Store build must
  not have, such as `WinSparkle.dll`.

The updater must sit behind a Cargo feature, so that the Store build can leave it out
(`--no-default-features`, or `MSIX_CARGO_ARGS`). If it does not, move it there first. A
"Check for updates" control has to be hidden too. Whatever the app leaves out of its
other store builds is left out here: use the same flag.

### 4. Build, pack, and prove it on Windows

```bash
msix.sh build                 # the web bundle and sidecars must be fresh — build them first
msix.sh pack-test && msix.sh install-test && msix.sh check
```

`pack-test` packs the same files under a test identity that Windows 11 installs unsigned,
so no certificate goes into the VM. **If the direct version is installed there, back up
its data first**: the packaged app opens the same files under `%APPDATA%`.

Read `check` for four things:

| Line | What it must say |
|---|---|
| `window:` | the app's own title — not an error dialog's — and in how many seconds |
| processes | the app **and** every sidecar |
| ports | a live connection to whatever the app talks to on the local network |
| firewall rules | `Allow` for every exe that listens, and no rule Windows added itself |

A rule for the app's exe that the manifest did not declare means Windows asked the user.
Find what listens on all interfaces: in Rust, `portpicker` does, for a moment; bind
`127.0.0.1:0` instead. A prompt left open from an earlier run writes its rule when someone
answers it later, so clear it and run `install-test` again before drawing a conclusion.

Then look at the window **and at the app's icon in the taskbar**: a grey square is a broken
icon index, which no other check here shows. `check` saves a screenshot, which shows only the lock
screen when the VM is locked: ask the user to unlock it. Ask before using a VM someone is
working in.

```bash
msix.sh pack                  # the Store package, with the real identity
msix.sh uninstall-test
```

### 5. Fill the submission — up to the button

**Before opening Partner Center, check that the listing is ready**, and stop for what is
missing — a submission filled halfway is a draft somebody has to find again:

| | Ready when | Missing → |
|---|---|---|
| Text | every listing language has `description.txt` in `<slug>/store/microsoft/<locale>/`, and the owner approved the listing | `store-metadata-writer` |
| Screenshots | every listing language has at least one in `<slug>/media/microsoft/<locale>/desktop/` | `microsoft-store-media` |
| Captions | `captions.txt` has a line for each screenshot, where captions are used | `store-metadata-writer` |
| Privacy URL | it answers | `privacy-scan`, then the site |

Open the product and press **Start submission**. What each page asks, its limits and its
traps are in [references/partner-center.md](references/partner-center.md). In short:
price and markets, properties (category, privacy policy), the age-rating questionnaire,
the package, a listing per language with at least one screenshot, and the two texts only
the testers read — why the app needs `runFullTrust`, and how to test it.

- **The package is usually too big for the browser tool** (10 MB in one call). Ask the
  user to drag the file onto the Packages page; give them its full path.
- **The questionnaire and the privacy answer are declarations in the owner's name.**
  Propose answers from the code, and let the owner confirm them.
- **An app that needs other hardware** — a player, a printer, a server — needs a note
  that says what a tester can do without it, or a short video. Otherwise "it does nothing"
  is what gets reported.

### 6. Submit — only on the owner's yes

Show what goes out: the version, markets, price, languages, and whether it publishes by
itself after certification (Submission options). Then ask. Certification takes **up to
three business days**; a failure comes with a report, and a fixed submission starts over.

### 7. Record it

In the app's README: the Store ID, the command that builds the package, and what the VM
check found. Add the Store link to the site only after the app is live.

### The version on the website, when there is one

Certification decides when a version is live, so run this after the Store shows it, on a
first release and on every update. It compares the version each download link
of the site shows with the one that is live, and changes nothing:

```bash
if [ -n "${SITE:-}" ] && grep -q '"versions"' "$SITE/package.json" 2>/dev/null
then npm --prefix "$SITE" run --silent versions -- --check
else echo "no site to update"; fi
```

- **no site to update**, or **up to date**: say so; nothing more to do. An app that is
  not on the site is not in the check at all.
- **the site is behind**: show the lines, and ask whether to update the site. On a yes
  the site's own publish command does it, run in a session that stands in `$SITE`; from
  the app's repo, hand the owner the line to run. Publishing sends whatever else waits
  there, so it is never run on this skill's own decision.

## Updates

Raise the version (the fourth part stays 0; the Store keeps it), run step 4 again, upload
the new package to a new submission and fill "What's new" from `release_notes.txt`. From the second submission on
the Store's API or the `msstore` command can do it, which needs an Entra app linked to the
Partner Center account — [details](references/partner-center.md#the-api-and-the-msstore-command).

## Scripts & assets

- [scripts/msix.sh](scripts/msix.sh) — init, build, pack, pack-test, install-test, check,
  uninstall-test. It uploads nothing.
- [assets/AppxManifest.xml](assets/AppxManifest.xml), [assets/identity.json](assets/identity.json),
  [assets/tauri.msstore.conf.json](assets/tauri.msstore.conf.json) — what `init` copies.

## References

- [references/msix.md](references/msix.md) — the package: identity, versions, icons, the
  firewall, where data goes, start-up time, installing unsigned, what stays unproven.
- [references/partner-center.md](references/partner-center.md) — the submission page by
  page, field limits, images, the API.

## Report

When the run stops — at a filled submission, or earlier — say this in the conversation,
in the user's language:

- **Read** — which script ran (the repo's own, or `msix.sh`); `identity.json` against
  Partner Center's Product identity page; the listing text that was adapted, and from
  where.
- **Changed** — in the repo: `src-tauri/msstore/`, `tauri.msstore.conf.json`, the
  updater's Cargo feature, the README. On the Mac: the `.msix`, its path and version.
  In the VM: the test package installed and removed, and whether the direct version's
  data was backed up. In Partner Center: the name reserved, the pages filled, the
  package the user dragged in. `msix.sh` uploads nothing; say plainly whether Submit
  was pressed, and on whose yes.
- **Verified** — `check`'s four lines as they read, and the taskbar icon.
- **Open** — the submission's state (draft, in certification, failed with a report);
  declarations the owner has not confirmed; what [msix.md](references/msix.md) lists as
  unproven; the Store link on the site, which waits until the app is live.

## Boundaries

This skill **builds, checks and fills in** a Store submission. The direct-download
installer, its updater and its feed are `windows-direct-distribution`; the cross build and
the VM in general are `windows-local-build`. Listing copy is written by `shared-track`'s
`store-metadata-writer`, to the rules in its `microsoft.md` reference; this skill puts it
into the Store's form and writes only the two texts the certification testers read. It does not Authenticode-sign anything, and does not submit, publish or
answer a declaration without the owner.
