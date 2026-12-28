# What an AppImage's libraries oblige you to

**Not legal advice, and not tested.** This is a working list of what the licences ask,
so that nothing is forgotten before a first AppImage goes out. A person who can judge
it should read the list `linux-local-build` writes.

## Why the AppImage and not the deb

A deb names WebKitGTK and GTK as dependencies. The user's system supplies them, and
whoever publishes the deb distributes only their own code. An AppImage carries those
libraries inside — in one count, files from about 100 system packages — so whoever
publishes it **distributes them**, and each one's licence applies to the publisher.

A studio that allows only permissive licences in its own code needs a written
exception for this: system libraries under the LGPL, unmodified, may be packed in an
AppImage. The app's own code and the packages it imports stay under the usual rule.

## What is never packed

**GPL and AGPL.** Packing a GPL library with a closed app is distributing a combined
work under terms the app does not meet. `appimage_licenses.py` fails on them, and the
answer is to leave the library out, not to approve it.

In the count that produced this skill there was one: `libjbig`, needed only by
`libtiff`, which was needed only by the TIFF image loader. The proposal — **not
tried** — is to remove the three from the AppDir before it is packed, and to check
that the app still starts and still shows every image format it claims.

Dictionaries and media codecs are the other usual ones: a spelling dictionary under
the AGPL, GStreamer's `ugly` plugins. Neither belongs in the file; the first can be
used when the user installed it in the system.

## The three things the LGPL asks

| | What it means here | How it is met |
|---|---|---|
| **The licence travels with the library** | the user receives the LGPL's text and a notice that the library is used | each packed package's licence in the app's own licence list, and a folder of the texts inside the AppImage (`bundle.linux.appimage.files`, under `/usr/share/doc/<app>/`) |
| **The source of the exact version** | the user can get the source of the very version packed | `sources.tsv` names every source package and version. Either keep a copy beside the release (in the build root: `apt-get source <package>=<version>`, with `deb-src` lines on) or state in writing where it is offered, and keep that true for as long as the release is offered |
| **The library can be replaced** | the user can run the app with a changed version of the library | the libraries stay separate `.so` files in the AppImage's folder. An AppImage can be unpacked (`--appimage-extract`), a library swapped, and the folder run or packed again — say so in the licence list |

Unmodified is assumed throughout. A library patched before packing adds an obligation
to publish the patch.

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
