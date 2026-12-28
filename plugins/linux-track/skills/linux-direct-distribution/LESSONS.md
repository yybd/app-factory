# linux-direct-distribution — what running it taught

**What belongs here, and what does not.** `SKILL.md` is the method: what to do, in what
order. This file is what was **learned by running it** — the facts that were discovered
rather than designed, each with the run that produced it.

**Adding one.** A dated line, what was expected, what happened, and what it costs to
forget. If it is a rule about how to do the work, it belongs in `SKILL.md` instead.

---

## The deb path

*From the app this skill came from, December 2026.* Two versions were published a day
apart with a script that does what `linux_publish.sh` does.

- **The number moves last.** The version file is changed only after the package is up;
  the app's site, which serves the file, is published after that. The order was
  designed, and it held: no copy was told about a version it could not download.
- **Ask past the cache.** A storage host with a cache in front answers for a file that
  was just replaced or is not there yet. The check and the read-back both add a
  changing query and a no-cache header.

`linux_publish.sh` itself is a generalisation of that script and **has not published a
release**: its `check` and `verify` were run against files that exist; `upload` and
`replace` were not.

## The AppImage path — to be filled by the first release

Nothing below has an answer yet. Write the date, what happened, and correct `SKILL.md`
steps 4–7.

- Is a signature made on the Mac with `tauri signer sign`, after the build, accepted by
  the updater — or must the build itself sign?
- Is `linux-aarch64` the key the ARM build asks the feed for?
- Does the updater replace the file, and what does the user see when the folder is not
  writable?
- Does the deb build stay away from the updater (`APPIMAGE` unset)?
- How was the source of the packed libraries offered, and how large is it?
- Which libraries were left out, and what stopped working?
