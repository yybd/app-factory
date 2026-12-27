---
name: microsoft-store-media
description: >-
  Produce and check the images a Microsoft Store listing shows — desktop screenshots in
  every listing language, the 300x300 app tile, and the optional 16:9 hero art — by
  capturing them from the Windows app running in the build VM and fitting them to the
  Store's rules. Use whenever the user wants screenshots or graphics for the Microsoft
  Store, a picture the store listing asks for, an image resized or fixed for Partner
  Center, or Partner Center refuses an image ("צילומי מסך לחנות של מיקרוסופט", "תמונות
  ל-Microsoft Store"). It writes into the hub's media tree that microsoft-store-ship
  uploads from. The counterparts are appstore-media and play-store-media. It captures
  and conforms images; it does NOT upload them (microsoft-store-ship does) and does NOT
  write the captions (store-metadata-writer does).
---

# Microsoft Store Media — capture and conform

> **Conversational language:** talk to the user — questions, summaries, reports — in the `conversational language` set in the hub `DATA.md` (`$APP_HUB/DATA.md`); fall back to the language the user writes in if it is unset. This sets the *conversation* language only — the media itself follows the listing's languages.

The Microsoft Store asks for little and checks less: one screenshot is enough to submit.
A listing with one screenshot looks unfinished beside its neighbours, so the work here is
to make a full set, in every language the listing has, from the app as it really runs.

## Prerequisites

- **Tools:** the Windows VM that `windows-local-build` (this track) sets up, with
  `prlctl` on the Mac to reach it; ImageMagick's `magick` (`brew install imagemagick`)
  to conform and verify.
- **Credentials:** none.
- **Hub (`$APP_HUB`):** optional — with one, files land in
  `$APP_HUB/<slug>/media/microsoft/`, which `microsoft-store-ship` reads; without one, in
  a `store-media/microsoft/` folder at the root of the app's repo, in the same shape.
- **Other tracks:** `store-metadata-writer` (shared-track) writes the caption of each
  screenshot and names, in its brief, the pictures the listing needs (*Media needed*);
  `page-copy` (writing-track) does the same for the app's page.

## What a listing takes

Read on Microsoft's page for packaged apps on 2026-12-27 (the link is under Sources). The
form in Partner Center is the authority; confirm there before a first submission.

| Asset | Rule | Required |
|---|---|---|
| **Desktop screenshots** | PNG, landscape or portrait, **1366 × 768 or larger**, up to 3840 × 2160, at most 50 MB each; up to **10** | one, for any device family. Microsoft suggests at least four |
| **Caption** of a screenshot | text, up to 200 characters — a field of the listing, not part of the image | no |
| **1:1 app tile icon** | PNG, exactly **300 × 300** | no; without it the Store uses the icon in the package |
| **16:9 super hero art** | PNG, exactly 1920 × 1080 or 3840 × 2160, **no text and no title**, key content in the centre and out of the bottom third | no; used at the top of the listing and in promotional layouts |
| **2:3 poster art, 1:1 box art** | games only | no |
| **Trailer** | MP4 or MOV, 1920 × 1080, under 2 GB, with a 1920 × 1080 PNG thumbnail and a title of up to 255 characters; up to 15 | no |

Three rules Microsoft states for screenshots, and the reason for each:

- **Keep what matters in the top two-thirds.** The Store may lay text over the bottom
  third.
- **No added logos, icons or marketing messages on the image.** What Apple and Play
  listings bake into a framed screenshot is, here, the caption field. So a screenshot is
  the app's window and nothing else.
- **No very light or very dark fields and no high-contrast stripes** where an overlay
  may land.

**Every language is uploaded on its own**, even when the pictures are the same: a
listing language with no screenshot of its own shows none.

## 1. Decide the set

Read, in this order: the *Media needed* requests in `<slug>/store/brief.md` and in the
app's page file; the profile's features in the order the brief leads with; the Apple or
Play shot list, when the app already has one, for the story it tells. Propose the list —
each shot as the screen, the state it is in, and the claim it proves — and **wait for the
owner's yes** before capturing. The first screenshot is the one a visitor sees beside the
description: it shows the main use, not a settings window.

## 2. Capture, in the VM

Run a copy of the app under another identifier, so it has a data folder of its own and
the owner's data never shows. Fill it with realistic content; an empty window proves
nothing.

For an app whose window is a WebView, start it with
`WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS="--remote-debugging-port=9333 --lang=<locale>"`:
the page can then be driven over the DevTools protocol from PowerShell, clicking the
app's own controls by their text, and `--lang` switches the language without touching
the system's. Place the window with `SetWindowPos` at the size the set uses, photograph
with `prlctl capture`, and crop to the window's `DwmGetWindowAttribute` bounds, so the
picture is the window and not the desktop behind it. `prlctl exec` fails now and then
with `PrlJob_GetResult: Invalid argument`; run it again.

- **One window size for the whole set**, at least 1366 × 768. A set that changes size
  from shot to shot jumps as the visitor pages through it.
- **Every listing language**, with the app itself in that language. For a right-to-left
  language, check that the window really mirrored before keeping the shot.
- **No price on screen.** A purchase window is not a listing screenshot.
- Delete the copy, its data and any firewall rule it left when done.

## 3. Conform and verify

```bash
# a window smaller than the minimum: pad on the app's own background, never stretch
magick shot.png -gravity center -background "#f3f3f3" -extent 1366x768 out.png
# the tile and the hero art, exact sizes
magick icon-1024.png -resize 300x300 tile-300.png
magick hero-src.png -resize 1920x1080^ -gravity center -extent 1920x1080 hero-1920x1080.png
# what was actually made
magick identify -format "%f  %wx%h\n" *.png
```

When a source does not fit, **ask the owner how to fit it** — pad, or capture again at
another window size. The hero art carries no text: if the only source has the app's name
on it, say so and leave the slot empty.

## 4. Where the files go

```
$APP_HUB/<slug>/media/microsoft/
├── <locale>/desktop/01.png … 10.png     in the order they are shown
├── tile-300.png                         one for every language
├── hero-1920x1080.png                   optional
└── shots.md                             per shot: the screen, its state, the claim it proves
```

`shots.md` is what `store-metadata-writer` writes the captions from. The captions
themselves are listing text: `<slug>/store/microsoft/<locale>/captions.txt`, one line per
screenshot in the same order, up to 200 characters each.

## Report

Given when the set is captured and conformed, in the conversation and in the user's
language. The same entry is appended to `<slug>/content-log.md` in the hub, or
`CONTENT-LOG.md` at the root of the app's repo when there is no hub.

- **Read** — the brief's and the page's *Media needed* requests, the profile, the app's
  version and commit that was running, the VM and the window size.
- **Wrote** — each file under `<slug>/media/microsoft/`, with its size from
  `magick identify`, and `shots.md`. Nothing was uploaded.
- **Decided** — which screens and in what order (the owner's yes), the window size, how
  a source that did not fit was fitted.
- **Sources** — for each screenshot: the screen and state of the app it shows, and the
  request or profile line it answers.
- **Open** — a language not captured, a request no screen could answer, captions not yet
  written by `store-metadata-writer`, the hero art or a trailer left out; all of it still
  to be uploaded by `microsoft-store-ship`.

## Boundaries

- **It does not upload.** `microsoft-store-ship` fills the listing, images included.
- **It does not write captions** or any other listing text: `store-metadata-writer`
  does, to the rules in its `microsoft.md` reference.
- **It does not make the icons inside the package.** Those are built with the app.
- **It adds nothing to a screenshot** — no frame, no headline, no logo. That is the
  Store's rule, and it is why the caption is a field.

## Sources

- [App screenshots, images, and trailers for MSIX apps](https://learn.microsoft.com/en-us/windows/apps/publish/publish-your-app/msix/screenshots-and-images)
  — read 2026-12-27.

## Related skills

- `microsoft-store-ship` — builds the package and fills the listing with what this makes.
- `windows-local-build` — the VM this captures in.
- `store-metadata-writer` — the brief that asks for pictures, and the captions.
- `appstore-media` · `play-store-media` — the counterparts for the other stores.
