---
name: play-store-media
description: >-
  Produce and conform the graphics a Google Play listing requires — phone, 7" and 10"
  tablet screenshots, the 1024x500 feature graphic, and an optional promo video — by
  capturing them from a running app on an emulator or device and fitting them to Play's
  exact rules. The 512x512 store icon is android-icon-generator's. Use whenever the user wants Play screenshots or
  graphics, a feature graphic, captures for the Play listing, needs an image resized or
  fixed for Play, or Play rejects a graphic for its size, ratio or aspect ("צילומי מסך
  לפליי", "גרפיקת פיצ'ר"). It captures with adb, conforms with ImageMagick, and writes
  into the hub media tree that play-store-deliver uploads from. The Apple counterparts
  are appstore-media (capture) and apple-app-store-screenshots (conform). It captures
  and conforms images; it does NOT upload them — play-store-deliver does.
---

# Play Store Media — capture and conform

> **Conversational language:** talk to the user — questions, summaries, reports — in the `conversational language` set in the hub `DATA.md` (`$APP_HUB/DATA.md`); fall back to the language the user writes in if it is unset. This sets the *conversation* language only — the media itself follows the app's target locales.

Play's asset rules are far looser than Apple's — there are no per-device pixel
tables, only ranges — so this one skill covers both halves that Apple needs two for:
**capturing** from a running app and **conforming** an image that already exists.

## Prerequisites

- **Tools:** `adb` (Android SDK platform-tools) with an emulator or device for capture;
  ImageMagick's `magick` (`brew install imagemagick`) to conform and verify.
- **Credentials:** none.
- **Hub (`$APP_HUB`):** optional — with one, files land in `$APP_HUB/<slug>/media/play/`
  and the deliver skill mirrors them; without one, in the repo's own
  `fastlane/metadata/android/<locale>/images/`, which is then the source of truth.
- **Other tracks:** `writing-style` (writing-track) for marketing captions, per locale;
  `capacitor-bug-flow-review` (capacitor-track) for driving a WebView over devtools.

## What a listing needs

| Asset | Rule | Required |
|---|---|---|
| **Phone screenshots** | 2–8. Each side 320–3840 px, ratio at most 2:1 either way | yes |
| **7" tablet** | same limits | only if the listing claims tablet support |
| **10" tablet** | same limits | only if the listing claims tablet support |
| **Feature graphic** | exactly **1024 × 500**, PNG or JPEG, no alpha | yes |
| **App icon** | exactly **512 × 512** 32-bit PNG, no alpha, under 1 MB — written by `android-icon-generator` (`--play-icon`), not here | yes |
| **Promo video** | a YouTube URL, not an upload | no |

Confirm the current numbers against the Console before a first submission — Play
changes them less often than Apple, but it does change them.

The feature graphic is the one people get wrong: it is a **banner**, shown cropped
at some sizes, so nothing that matters may sit near an edge, and text in it must
survive being shrunk to a thumbnail.

## Capture from a running app

Screenshots come from the device or emulator, in the locale being captured:

```bash
adb shell settings put system font_scale 1.0        # a scaled font ruins consistency
adb exec-out screencap -p > phone-01.png
adb shell wm size                                    # what you actually captured
```

Rules that keep a set usable:
- **Capture every locale.** A Hebrew listing showing English screenshots reads as
  unfinished. Switch the app's own language, not only the system's, if the app has
  its own setting.
- **Status bar**: either clean it (demo mode) or crop it. A real battery percentage
  and a stranger's notifications are noise in a store listing.
  `adb shell cmd overlay enable com.android.systemui.navigationbar.gestural` and the
  demo-mode broadcasts (`am broadcast -a com.android.systemui.demo`) give a fixed
  clock and full battery on devices that allow it.
- **Never drive a phone the user is holding** with blind `adb shell input tap` — the
  taps land on whatever holds focus, not on your app. Check
  `adb shell dumpsys window | grep mCurrentFocus` first, prefer an emulator for
  capture, and for a web/Capacitor UI drive the WebView over devtools instead
  (`capacitor-bug-flow-review` has the recipe).
- Capture the app **doing something**, not its empty state.

## Captions, when a screenshot is framed

A caption on a framed screenshot is listing copy, and it is written before the frame is
drawn, not while drawing it.

1. **Read the store brief** (`$APP_HUB/<slug>/store/brief.md`) when there is one: the one
   thing, the order, the terms. The first screenshot shows the one thing; a caption uses
   the description's word for a thing, never a second one. With no brief, lift from the
   profile and say so in the report.
2. **Write one caption per screenshot** in the source language: five to eight plain
   words with a verb, the action and its result ("Send an album to the player"), in the
   voice of the app's family (`writing-style`'s `voice-families.md` reference).
