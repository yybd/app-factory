---
name: linux-direct-distribution
description: >-
  Publish a Linux desktop app (Tauri first) outside any store, from your own download
  server: a deb that tells the user a newer version exists and opens the download page,
  an AppImage that updates itself through Tauri's updater with signed updates, the
  upload order that never writes over a published version, and what distributing the
  libraries an AppImage packs obliges you to. Use when the user wants to publish a
  Linux build, asks for a download URL, an update notice in the deb, a self-updating
  AppImage, to sign Linux updates, or which licences an AppImage must carry, or says
  "הפצה ללינוקס", "לפרסם את חבילת ה־deb", "עדכון עצמי ב־AppImage", "הודעה על גרסה חדשה
  בלינוקס". It does NOT build or test the packages (linux-local-build), does not choose
  hosting or hold its credentials, does not publish to Flathub, Snap or an apt
  repository, and is not legal advice.
---

# Direct distribution for a Linux app — a deb that announces, an AppImage that updates

Linux has no one store and no one package. This skill ships two files from your own
server and gives each the update path its format allows:

| Package | Who updates it | What the app does |
|---|---|---|
| **deb** — Ubuntu, Debian and their relatives | the user, by installing the next deb | reads a small version file, says a newer version exists, offers to open the download page |
| **AppImage** — one file for most distributions | the app itself | Tauri's updater downloads the next AppImage, checks its signature, replaces the file |

A deb is owned by the system's package manager, and an app that replaced its own files
would leave that database wrong. So in a deb the app **announces and does not replace**.

Four things carry the weight, each with its reasons in the references:

1. **The announcement follows the package, never leads it.** The version file changes
   only after the package is up and read back. An app told about a version that is not
   there sends its user to a dead link.
2. **A published version is never written over.** A file that changed under an
   unchanged name breaks every signature and every checksum made of it.
3. **Linux has its own feed**, beside the Mac's and the Windows one, so a release of
   another platform cannot wipe it.
4. **An AppImage makes you the distributor of every library in it.** Most are LGPL:
   that obliges a licence text, the source of the exact versions, and libraries a user
   can replace.

**What has been run, and what has not.** The deb path — publish, read back, the
version file, the notice in the app — is how one app ships. **Everything about the
AppImage is not tested**: the updater's wiring, the signing, the feed and the licence
obligations are written from Tauri's documentation and from the licences' own terms,
and no AppImage has been published through this skill. Each such step says so. Fill
[LESSONS.md](LESSONS.md) from the first release.

## Prerequisites

- **Tools:** the packages, built and checked by `linux-local-build`; `curl`, `cmp`,
  `python3`; the project's own upload tool, already signed in (an object store's CLI,
  `rsync`, whatever the site uses). For a signed AppImage: the Tauri CLI
  (`npx tauri signer …`).
- **Credentials:** none for the deb. For the AppImage, Tauri's updater key pair — its
  own key, **not** the Sparkle key the Mac and Windows builds share. The private half
  and its password stay under `$KEYS_ROOT/signing/tauri/<app>/`
  (`docs/contracts/keys.md`), never in the repo and never in the VM. The hosting
  credential belongs to the upload tool, not to this skill.
- **Hub (`$APP_HUB`):** optional — with one, the notes the update window shows are
  `<slug>/store/direct/release-notes/<version>/<locale>.txt`, written by
  `store-metadata-writer`. Without one, the update window shows the version alone.
- **Other tracks:** `store-metadata-writer` (shared-track) for those notes;
  `page-copy` (writing-track) and the site's own skill for the download page. In this
  track, `linux-local-build` builds what this skill publishes, and makes the licence
  list it needs.

## Workflow

### 1. Confirm the plan with the user

- **Which packages:** deb, AppImage or both, and for which architectures.
- **Where they live.** A versioned folder that never changes once written:
  `https://<host>/<app>/releases/linux/<version>/<App>-<version>-<arch>.deb`.
- **The version file's URL** (deb) and **the feed's URL** (AppImage). Both are compiled
  into every installed copy, so they cannot move later without stranding them.
