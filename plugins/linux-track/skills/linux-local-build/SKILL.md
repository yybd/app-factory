---
name: linux-local-build
description: >-
  Build a Tauri app's Linux packages on a Mac and check them in a local VM, with no
  GitHub Actions and no Linux PC: a deb, and an AppImage, for x64 and ARM, built inside
  an Ubuntu 22.04 root so they run on older systems, then installed, opened as an
  ordinary user, photographed and removed, in a Parallels VM through prlctl. For an
  AppImage it also lists what was packed and fails on a GPL or AGPL library. Use when
  the user wants a Linux build without CI, asks for a deb or an AppImage, to test on
  Linux from the Mac, or what an AppImage packs and under which licence, or says
  "לבנות ללינוקס מהמק", "חבילת deb", "לבנות AppImage", "בדיקת רישיונות ל־AppImage". It
  does NOT publish, sign updates or wire the updater (linux-direct-distribution), does
  not build rpm, Flatpak or Snap, and is not a legal review.
---

# Build and check a Linux app locally, from a Mac

A Tauri app's Linux packages have to be built **on Linux, and on an old one**: a binary
built on this year's Ubuntu asks for this year's glibc and does not start on last
year's. The usual answer is a runner in GitHub Actions. This skill is the other one: a
Linux VM on the Mac holds an **Ubuntu 22.04 root in a folder**, the package is built
inside it, and the same root installs and opens it — all from one script.

Five things carry the weight, each with its reasons in
[references/local-build.md](references/local-build.md):

1. **The build root is older than the VM.** The VM can be the newest Ubuntu; the
   packages come from a 22.04 made with `debootstrap` and kept in `/srv`. The script
   prints the glibc the binary needs, so the floor is a number and not a hope.
2. **x64 is built through Rosetta, on an ARM VM.** It works, and it has **not** been
   checked on a real x64 computer.
3. **The VM falls asleep when nobody touches it** — in the middle of a step. The script
   wakes it every few seconds for as long as it runs.
4. **The check opens the app as an ordinary user**, not as root: a packed file that only
   root can read shows there and nowhere else.
5. **An AppImage makes you the distributor of every library in it.** So its build ends
   with a list of what was packed and a check that fails on the GPL and the AGPL.

**What has been run, and what has not.** The deb path — both architectures, install,
open, screenshot, remove — is run. The AppImage path is run on one app: built, a GPL
library taken out, packed again, its licences listed, and opened in a Debian that has
no WebKit. **Not run:** an AppImage on a real desktop, on a real x64 computer, or
through Tauri's updater. [LESSONS.md](LESSONS.md) has each run and its date.

## Prerequisites

- **Tools:** a Tauri 2 app whose web layer builds on the Mac; Node and the project's
  packages installed (`@tauri-apps/cli` in `node_modules`), `git`, `python3`. Parallels
  Desktop (`prlctl`) with a **Linux VM on ARM**, the Mac's home folder shared with it,
  and Rosetta for Linux turned on for x64 packages
  (`prlctl set "<vm>" --rosetta-linux on`). Inside the VM the script installs what it
  needs itself: `debootstrap` once, and in the build root the compiler, WebKitGTK's and
  GTK's development packages, Node, Rust, `xvfb` and ImageMagick. About 5 GB of the VM's
  disk per architecture.
- **Credentials:** none. Nothing is signed here.
- **Hub (`$APP_HUB`):** not used.
- **Other tracks:** none. In this track, `linux-direct-distribution` publishes what
  this skill built.

## Workflow

### 1. First: does the repo already have a script?

Look for a `*linux*.sh` beside the app's other build scripts. If one exists, **run it**:
it already knows which folders of the repo the build needs and which document to open.
If not, use [scripts/linux_local.sh](scripts/linux_local.sh) from the app's directory —
or **offer to copy it into the repo**, with `linux_inside.sh` and
`appimage_licenses.py` beside it, so a person can build without opening a session.

```bash
bash ${CLAUDE_PLUGIN_ROOT}/skills/linux-local-build/scripts/linux_local.sh --help
```

It reads the version and `productName` from `src-tauri/tauri.conf.json` and the CLI's
version from `node_modules`; the VM's name, what to send, the document to open and
where the packages land are variables (`LINUX_VM`, `LINUX_SRC`, `LINUX_OPEN`,
`LINUX_OUT` …, all in `--help`).

### 2. Tell Tauri what a Linux build is

A `src-tauri/tauri.linux.conf.json` is merged into `tauri.conf.json` on Linux only, and
is also how the factory knows the app ships there:

```json
{ "bundle": { "targets": ["deb"], "linux": { "deb": { "section": "utils" } } } }
```

File associations (`bundle.fileAssociations`, with a `mimeType` each) go here when they
differ from the Mac's. The deb declares `libwebkit2gtk-4.1-0` and `libgtk-3-0` by
itself; anything else the app loads at run time is named under `bundle.linux.deb`.

