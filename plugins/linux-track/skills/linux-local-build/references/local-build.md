# Building and checking Linux locally — the facts and their reasons

## Why an old system, and how old

A Linux binary records the newest version of each glibc function it uses, and a system
with an older glibc refuses to start it. Nothing at build time warns: the package
installs and the app does not open. So the package is built on **the oldest system it
should run on** that still has what Tauri 2 needs, WebKitGTK 4.1. Tauri's documentation
names Ubuntu 22.04 and Debian 12 as that floor (read 2026-12-28).

An x64 build made in Ubuntu 22.04 needed **glibc 2.34**. The script prints the number
for every build (`needs glibc:` in `report.txt`), read from the binary with
`objdump -T`. It is the one line that says which systems the package starts on.

## A root in a folder, not a second VM

The VM runs whatever Ubuntu is convenient. The old system is a **folder** in it,
`/srv/<release>-<arch>`, made once with `debootstrap` and entered with `chroot`:

| Step | Why |
|---|---|
| `debootstrap --foreign … --variant=minbase` | the first stage only unpacks, so it works for a foreign architecture |
| mount `/proc` into the root, then override `setup_proc` | Rosetta reads `/proc`; the second stage would unmount it in the middle and every x64 command after that dies |
| `chroot <root> /debootstrap/debootstrap --second-stage` | runs the packages' own scripts, in the root's architecture |
| `sources.list` with `-updates` and `-security` | WebKitGTK in the release pocket is years old |

A root is treated as whole when it has `apt-get` and no `debootstrap/` folder; a root
that is not whole is deleted and made again, after checking that nothing of the VM is
mounted inside it. `rm -rf --one-file-system` is the second guard against deleting
through a mount.

Inside the root the script installs, once: the compiler, `pkg-config`,
`libwebkit2gtk-4.1-dev`, `libgtk-3-dev`, `xvfb`, `dbus-x11`, ImageMagick, `python3`;
Node from nodejs.org at the Mac's version; Rust through rustup; and the Tauri CLI at the
version the project has in `node_modules`. The package list is hashed into a marker
file, so adding `LINUX_APT` installs the difference on the next run. Sources and the
cargo target folder live under `/work/<app>` in the root, per app, so two apps do not
rebuild each other.

**The web layer is built on the Mac** and sent built. It is the same on every platform,
and the root then needs neither the project's package manager nor its `node_modules`.
The build passes `--config '{"build":{"beforeBuildCommand":""}}'` so Tauri does not try.

## x64 through Rosetta

On Apple Silicon the VM is ARM. With Rosetta for Linux on
(`prlctl set "<vm>" --rosetta-linux on`), the kernel runs x86-64 programs through it,
and an amd64 root works like a native one, slower. Two limits:

- The build and the check both run under Rosetta. **No x64 processor has run the
  package.** One run on an ordinary PC before a first release.
- Rosetta needs `/proc` (above). An amd64 build that stops immediately, with an error
  naming `/proc/self/exe` or `rosetta`, is this.

Tauri's documentation offers cross-compiling a deb for ARM from x64. This goes the
other way round and compiles nothing across: each root builds for itself.

## The VM falls asleep

A Parallels VM that nobody looks at is paused — the setting is per VM, and it happens
in the middle of an `apt-get` or a compile, which then simply stops. The script starts
a loop beside itself that calls `prlctl resume` every three seconds and ends when the
script does. Without it a build that takes ten minutes takes until someone notices.

## `prlctl exec` and quotes

`prlctl exec <vm> <command> <arguments>` joins its arguments into one line and gives it
to a shell in the VM. Quotes do not survive: `prlctl exec vm sh -c 'for d in …; do …'`
arrives as a syntax error. So anything longer than a plain command is written to a file
in the hand-over folder and run as `bash <file>`. Commands run as **root**, and may
start with umask 077 — the inside script sets `umask 022`, because what it packs is for
every user.

## The hand-over folder

The VM sees the Mac's home at `/media/psf/Home` when "Share Mac" is on for the home
folder. The script makes a temporary folder under `~/Library/Caches`, puts the two
archives and the scripts there, and reads the packages back from it. The archive is
made with `COPYFILE_DISABLE=1` and `--no-xattrs`, or every file arrives with a `._`
twin. Only what git knows — tracked, or untracked and not ignored — is sent.

## Why the check runs as an ordinary user

The build runs as root, and root reads everything. A package whose file was written
with mode 600 installs, and opens for root. So the check is
`su nobody -c 'xvfb-run … dbus-run-session …'`: a user with no rights, a home folder
made for the run, a virtual screen, a session bus. The app is started with a document
(`LINUX_OPEN`), left for `LINUX_WAIT` seconds, photographed with ImageMagick's
`import`, and must still be alive. Then the package is removed, so the next build
installs onto a clean root.

## What the check cannot show

- **A real x64 computer** — above.
- **A real desktop.** Xvfb draws in software. In one app, a few frames out of several
  hundred showed patches of wrong colour on the virtual screen and none on the VM's own
  desktop; the cause is not known. Judge a strange picture on a real screen before
  calling it a bug.
