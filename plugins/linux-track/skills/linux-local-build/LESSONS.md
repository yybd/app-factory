# linux-local-build — what running it taught

**What belongs here, and what does not.** `SKILL.md` is the method: what to do, in what
order. This file is what was **learned by running it** — the facts that were discovered
rather than designed, each with the run that produced it.

**Adding one.** A dated line, what was expected, what happened, and what it costs to
forget. If it is a rule about how to do the work, it belongs in `SKILL.md` instead.

---

## The deb path

*2026-12-28, the run that produced this skill.* The scripts were generalised from one
app's working pair and run once on that app, both architectures, on an ARM VM.

- **`prlctl exec` does not keep quotes.** A `sh -c '…'` with a loop in it arrived in the
  VM as a syntax error, and a simpler one ran and printed nothing. Everything longer
  than a plain command now goes in as a file. Forgetting it costs a check that reports
  "Rosetta: not registered" on a VM where it is on.
- **A build root made by another script is reused.** The root is recognised by what is
  in it (`apt-get`, no `debootstrap/` folder), not by a marker file this script wrote —
  a marker would have deleted and rebuilt a working 4 GB root.

- **Two builds in one root: the second to finish takes `/proc` from the first.** An
  x64 link died with `rosetta error: Unable to open /proc/self/exe`, twelve minutes in.
  Another script had started in the same root after this one, finished first, and
  unmounted everything on its way out. This script refuses a root that is in use and
  unmounts only what it mounted, but it cannot stop a script that does neither. One
  build per root at a time; if the roots are shared with a project's own script, do
  not run both.
- **Both architectures passed** after that: built, installed, opened with a document as
  the user `nobody`, photographed, removed. x64 needed glibc 2.34, as the original
  script reported; a cold x64 compile took 13 minutes under Rosetta, ARM 5.

## The licence check, on a real system

*2026-12-28, `--ldd` on one app's binary in an Ubuntu 22.04 ARM root.*

- **A package-level verdict of "forbidden" was wrong 31 times out of 31.** The first
  version failed any package whose copyright file had a GPL stanza. On a real root
  that named WebKitGTK, pango, systemd's libraries and `libblkid` — each a library
  under the LGPL or freer, in a source package that also holds GPL tools or tests.
  Now only a file that declares nothing but the GPL is forbidden; the rest go to a
  person. Forgetting it costs a check nobody believes, and then nobody runs.
- **Free-form files wrap their sentences.** "Permission to use, copy, modify" split
  across two lines matched nothing, and six X11 libraries came out as "no licence
  recognised". The text is now read with its whitespace collapsed.
- **The numbers:** 131 libraries, 114 packages, 87 source packages; 80 files settled by
  machine, 51 files in 39 packages for a person, none forbidden. `libjbig` is not in
  this list: it is loaded at run time by an image loader, which only the AppImage's
  own contents show.
- **`dpkg-deb -c` lists paths without a leading `./`** in a deb Tauri made
  (`usr/bin/<name>`), and a pipe ending in `head -1` failed the whole build silently
  under `pipefail`. Both were found by the build stopping after a successful compile
  with nothing printed.
- **A build root is shared state.** This script found two roots another script had
  made and reused them — and replaced the Node in them with the Mac's version, which
  the other script then ran with. Set `LINUX_NODE` to the version the root already has
  when the root is not this script's alone.

## The AppImage path — to be filled by the first run

Nothing below has an answer yet. Each is a question the first complete AppImage
settles; write the date, what happened, and correct `SKILL.md` step 7 or 8.

- Does `tauri build --bundles appimage` finish inside the build root with
  `APPIMAGE_EXTRACT_AND_RUN=1`, and which apt packages did it turn out to need?
- Does `linuxdeploy` run under Rosetta for the x64 AppImage?
- How large is the file, and how many packages does the licence list name?
- Does the AppImage open as an ordinary user on the virtual screen?
- Which packages came out as *review*, and what did a person decide for each?
- Can `libjbig`, `libtiff` and the TIFF image loader be left out, how, and does the
  app still start?
- Does the packed Enchant find the system's dictionaries?