### 3. Ask the VM what it sees — before building

```bash
LINUX_VM="<vm>" linux_local.sh check
```

It starts the VM if it is off and prints the system, whether the Mac's home is visible
(`/media/psf/Home` by default), whether Rosetta is registered, the build roots that
exist and the free disk. **A VM that was off is left running**: say so, and stop it
afterwards if that is how it was found (`prlctl stop "<vm>"`).

### 4. Build

```bash
LINUX_VM="<vm>" LINUX_OPEN=<a document in the repo> linux_local.sh build all   # or amd64 / arm64
```

Per architecture it: sends the sources git knows and the built web layer; makes the
build root if it is missing (**the first run downloads an Ubuntu, a compiler, Node and
Rust: allow twenty minutes and say so before starting**); runs
`tauri build --bundles deb`; prints the package's `Depends` and the glibc the binary
needs; installs the deb, opens the app on a virtual screen as the user `nobody`, takes
a picture after `LINUX_WAIT` seconds, checks the process is still alive, and removes
the package. A build that does not open **fails**.

The packages and one picture per architecture land in `release/linux/<version>/` under
the app (or `LINUX_OUT`), with a `report.txt` each. Nothing is uploaded.

- **A monorepo** sends only what `LINUX_SRC` names, relative to the repo's root. A
  build that cannot find a sibling package is this list, not the VM.
- **A switch that only test builds carry** (a self-test environment variable, say): name
  its string in `LINUX_FORBID`, and a binary that still holds it fails the build.
- **A build that stops at once on amd64** with an error about `/proc`: Rosetta is not
  registered. `check` says so.
- **One build per root at a time.** The script refuses a root another build is running
  in. A build that dies in the middle with `rosetta error: Unable to open
  /proc/self/exe` had its `/proc` unmounted by another script that finished in the same
  root.

### 5. Look at the pictures