- **A printer, a file dialog, drag and drop, the system's fonts** — whatever needs a
  person or a device.
- **Another distribution.** The floor is glibc; Fedora or Arch above it were not tried.

## AppImage — how it is made here

Run on one app, 2026-12-28. What is from Tauri's documentation alone says so.

- The bundler downloads `linuxdeploy` and its plugins at build time, and they are
  AppImages. A build root has no FUSE, so the script exports
  `APPIMAGE_EXTRACT_AND_RUN=1`.
- It needs, beyond the deb's packages: `wget xdg-utils librsvg2-dev patchelf
  desktop-file-utils`, and `squashfs-tools` to pack the file again.
- `linuxdeploy` "does not support cross-compiling ARM AppImages": ARM is built on ARM.
- **`linuxdeploy` changes the libraries it copies.** It writes into each where to look
  for the others (`RUNPATH`, relative to the library's own folder), and in WebKitGTK the paths that begin with
  `/usr` are replaced with relative ones. No code changes — but "unmodified" is no
  longer exactly true, and the LGPL asks that a change be stated. One app states it in
  a text file inside the AppImage.
- **Packing again.** An AppImage is an ELF file that runs, with a squashfs of the
  folder after it. The ELF part ends at `e_shoff + e_shentsize × e_shnum` (bytes 40,
  58 and 60 of the header). The script keeps that part of Tauri's file, compresses the
  prepared folder (`mksquashfs -root-owned -comp zstd`) and joins the two.
- **Taking a library out** is done in the folder before it is packed again. For
  `libjbig`: remove `libjbig*`, `libtiff*` and the TIFF and ICNS image loaders, their
  folders under `usr/share/doc`, and their paragraphs in
  `usr/lib/gdk-pixbuf-2.0/*/loaders.cache`; then confirm that no remaining `.so` names
  them as needed (`objdump -p`). The app opened and showed a document afterwards; TIFF
  pictures are what it gave up.
- **The bare root.** `/srv/bare-<arch>` is a Debian made with debootstrap, with a
  virtual screen and the few libraries an AppImage leaves to the desktop by design:
  `libgl1 libegl1 libgles2 libgbm1 libharfbuzz0b libfribidi0 libx11-xcb1
  libwayland-client0 libstdc++6 libgpg-error0 libgmp10 libfontconfig1 libcom-err2`.
  The script refuses a bare root that has WebKit or GTK installed.
- **"By its own WebKit"** is read from `/proc/<pid>/maps` of the running app: the
  `libwebkit2gtk` it mapped must be under the folder the AppImage unpacked itself to.
- **Rosetta and the AppImage mark.** Bytes 8–10 of an AppImage are `AI\x02`. Rosetta
  refuses such a file, so the x64 copy that is opened has them zeroed. On a real x64
  computer the file runs as it is.
- `bundle.linux.appimage.bundleMediaFramework` adds GStreamer for audio and video, and
  the documentation warns that its `ugly` plugins are hard to distribute. Leave it off
  unless the app plays media, and run the licence check when it is on.
- `bundle.linux.appimage.files` adds files; destinations must begin with `/usr/`. It is
  the documented place for a licences folder inside the AppImage.
- The engine sits inside the file. Every security fix to WebKitGTK then needs a new
  release of the app; with a deb, the system updates it.
- On Ubuntu 22.04 the bundler collected files from about 110 system packages; the
  packed file was 83 MB, and 78 MB after `libjbig` and `libtiff` were taken out.

## The licence check, and its limits

`appimage_licenses.py` maps each packed binary to a package by **file name**, through
the lists dpkg keeps (`/var/lib/dpkg/info/*.list`), trying the name with its version
numbers stripped one at a time. `linuxdeploy` rewrites the libraries it copies, so they
cannot be matched by content. Then it reads `/usr/share/doc/<package>/copyright`:

- **A machine-readable file** (`Format: …copyright-format…`): the `License:` of every
  `Files:` stanza, leaving out stanzas that cover only the packaging and the build
  system (`debian/*`, `configure`, `m4/*`, tests, documentation), which are very often
  GPL and are not what is packed. `A or B` counts as its freest part, `A and B` as its
  strictest; the GPL "with … exception" is sent to a person. **Forbidden** only when
  every remaining stanza is GPL or AGPL. A file that declares the GPL for some files
  and something freer for others is sent to a person: one copyright file covers the
  whole source package, and nothing in it says which stanza the packed library was
  built from (`util-linux` is GPL, its `libblkid` is LGPL, and they share a file).
- **A free-form file**: recognised by its words. The GPL named alone fails; the GPL
  named beside the LGPL, an exception or a permissive text is sent to a person, because
  only reading says which part is which.

What it does not do: judge the data files packed beside the binaries (it counts them
and says so); know a library built from source rather than installed from a package
(it reports it as unowned); or decide whether an obligation is met. The LGPL's are in
`linux-direct-distribution`.
