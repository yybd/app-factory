# What an AppImage's libraries oblige you to

**Not legal advice.** This is a working list of what the licences ask, so that nothing
is forgotten before a first AppImage goes out. One app has built everything below; none
has published it yet. A person who can judge
it should read the list `linux-local-build` writes.

## Why the AppImage and not the deb

A deb names WebKitGTK and GTK as dependencies. The user's system supplies them, and
whoever publishes the deb distributes only their own code. An AppImage carries those
libraries inside — in one app, files from 110 system packages and 38 source packages
under the LGPL or the MPL — so whoever
publishes it **distributes them**, and each one's licence applies to the publisher.

A studio that allows only permissive licences in its own code needs a written
exception for this: system libraries under the LGPL, with no change to their code, may
be packed in an AppImage. The app's own code and the packages it imports stay under the usual rule.

## What is never packed

**GPL and AGPL.** Packing a GPL library with a closed app is distributing a combined
work under terms the app does not meet. `appimage_licenses.py` fails on them, and the
answer is to leave the library out, not to approve it.

In the app this skill came from there was one: `libjbig`, needed only by `libtiff`,
which was needed only by the TIFF image loader. They are removed from the AppDir
before it is packed, with the ICNS loader, whose own file says GPL; the app starts
and shows a document, and gives up TIFF pictures. `linux-local-build` runs the
project's script that does it (`LINUX_APPIMAGE_PREPARE`).

Dictionaries and media codecs are the other usual ones: a spelling dictionary under
the AGPL, GStreamer's `ugly` plugins. Neither belongs in the file; the first can be
used when the user installed it in the system.

## The three things the LGPL asks

| | What it means here | How it is met |
|---|---|---|
| **The licence travels with the library** | the user receives the LGPL's text and a notice that the library is used | `linuxdeploy` puts each package's `copyright` file in `usr/share/doc/<package>/` inside the AppImage; a text file of the app's own beside them lists every package, version and licence |
| **The source of the exact version** | the user can get the source of the very version packed | one archive beside the release, `<App>-<version>-linux-sources.tar`: in the build root, with `deb-src` lines on and `dpkg-dev` installed, `apt-get source --download-only <source>=<version>` for every source package under the LGPL or the MPL. Check that as many `.dsc` files came down as lines were asked for. 213 MB in one app |
| **The library can be replaced** | the user can run the app with a changed version of the library | the libraries stay separate `.so` files in the AppImage's folder. An AppImage can be unpacked (`--appimage-extract`), a library swapped, and the folder run or packed again — say so in the licence list |

**The libraries are not byte-for-byte what the system ships.** `linuxdeploy` writes
into each where to find the others (`RUNPATH`), and replaces `/usr` paths inside
WebKitGTK with relative ones. No code changes, and the LGPL allows it when the change
is stated — so state it, in the text file inside the AppImage, with the address of the
source archive. A library whose code was patched adds an obligation to publish the
patch.

## Per release

- the licence check ran on **this** AppImage and passed; its two lists are kept with
  the release;
- the app's licence list was regenerated from `licenses.tsv`, not copied from the last
  release — the system's packages move with every security update;
- the source copy or offer matches `sources.tsv`;
- every package a person approved in `appimage-licenses.allow` still has the reason
  written beside it.

## The cost that is not a licence

The browser engine is inside the file. A security fix to WebKitGTK reaches a deb's
users through their system; it reaches an AppImage's users only in the app's next
release. Publishing an AppImage is a commitment to release when the engine does.