3. **Check each against Play's rules for text on listing images**
   (`store-metadata-writer`'s `play.md` reference, section 5): nothing about rank or
   performance, no price or promotion, no comparison with another app.
4. **Show the captions to the owner before framing.** A corrected caption costs a
   sentence now and a re-render of every locale later.
5. **Other languages** go through `translate-copy` (writing-track) with the line limit of
   the frame. Record each caption beside its source line in the report.

Keep them in `<slug>/media/play/captions.md` in a hub, so the next run changes a caption
without reading it off a picture.

## Conform an image to Play's rules

```bash
# feature graphic — exact size, no alpha
magick in.png -resize 1024x500^ -gravity center -extent 1024x500 -background white -alpha remove feature.png
# a screenshot that breaks the 2:1 ratio: pad rather than stretch
magick shot.png -resize 1080x1920 -gravity center -extent 1080x1920 -background "#fcfbf6" out.png
```

When the source aspect does not match the target, **ask the user how to fit it** —
pad on a background, blur-extend, or crop — and never silently stretch. Alpha is the
other silent failure: Play refuses a feature graphic with transparency, and the error
names the file rather than the reason.

Verify before delivering:
```bash
magick identify -format "%f  %wx%h  alpha=%A\n" *.png
```

## Where the files go
Per locale, into whichever tree the app uses — the same two modes the deliver skill has:

**With a hub**, the tree `play-store-deliver` uploads from:
```
$APP_HUB/<slug>/media/play/<locale>/images/phoneScreenshots/
                                              /sevenInchScreenshots/
                                              /tenInchScreenshots/
                                              /featureGraphic.png
                                              /icon.png        ← android-icon-generator
```
Here `fastlane/` is not authored by hand — the deliver skill mirrors the hub into it
with `rsync --delete`, so anything written there directly is destroyed on the next run.

**Without one**, the `supply` layout in the app repo, which IS the source of truth:
```
<app-repo>/fastlane/metadata/android/<locale>/images/phoneScreenshots/  …same names…
```

## Report

Given when the set is captured and conformed, in the conversation and in the user's language.
The same entry is appended to `<slug>/content-log.md` in the hub, or `CONTENT-LOG.md` at the
root of the app's repo when there is no hub.

- **Read** — the device or emulator and its `wm size`, the app's version and commit that was
  running, the locales captured, and each existing image given to conform.
- **Wrote** — each file per locale under `$APP_HUB/<slug>/media/play/<locale>/images/` (or
  the repo's `fastlane/metadata/android/<locale>/images/`), with its size and alpha from
  `magick identify`, and which existing files it replaced. Nothing was uploaded.
- **Decided** — which screens and in what order, how a mismatched aspect was fitted (pad,
  blur-extend or crop — the user's answer), status bar cleaned or cropped, emulator or
  device, tablet sets made or left out.
- **Sources** — for each screenshot: the screen and state of the app it shows. For each
  caption and the text in the feature graphic: the profile or listing line it comes from,
  and for a translated caption the source caption.
- **Open** — a locale not captured, tablet sets missing while the listing claims tablet
  support, a status bar that could not be cleaned, captions not yet through `writing-style`,
  the promo video URL; all of it still to be sent by `play-store-deliver`.

## Boundaries
- Don't upload from here; `play-store-deliver` is the single send-surface, and a
  careless `supply` run **overwrites the image sets it is given** — it can wipe
  screenshots someone uploaded by hand.
- Marketing captions on screenshots are copy: read `writing-style` (Parts A and C) before
  writing them, and run its pass over them, per locale. The steps are in *Captions, when
  a screenshot is framed* above.

## Related skills
- `play-store-deliver` — uploads what this produces.
- `play-store-metadata` — the listing text these sit beside.
- `android-icon-generator` — the 512 px store icon, into the same tree.
- `appstore-media` · `apple-app-store-screenshots` — the Apple counterparts.