Open each `<arch>.png`. The script proved that the process lived; only the picture
shows a blank window, a missing font or text in the wrong direction. A virtual screen
draws in software: a patch of wrong colour that appears in one frame and not on a real
desktop is the screen, not the app
([details](references/local-build.md#what-the-check-cannot-show)).

### 6. What the app meets on Linux

The window is drawn by WebKitGTK, not by the engine the Mac or Windows build uses.
Three things were found the hard way in one app, and
[references/webkitgtk.md](references/webkitgtk.md) has each with its fix:

- **Letters rounded to whole pixels** (hinting) move text: lines measured elsewhere
  were off by up to 26px. An app that lays text out itself turns hinting off for its
  own process.
- **Printing** is GTK's dialog; a PDF the app made can be handed to the printer as is.
- **Spelling** is Enchant, when the computer has it, over the dictionaries the user
  installed. Load it only when asked, so a computer without it gets everything else.

### 7. AppImage

```bash
LINUX_BUNDLES=deb,appimage linux_local.sh build arm64
LINUX_BUNDLES=deb,appimage LINUX_APPIMAGE_PREPARE=scripts/<prepare> linux_local.sh build
```

An AppImage packs every library the app needs: one app's deb is 10 MB and its AppImage
about 80 MB. What the script does, in order:

1. **Tauri builds it** in the build root, with `APPIMAGE_EXTRACT_AND_RUN=1` — the
   bundler's tools are AppImages themselves and a build root has no FUSE. An ARM
   AppImage is built only on ARM (`linuxdeploy` does not cross-compile), which the ARM
   VM already is.
2. **The project's own script takes out what may not be given**
   (`LINUX_APPIMAGE_PREPARE`, run as `<script> <AppDir>`). It is the project's because
   what to remove is a decision about one app: which image formats it shows, which
   libraries it can do without. Removing a library is three things — the file, every
   file that needs it, and its line in whatever cache names it (`loaders.cache` for an
   image loader). [assets/appimage_prepare.sh](assets/appimage_prepare.sh) is one that
   was run; copy it into the project and change its list.
3. **The licence check runs on what is left** — step 8. It fails the build after
   writing its lists.
4. **The file is packed again** when a prepare script ran: the part that runs an
   AppImage is kept from the file Tauri made, and the folder is compressed after it.
   **Tauri's `.sig` is of the file Tauri made, not of this one** — the report says so,
   and an app that uses the updater signs the new file
   (`linux-direct-distribution`).
5. **It is opened where nothing helps it**: a second root, `/srv/bare-<arch>`, a
   Debian (`LINUX_BARE`, default 13) with no WebKit and no GTK, as an ordinary user.
   The check passes only when the WebKit the running app loaded is the one inside the
   file. Opening it in the build root proves nothing: WebKit is installed there.
6. **x64:** Rosetta does not run a file with the AppImage mark in its head, so the
   copy that is opened has those three bytes cleared. The file that ships is not
   touched.

**Look at `<arch>.appimage.png`** as you looked at the deb's picture.

### 8. What was packed, and under what licence

A deb leaves WebKitGTK and its libraries to the system. An AppImage carries them, and
whoever publishes it distributes them. In one count, on Ubuntu 22.04 for x64, Tauri's
bundler collected files from about 100 system packages, 259 MB before compression —
most under the LGPL or something more permissive, and one under the GPL.

[scripts/appimage_licenses.py](scripts/appimage_licenses.py) runs inside the build
root. For every binary file packed it finds the system package it came from, with its
exact version, and reads what that package's copyright file declares:

```bash
linux_local.sh licenses arm64 release/linux/<version>/<App>-<version>-arm64.AppImage
linux_local.sh licenses arm64 --ldd /usr/bin/<binary>     # a preview, with the deb installed in the root
```

It **exits 1** on a package whose copyright file declares the GPL or the AGPL and
nothing freer, on a packed binary no package owns, and on a package it could not
settle — until a person reads that file and adds the package to
`src-tauri/appimage-licenses.allow` (`package: why`), which is committed. The allow
list settles an unclear verdict only; a GPL library is answered by leaving it out.

**Expect a long first list.** A copyright file covers a whole source package — its
tools and tests as well as the library — so most packages that mention the GPL
anywhere cannot be settled by machine. On one app's AppImage, 170 binary files from
110 packages: 93 files settled, 44 packages for a person, and one forbidden
(`libjbig`) until the prepare script took it out.
Reading them once and keeping the answers in the allow list is the work; after that
only a package that is new or changed fails. It writes `licenses.tsv` (every file) and
`sources.tsv` (each source package at its exact version), which
`linux-direct-distribution` needs for the notices and the source offer.

**It is not a legal review.** It reads copyright files by machine; a file it misreads
comes out wrong, and the list is what a person checks. Both the `--ldd` preview and the run on a packed AppImage have been made on a real
Ubuntu 22.04 root. The preview misses what is loaded at run time and not linked, which
is where the image loaders, and `libjbig` behind them, come in: only the run on the
AppImage found it.

**Leaving a library out — proposed, not tried.** In that count `libjbig` (GPL) was
needed only by `libtiff`, and `libtiff` only by the TIFF image loader. The proposal is
to remove the three from the AppDir before it is packed. Nobody has done it: whether
the bundler lets a file be dropped, and whether the app then starts, is the first
thing to learn.

### 9. Report what the VM could not show

- **A real x64 computer.** Rosetta ran the build and the check; no x64 processor did.
- **A real desktop, a real printer.** The check runs on a virtual screen.
- **Other distributions.** The floor is the glibc number in `report.txt`; a system
  below it does not start the app, and a system above it was not tried.

## Without Parallels

The build root does not care what runs the VM: UTM, a cloud machine or a Linux PC all
do. What is lost is `prlctl`. Copy `linux_inside.sh`, `appimage_licenses.py`, the
settings file and the two archives the host script makes (it leaves them in
`LINUX_STAGE`) into the Linux system by hand, and run
`linux_inside.sh <arch> <that folder>` there as root. Not tested outside Parallels.

## Scripts

- [scripts/linux_local.sh](scripts/linux_local.sh) — on the Mac: `check`, `build`,
  `licenses`; `--help` lists every variable.
- [scripts/linux_inside.sh](scripts/linux_inside.sh) — inside the VM, as root: the
  build root, the build, and the install-open-remove check.
- [scripts/appimage_licenses.py](scripts/appimage_licenses.py) — the licence list of
  what is packed; standard library only.

## References

- [references/local-build.md](references/local-build.md) — why an old root and how it
  is made, Rosetta and `/proc`, the VM's sleep, `prlctl exec` and quotes, why the check
  runs as an ordinary user, and what it cannot show.
- [references/webkitgtk.md](references/webkitgtk.md) — hinting, printing through GTK,
  spelling through Enchant.

## Report

When the build and the checks are done, say this in the conversation, in the user's
language:

- **Read** — which script ran (the repo's, or `linux_local.sh`), the version and
  `productName` it picked up, the variables set, and what `check` showed.
- **Changed** — built: each package, by architecture and path, and the glibc each
  needs. In the repo: `tauri.linux.conf.json`, a copied script, an allow list. In the
  VM: a build root made or reused and its size, and whether the VM was left running or
  stopped again. Nothing was signed, uploaded or published.
- **Verified** — per architecture: installed, opened as an ordinary user, the picture
  looked at. For an AppImage: whether it opened, and the licence check's result with
  its counts. Say **not tested** for each AppImage step that had no earlier run.
- **Open** — the three things of step 9; packages waiting in the allow list for a
  person to read; a library to leave out.

## Boundaries

This skill **builds and checks**. It does not publish, write the version file, sign an
update or wire the updater (`linux-direct-distribution`), does not build the Mac or
Windows version, and does not set up GitHub Actions — it is the way around them. rpm,
Flatpak (Flathub) and Snap are not built here; they are possible later, each with a
packaging and a store of its own. Its licence check is a list for a person, not legal
advice.
