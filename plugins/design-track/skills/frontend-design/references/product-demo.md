# Building a rendered product demo

The product's interface redrawn in HTML, CSS and SVG inside the page, animated through
the one moment it exists for. **Whether** a page gets one, and the rules that keep it
honest, are `page-builder`'s (`references/sections/hero-patterns.md`, pattern 7) and are
settled before this file is opened. This is how to build it well.

## Start from the real thing

1. **Run the app and capture the moment** you are about to draw — a screen recording
   or a sequence of screenshots of the exact behaviour. Draw from that, not from memory
   or from the marketing copy. The demo is checked against it before it ships.
2. **Write the storyboard as frames**: three to five states and what changes between
   them ("Excel in front, two workbooks open" → "the bar appears" → "the window moves
   down" → "click the second tab" → "that workbook comes forward"). Where the app has a
   store storyboard, reuse its moments.
3. **Decide what to leave out.** A demo is a diagram of the behaviour, not a replica of
   the screen: keep the elements the moment depends on and the minimum around them to
   make it legible. Every element drawn is one more thing that can drift from the app.

## Structure

- **One container, sized by aspect ratio** (`aspect-ratio` plus `width: 100%`), so it
  scales with the column and causes no layout shift. Everything inside is positioned in
  relative units against that box — never fixed pixels — so it holds at 320 px wide.
- **Draw with the platform's shapes, simplified**: a window is a rounded rectangle with a
  title bar and three traffic-light dots; a menu bar is one row of text; a tab is a
  rounded rectangle with a label. SVG for icons and anything with curves, HTML/CSS for
  text and boxes. Re-use the app's real icons where you have the rights (the app's own
  are yours; another company's logos are not — draw a generic document glyph instead).
- **Mark it decorative**: `aria-hidden="true"` on the container and `role="presentation"`
  on anything focusable inside it, and nothing inside it receives keyboard focus. Say
  what it shows once, in real text next to it (a caption or the hero's own sentence).
- **Mirror it in right-to-left languages only where the product mirrors.** A macOS
  window's traffic lights stay on the left in Hebrew; the app's own content follows the
  app's behaviour in that language. Check the running app in that language.

## Text inside it

- **Every visible string comes from the page's translation catalogue** — file names,
  menu items, tab labels — so each language shows the demo in its own words without a
  second capture. Keep them short; German runs a third longer.
- **Use plausible, neutral names** ("Budget 2027.xlsx", "Proposal.docx"), never a real
  person's or client's data, and the same names the screenshots use where possible.

## Colour and theme

- **Take every colour from the site's tokens**, plus the few the product's own interface
  needs (an app's accent, a document type's colour), defined once as custom properties.
- **Follow the site's light and dark mode**, and draw the product's chrome in the matching
  mode — a light-mode window inside a dark page reads as a pasted screenshot.

## Motion

- **One loop, three to eight seconds**, with a held final frame long enough to read. The
  movement is the point: ease it the way the platform does (a short ease-out for a window
  moving, an instant change for a click), and do not add motion the app does not have.
- **CSS keyframes or the Web Animations API**; no animation library for a few frames.
  Start it when it enters the viewport (`IntersectionObserver`), pause it when it leaves,
  and pause it when the tab is hidden.
- **`prefers-reduced-motion: reduce` shows the final frame, still** — the state that
  tells the story — with no transition.
- A pointer that moves to a target and "clicks" is the clearest way to show an
  interaction; keep it the platform's cursor shape, and let the click land before the
  state changes.

## Weight and performance

- **No script on the critical path**: the hero's headline and action paint first; the
  demo's script is `defer`red or a module, and the static first frame is in the HTML so
  nothing jumps when it runs.
- **Budget**: inline SVG and CSS for the whole demo should stay in the tens of kilobytes.
  If it needs raster images, they are the app's real assets in a modern format with
  explicit dimensions.
- **Check it in the page's performance run** — no layout shift from the demo, and no long
  task when the loop starts.

## Before it ships

- [ ] Every frame matches the recording of the real app taken in step 1.
- [ ] Nothing shown is unreleased.
- [ ] Real screenshots are still on the page.
- [ ] `aria-hidden` on the demo; its message also exists as real text.
- [ ] Reduced motion shows a still final frame.
- [ ] Every string comes from the catalogue, in every language the page ships.
- [ ] Light and dark both look like the product in that mode.
- [ ] 320 px wide: legible, no overflow, no horizontal scroll.
- [ ] No layout shift; the hero text paints before the demo runs.
