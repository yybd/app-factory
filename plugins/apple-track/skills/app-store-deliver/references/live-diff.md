# The live diff — what each line of `pull_and_diff.rb` means

Read with step 1a of the skill. The guard prints one class per difference; this is what
each class means and what to do before delivering.

- `hub adds` — the store field is empty (e.g. `whatsNew` on a first version).
  Safe: delivering only adds content.
- `CONFLICT` — both sides have content and they disagree. **Stop.** The store is
  often *ahead*. Show the user each conflict, and **back-port whatever they want
  to keep INTO the hub** (`store-metadata-writer` owns the authoring) before
  delivering. Do not overwrite website edits just because the hub is "the SoT".
- `ORPHAN` — an asset is on the store and **not in the hub**. This is the
  dangerous one, and it is easy to read as harmless. The deliver below runs
  `overwrite_screenshots: true` and `overwrite_preview_videos: true`, so a run
  **deletes that asset from the live listing** — the hub does not merely fail to
  add it, it replaces the set. Back-port it (`appstore-media` owns capture) before
  delivering, or accept the deletion deliberately. Play's counterpart is
  `MISSING IN HUB`, same meaning, different word.
- `STALE` — the same asset exists on both sides at different byte sizes. **Rule
  this out before believing it: Apple re-encodes every PNG it serves, so a set
  that is pixel-perfect still reports STALE on every file.** On one release it
  fired on 18 files and all 18 were false — every live asset was identical.
  Only once re-encoding is excluded does it mean what it says: a recapture that
  never reached the store, or the store still serving the old file. The check that
  actually decides is a PIXEL comparison — download each live asset through
  `appScreenshots.imageAsset.templateUrl` (substituting `{w}` `{h}` `{f}`) and
  compare `sha1(Image.open(f).convert('RGB').tobytes())` against the hub file.
  Byte size matches nothing. Play's `pull_and_diff.sh` hashes content and has no
  such problem.
  A quicker decider than pixels: every live screenshot and preview carries
  `sourceFileChecksum`, the MD5 of the file as uploaded — compare it with the hub
  file's MD5. The guard matches a locale's own file first, since per-locale sets reuse
  names (01.png in every locale), and refuses more than one `<App>` folder, as
  `sync_from_hub.sh` does — after a rename, move the old folder to `media/archive/`.
- `URL BAD` — a support, marketing or privacy URL from the hub failed the live check:
  not 200, redirected off its host, no element for its `#fragment`, or the page never
  mentions the app's current name (the listing name before its first ` – `). The URLs
  are also compared store-vs-hub like any field, because a new version record copies
  them from the previous one and a changed page would otherwise never reach the
  store. **This runs on every update** — pages move and get renamed between releases.
  Fix the hub (`store-metadata-writer`) or the page, then run again.
