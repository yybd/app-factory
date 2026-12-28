# Staging — what the sync builds, and why `fastlane/` is not the source

Read with step 1 of the skill. Three things live here: the per-platform overrides of a
universal app, the screenshot fallback, and the rule that a hub's `fastlane/` is a build
directory that git should not track.

## Per-platform overrides and the screenshot fallback

**Per-platform field overrides (universal apps).** A universal app is ONE App
Store record with BOTH an iOS and a macOS version (same bundle id), so most
listing text is shared — but a few fields read better differently per platform
(classically the **promotional text**: the Mac listing announces "Now on iPhone
and iPad", while the iOS listing should cross-promote "Also on Mac — one
Universal Purchase"). Author the platform-specific value in the hub as
`<field>.<platform>.txt` next to the canonical `<field>.txt`, e.g.
`store/apple/metadata/en-US/promotional_text.ios.txt`. Then sync **once per
platform** and deliver that platform before syncing the next:
```bash
sync_from_hub.sh <slug> <ver> <repo> --platform osx   # canonical text (.ios.txt/.osx.txt resolved/ignored)
fastlane … platform:osx …                              # deliver macOS
sync_from_hub.sh <slug> <ver> <repo> --platform ios   # overlays *.ios.txt onto the shared fields
fastlane … platform:ios …                              # deliver iOS
```
`--platform ios` overlays every `<field>.ios.txt` onto `<field>.txt` (and ignores
`.osx.txt`), and vice versa. WITHOUT `--platform`, all `*.ios.txt`/`*.osx.txt`
are excluded and you get the clean canonical set. The override is just text in the
hub — promo text is editable on a live version without resubmission, so an
iOS-only promo can also be pushed standalone via the ASC API
(`appStoreVersionLocalizations` PATCH `promotionalText`) without re-running deliver.

Screenshots are **per-locale on the App Store** (Apple doesn't share them across
locales). A locale can have authored text but no media of its own — the sync then
**warns** it would ship no screenshots. `--screenshot-fallback <loc>` reuses that
locale's stills+video for any locale lacking its own (e.g. `en-GB` reusing the
English `en-US` capture).

## With a hub, `fastlane/` is a build directory

**With a hub, the repo's `fastlane/` is not the source of truth and must never be
treated as one.** It is the staged, flattened, platform-filtered view that `deliver` requires,
rebuilt from the hub on every run:

```
    hub  (source of truth, in git)        staged  (derived, NOT in git)      Apple
    <slug>/store/apple/metadata/   ──┐
    <slug>/store/apple/release-notes/ ├──▶  <app-repo>/fastlane/  ──▶  deliver
    <slug>/media/apple/<App>/<loc>/ ─┘        metadata/<loc>/            ASC API
                                              screenshots/<loc>/
```

The staging step is unavoidable — the hub stores media per app and locale
(`media/apple/<App>/<loc>/screenshots/`) while `deliver` needs one flat folder per
locale, release notes have to be materialized into each locale's
`release_notes.txt` from `release-notes/<version>/`, and the platform filter runs
by pixel size. But its output is a build artifact, exactly like `target/` or
`dist/`, and the same rules apply: don't edit it, don't author into it, don't
commit it.

It runs `rsync -a --delete`, so anything authored there by another tool is
destroyed on the next run without being reported. A tool that writes listing text
writes into the hub; a repo whose listing is authored locally has no hub entry,
and the two modes are exclusive. Captures belong in the canonical media tree, not
in `fastlane/screenshots*/`, which is only that tree flattened for `deliver`.

Content sitting in the repo that the hub does not have is **un-back-ported work,
not garbage**: it goes back through `store-metadata-writer` (and `appstore-media`
for captures) first. The sync enforces this before it deletes anything — a file
the hub cannot reproduce **stops** the run and names it, a field that exists in
both and differs is reported as a warning with the hub winning. Release notes are
checked against the **version being synced**: an earlier release's notes do not
make this release's reproducible. `--discard-repo-extras` deletes the repo-only
files anyway; use it when you have read what it names, not to get past the stop.

**`fastlane/` has a second writer.**
`play-store-deliver`'s sync stages the Play listing into `fastlane/metadata/android/`
— a subtree of ours, because that is the path `supply` reads by default, exactly as
`fastlane/metadata/` and `fastlane/screenshots/` are the paths `deliver` reads. This
sync owns the per-locale folders and the screenshots; it treats `metadata/android/`
as none of its business — protected from `--delete`, skipped by the guard above, not
counted as a locale, not fed to the copy gate. When that subtree is present the sync
says so by name, so its files are never mistaken for un-back-ported work. Shipping to
both stores in one session, in either order, is safe and needs no flag.

## Untrack it — and say so when it is still tracked

**Committing `fastlane/` is a defect, not a preference**, once the hub reproduces
it. It makes the repo a second copy of a listing the hub owns, and the copy is the
one that goes stale. Three failures seen in practice, all in one repo:

- Screenshot sets from an old release (`screenshots-ios/`, `screenshots-mac/`) left
  behind after the flat `screenshots/` layout replaced them, still committed,
  still showing a UI and a **pre-rename app name** two years out of date, read by
  nothing.
- A `--platform ios` sync — which correctly filters the Mac stills by pixel size —
  showing up in `git status` as *"the Mac screenshots were deleted"*. It takes a
  hub comparison to tell a scope filter from a real deletion.
- A `git diff` full of binary screenshot churn on every release, burying the one
  text change that mattered.

So the end state is: the files live on disk, the sync rewrites them, and git does
not track them.

```gitignore
# Staged App Store listing, rebuilt by app-store-deliver's sync_from_hub.sh.
# NOT the source of truth — that is the app's hub entry.
fastlane/
```

**The sync checks this itself and reports.** After a clean run — clean meaning the
hub reproduced every field, so nothing would be lost — it looks at whether the repo
still tracks `fastlane/` and prints the `git rm -r --cached` + `.gitignore` fix.
Offer it to the user; don't apply it silently, and never apply it while the run
reported missing fields or repo-only files. In standalone mode `fastlane/` **is** the
source of truth and must stay in git; the check runs only after a successful hub sync.

Two things go with it, when they apply: delete sibling `screenshots-*` folders the
sync does not write (nothing reads them), and leave `Fastfile` / `Appfile` /
`Deliverfile` tracked if they exist — those are real repo config, not staged
output, and a repo that has none is pure build directory.
