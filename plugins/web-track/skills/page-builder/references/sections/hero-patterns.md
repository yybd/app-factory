# Hero Patterns

The hero answers three questions in ~5 seconds: **what is this, who is it for, what do I do next.** If a visitor can't answer all three, the hero failed regardless of how it looks.

## Required elements

What each slot is *for* is decided here. Its words are not: for an app's page they are
`page-copy`'s, and for any page the sentence rules are `writing-style`'s `human-voice.md`
reference.

- **Headline** — the promise or core value, in the reader's language. Outcome > feature > clever.
- **Subhead** — names the audience and/or qualifies the promise. One sentence.
- **Primary CTA** — one button, action verb, what happens next.
- **Visual or proof anchor** — product shot, illustration, or a trust element. Avoid generic stock.

Optional: secondary CTA (clearly subordinate), trust micro-signal (rating, "used by N"), supporting media.

## Patterns and when to use them

### 1. Centered statement
Single column, centered headline + subhead + CTA. Maximum focus, minimum distraction.
- **Use for:** landing pages, single-offer products, bold brand statements.
- **Watch:** needs strong typography to carry it (hand to `frontend-design`).

### 2. Split (text / visual)
Headline + CTA on one side, product visual on the other.
- **Use for:** product and SaaS pages where seeing the thing matters.
- **RTL note:** the text/visual sides mirror — design with logical sides, not "left/right" (see `../i18n-rtl.md`).

### 3. Hero with inline form
Headline + a short capture form directly in the hero (email, single field).
- **Use for:** lead-gen, waitlists, newsletters where the action *is* the form.
- **Watch:** keep to 1–2 fields; more belongs on a dedicated page.

### 4. Background-media hero
Full-bleed image/video behind overlaid text.
- **Use for:** emotive, brand-led, hospitality, events, mission-driven sites.
- **Watch:** contrast and text legibility (overlay scrim); performance budget for video; never autoplay sound.

### 5. Editorial / typographic hero
Oversized type as the visual itself; little or no imagery.
- **Use for:** content sites, agencies, statements where words are the brand. Strong fit for Hebrew display typography.

### 6. Interactive / product-demo hero
Live widget, animated preview, or scroll-driven reveal.
- **Use for:** tools where the "aha" is the interaction. Highest build cost — justify it.

### 7. Rendered product demo
The product's own interface **redrawn in HTML, CSS and SVG** inside the page — a window,
a menu bar, the app's controls — usually animated through the one moment the product
exists for (a file switching, a sync running, a widget updating). Not a screenshot and
not a video: it is code, so it is sharp at any size, follows light and dark mode, and is
translated with the rest of the page instead of being captured again per language.

- **Use for:** a product whose value is a behaviour or a movement that a still image
  cannot show — something appearing, moving out of the way, updating. A screenshot is
  better when the value is how it *looks*.
- **The rules that keep it honest** — a rendered demo is an illustration, and the
  difference between an illustration and a misleading one is these:
  1. **Everything shown exists in the released product.** No feature that is still on a
     branch, no layout the app does not produce, no speed it does not reach. Check it
     against the running app before it ships, and again when the app changes.
  2. **Real screenshots stay on the page**, further down, as the proof. The demo
     explains; the screenshots show it is real. Never replace them.
  3. **Its fake text is hidden from assistive technology and machines** —
     `aria-hidden="true"` on the demo, and the same facts said once in real text
     beside it. Menu items, file names and window chrome are not content; a screen
     reader or a crawler that reads them gets noise.
  4. **It stops for people who asked for less motion** — `prefers-reduced-motion`
     shows the final frame, still.
  5. **It does not delay the page** — no layout shift, no script on the critical path,
     and the hero's text paints first.
- **Script it from the store storyboard.** Where the app has one (the storyboard
  `appstore-media` writes before capturing screenshots), the demo shows the same
  moments the screenshots prove, so the page and the listing tell one story.
- **Never in a store listing.** App stores require screenshots of the app in use; a
  redrawn interface there is a rejection, not a style choice. This pattern is for the
  web page only.
- **Build:** `frontend-design`, its product-demo reference.

## Selection guide

| Goal | Default pattern |
|------|-----------------|
| One offer, max conversion | Centered statement |
| Show the product | Split |
| Capture a lead now | Inline form |
| Evoke feeling / brand | Background-media or Editorial |
| Demonstrate a tool | Interactive |
| Show a behaviour a still image cannot | Rendered product demo (+ real screenshots below) |

## Anti-patterns

- Vague headline ("Welcome", "We do great things") that could belong to any site.
- Carousel/slider heroes — visitors rarely see slide 2+, and they hurt performance and a11y.
- A rendered demo that shows something the product does not do, or that replaced the
  real screenshots instead of introducing them.
- Multiple competing CTAs of equal weight.
- Headline that describes the company instead of the visitor's outcome.
- Text over a busy image with no scrim — illegible, especially at small sizes.

## i18n / RTL reminders

- Hebrew/Arabic headlines run shorter character-wise but taller line-height; German/Finnish run ~35% longer. Design the hero box to flex, not to a fixed pixel width.
- Mirror the entire hero layout in RTL using logical properties; the CTA sits on the reading-start side.
- Pick a display font with a real Hebrew cut if the site is Hebrew-first (see `../i18n-rtl.md`).