- **The download page** the notice opens. It names both architectures and says how to
  tell which one a computer is (`uname -m`: `x86_64` is amd64, `aarch64` is arm64).
- **What the page must say beside the link:** the oldest system the package starts on
  (the glibc line in `linux-local-build`'s report — Ubuntu 22.04 and newer when built
  there), and what was not checked on a real x64 computer, if it was not.

### 2. The deb: a notice in the app

The app keeps one number in its repo and publishes it as a tiny file:

```json
{ "version": "1.4.0" }
```

Once a day, and from a menu item, the app requests that file, compares it with its own
version, and when the file's is newer **offers to open the download page**. It
announces each version by itself once. The request carries nothing about the computer.
[references/deb-notice.md](references/deb-notice.md) has the rules the notice follows
and what to test.

The check belongs to the **deb build only**. The same binary may also run as an
AppImage, where the updater owns the question: at run time, an AppImage has the
`APPIMAGE` environment variable set, and a deb does not.

### 3. Publish the packages — and only then the number

```bash
LINUX_URL_BASE='https://<host>/<app>/releases' \
LINUX_UPLOAD_CMD='<the project's upload command; --help names the three variables it is given>' \
  bash ${CLAUDE_PLUGIN_ROOT}/skills/linux-direct-distribution/scripts/linux_publish.sh \
  upload linux/<version>/<App>-<version>-amd64.deb linux/<version>/<App>-<version>-arm64.deb
```

`upload` refuses when any of the files is already up, runs the project's command once
per file, then downloads each back and compares it byte for byte. **Uploading is
publishing: run it only on the owner's yes**, after they looked at the pictures
`linux-local-build` took. `check` does the first half and uploads nothing.

Then, in this order:

1. change the number in the app's version file, and commit it;
2. publish that file where the app reads it (`replace`, or the site's own deploy);
3. open the download page and confirm the links point at the new version.

An app that already has a publish script keeps it: call `linux_publish.sh` from it, or
check that it does the same three things — refuses to write over, reads back, and
leaves the number for last.

### 4. The AppImage: Tauri's updater — not tested

> Nothing in steps 4–6 has been run. Treat every line as a plan, record what happens
> in [LESSONS.md](LESSONS.md), and correct the step.

From Tauri's documentation (read 2026-12-28;
[references/appimage-updater.md](references/appimage-updater.md) has the detail):

1. **The key, once.** `npx tauri signer generate -w <file under $KEYS_ROOT>`. Back it
   up: an app shipped with a public key whose private half is lost can never be
   updated again, only reinstalled.
2. **The plugin.** `tauri-plugin-updater`, with `plugins.updater.pubkey` (the key's
   content, not a path) and `plugins.updater.endpoints` in
   `src-tauri/tauri.linux.conf.json` — start from
   [assets/tauri.linux.conf.json](assets/tauri.linux.conf.json) and fill the three
   placeholders. In that file, and not in `tauri.conf.json`, so the Mac and Windows
   builds keep the updater they have.
3. **The check runs only as an AppImage** (`APPIMAGE` is set), on the same rhythm as
   the deb's notice.
4. **Sign on the Mac, after the build:**
   `npx tauri signer sign -k <key file> <App>-<version>-<arch>.AppImage` writes
   `<file>.sig` beside it. The key does not go into the VM. The documented route is a
   build with `bundle.createUpdaterArtifacts` and the key in
   `TAURI_SIGNING_PRIVATE_KEY`; whether a signature made afterwards is accepted the
   same way is the first thing to confirm.

### 5. The AppImage's feed, and the order — not tested

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/linux-direct-distribution/scripts/make_latest_json.py \
  --version <version> --base-url https://<host>/<app>/releases/linux/<version> \
  --x86_64 release/linux/<version>/<App>-<version>-amd64.AppImage \
  --aarch64 release/linux/<version>/<App>-<version>-arm64.AppImage \
  --notes-file <hub>/<slug>/store/direct/release-notes/<version>/<locale>.txt \
  --out release/linux/latest.json
