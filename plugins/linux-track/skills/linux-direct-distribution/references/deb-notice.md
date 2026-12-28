# The deb's update notice — the rules, and why

## Why the app does not replace itself

A deb's files belong to dpkg: it knows each file's package and checksum, and removes
them on uninstall. An app that downloaded a newer binary over its own would need root,
and would leave the database describing a version that is no longer there. So the app
only **says** a newer version exists. Installing it is the user's act, with the
system's own tool.

An apt repository of your own would let the system update the app like any other
package. It is a server to run and a signing key to keep, and is out of scope here.

## The version file

One number, kept in the app's repo and published where the app can reach it:

```json
{ "version": "1.4.0" }
```

- **It is not the app's own version.** The app's version is whatever was built; this
  file is what the app is told is *available*. Keeping them apart is what allows a
  build to exist for days before anyone is told about it.
- **It changes last.** Packages up → each read back and identical → the number changes
  → the file is published. In the other order, every running copy offers a version
  whose download link answers 404.
- **Its URL is compiled into every copy.** Put it somewhere that will not move — the
  app's own site rather than a storage bucket whose name may change.
- One file can serve several channels with more keys; one number is enough to start.

## What the notice does

- Asks **once a day**, and when the user picks "Check for updates" from the menu.
- Compares versions by their numbers, not as text (`1.10.0` is newer than `1.9.0`).
- When the file's version is newer: says so, and offers to **open the download page**
  in the browser. It downloads nothing.
- **Announces each version by itself once.** After that it stays silent until the user
  asks, or a newer one appears. A notice at every launch teaches people to dismiss it.
- **Sends nothing but the request**: no version, no system, no identifier in the URL
  or the headers beyond what any request carries. Then the privacy text stays one
  sentence — `privacy-scan` records the host and that nothing is sent.
- **Fails silently.** No network, a broken file, a server error: the app says nothing
  on its own, and says "could not check" only when the user asked.

## What to test

- a file with a newer version → one notice, and the page opens;
- the same file again → no second notice by itself; the menu item still answers;
- an older or equal version → nothing;
- no network, and a file that is not JSON → nothing by itself, a plain message on
  request;
- the request, read on the wire or in the server's log: nothing about the computer.