```

Then `linux_publish.sh upload` the AppImages, and `linux_publish.sh replace
linux/latest.json` **last**. The feed is the one file that is meant to change, which is
why it has a command of its own.

### 6. What an AppImage obliges you to — not tested, and not legal advice

`linux-local-build`'s licence check must have **passed** on the very AppImage being
published; this skill does not publish one without its `licenses.tsv` and
`sources.tsv`. A failed check — a GPL or AGPL library, a file nobody owns — is settled
there, by leaving the library out, not here.

For the LGPL libraries that remain
([references/appimage-licences.md](references/appimage-licences.md)):

- **The licence texts travel with the app:** in the app's own licence list, and inside
  the AppImage.
- **The source of the exact versions is available** — `sources.tsv` names each source
  package and version. Keep a copy beside the release, or state where it is offered.
- **The libraries stay separate files** that a user can replace. An AppImage is one
  file on the outside and a folder inside: do not link them statically or strip the
  folder's structure.

And one cost to say out loud: the browser engine is inside the file, so **every
security fix to WebKitGTK needs a new release of the app**. In a deb, the system
updates it.

#### The version on the website, when there is one

Run this once the packages and the version file are up. It compares the version each download link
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

### 7. Prove it — once per package, before calling it done

- **deb:** install version N on a Linux system, publish N+1, open the app: the notice
  appears once, and the page it opens offers N+1.
- **AppImage** (not tested): run N from a folder the user can write to, publish N+1,
  and let it update; the file is replaced and N+1 opens. Until this has passed once,
  report the AppImage as **built, not verified**.

### 8. Document it

Add the Linux half to the README's distribution section: where the packages live, the
version file and the feed, which key signs, and the publish order.

## Scripts & assets

- [scripts/linux_publish.sh](scripts/linux_publish.sh) — `check`, `upload`, `verify`,
  `replace`; `--help` lists every variable.
- [scripts/make_latest_json.py](scripts/make_latest_json.py) — the AppImage feed, from
  the signature files.
- [assets/tauri.linux.conf.json](assets/tauri.linux.conf.json) — the Linux-only
  config: targets, a licences folder in the AppImage, the updater's key and endpoint.

## References

- [references/deb-notice.md](references/deb-notice.md) — the version file, what the
  notice does and does not do, and why the number moves last.
- [references/appimage-updater.md](references/appimage-updater.md) — what Tauri's
  documentation says about the updater on Linux, and what it leaves open.
- [references/appimage-licences.md](references/appimage-licences.md) — the LGPL's three
  obligations in an AppImage, and how each is met.

## Report

When the packages are up, say this in the conversation, in the user's language:

- **Read** — the URLs agreed in step 1; the packages and `linux-local-build`'s report
  for each (the glibc floor, the pictures); for an AppImage, its licence lists.
- **Changed** — in the repo: the notice, the version file's number, the Linux config,
  the README. On this machine: signatures, `latest.json`. **On the server: each file
  that went up, in order, and that it read back identical** — or that nothing was
  uploaded and no installed copy can see the release.
- **Verified** — step 7, per package: passed from N to N+1 on a Linux system, or
  **built, not verified**. Say **not tested** for each AppImage step that had no
  earlier run.
- **Open** — a real x64 computer; the key's backup; the source copy for the packed
  libraries; the download page still to update.

## Boundaries

This skill **publishes and wires updates**. It does not build or test the packages
(`linux-local-build`), does not choose hosting or hold its credentials — the upload is
the project's own command — and does not write the download page's words (`page-copy`)
or the release notes (`store-metadata-writer`). The Mac's and the Windows feeds are
`macos-direct-distribution`'s and `windows-direct-distribution`'s, and stay separate
files. Flathub, the Snap Store, an rpm and an apt repository of your own are not
covered: each is possible later, with a packaging and an update path of its own. What
it says about licences is a list of obligations to check with a person who can judge
them.
