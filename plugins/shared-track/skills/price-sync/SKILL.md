---
name: price-sync
description: >-
  Change a studio app's price, or reconcile prices that have drifted apart, across every
  place a price is written — prices.json, the App Store IAP, the Lemon Squeezy product,
  both profiles, the site copy, and the .storekit files in the app repos — and report a
  price found in store text, a media script or a caption, where none belongs. Use when the user raises or lowers a price, says a
  price is wrong or out of date, asks what an app costs, mentions the direct and store
  prices disagreeing, or after any price change in App Store Connect or Lemon Squeezy.
  Also use to audit: it reports every file whose price no longer matches. Hebrew
  triggers: "לשנות מחיר", "המחיר לא מעודכן", "כמה עולה", "לסנכרן מחירים". It reconciles
  a price everywhere it appears; it does NOT decide the price, and never changes one in
  a store.
---

# Price sync — one price, many files

A price in this studio is written in more than fifty files — in the hub, on the site
and in the app repos. Every rise so far has reached App Store Connect and one profile and left the rest behind:
when this skill was written, three of four direct prices and five `.storekit` files
were stale, some by a year.

**`prices.json` is the source of truth** — `$APP_HUB/prices.json` when there is a
hub. Everything else quotes it. When a document disagrees, the document is wrong — unless reality moved, in
which case `prices.json` is updated first and everything follows from there.

This file is the method. What running it taught — the runs behind each rule — is in
[LESSONS.md](LESSONS.md).

## Prerequisites

- **Tools:** Python 3 (stdlib) for `verify_prices.py`; `fastlane`
  (`brew install fastlane`) or spaceship only to read a live App Store price by hand.
- **Credentials:** none for the file scan. `--stores` resolves an App Store Connect
  API key through apple-track's shared credential resolver (`ASC_KEY_ID` /
  `ASC_ISSUER_ID` / `ASC_KEY_PATH`, or `credentials.json` under `$KEYS_ROOT`).
  Lemon Squeezy is a dashboard edit; no key is used.
- **Hub (`$APP_HUB`):** optional — `prices.json` lives at the hub root when there is
  one; without a hub, `--prices <file>` points at it wherever it is kept. `$SITE` and
  `$DEV_ROOT` locate the site pages and the `.storekit` files.
- **Other tracks:** `app-store-deliver` and `appstore-media` (apple-track); the
  `--stores` check imports apple-track's shared credential module.

## The two directions

**Reality moved** (the owner changed a price in App Store Connect or Lemon Squeezy):
update `prices.json` to match the live price — App Store Connect read by hand (step 1),
the Lemon Squeezy dashboard read by the owner — then propagate.

**A decision was made** (the owner wants a new price): update `prices.json`, propagate
to the documents, then tell the owner which live changes only they can make. The
Lemon Squeezy API is **read-only for products** — the price there is a dashboard
edit, always. App Store Connect prices are editable through the API but changing
what customers pay is the owner's call, not something to do while tidying files.

## Workflow

### 1. Read reality before deciding anything is wrong
```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/price-sync/scripts/verify_prices.py
```
It reports, per app: `prices.json` against every price in the hub's `<slug>/`
documents, the site's pages, and the `.storekit` files in the app repos. **It does not
read a store.** `--stores` only confirms that an App Store Connect credential resolves;
the live price is read with fastlane or spaceship, by hand, when a document and the
store are suspected to differ.

Never edit a price from memory or from another document. Every price bug found so far
came from copying one file into another.

### 2. Settle `prices.json` first
It is the only file allowed to state a price on its own authority. Set `store` and
`direct`, and put in `note` **why** they differ when they do. The studio convention
is `.99` in the store and `.90` direct; a bigger gap is either deliberate — say so —
or a propagation that never happened.

### 3. Propagate, reading each occurrence
Re-run the verifier for the list, then work through it. **Do not bulk-replace.** The
same figure means different things in different lines, and the run that produced
this skill included all of these:

- the app's **store** price and its **direct** price, which differ
- a **competitor's** price in a market section
- a **historical** note — "raised from $9.99", "previously $4.99" — that must keep
  its old number to still make sense
- a **price in listing text or on listing media**, which is a finding to report and not
  a number to update (step 4)

Read the line, decide which it is, and change only what claims today's price.

### 4. A price in store text or on listing media is a finding, not a value to sync
A figure does not belong in a listing: the stores bar it from names, subtitles,
screenshots and previews, and a number in a description is wrong in every other
storefront and stale after the next change (the rules, per store, are in
`store-metadata-writer`'s rule files). So a price found under `<slug>/store/**`, in
`media/*/captions.md` or in a media script is **reported and left as it is**: name the
file and the line, and hand it to `store-metadata-writer` (text) or the media skill
(a caption, a screenshot that shows the paywall). Updating the number would keep the
breach and make it look maintained.

Two places under `store/` do hold a price on purpose and are synced: an in-app
purchase's `price.txt`, and the in-app purchase review screenshot, which shows the
paywall to the reviewer and to nobody else.

### 5. A synced in-app purchase price needs delivering
An edited `<slug>/store/*/iap/**` is a hub change and nothing more until that store's
delivery skill sends it (`app-store-deliver`, `play-store-deliver`). **If an App Store
version is `WAITING_FOR_REVIEW` or `IN_REVIEW`, do not deliver** — it pulls the
submission out of the queue. Say so and wait.

### 6. Finish green
```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/price-sync/scripts/verify_prices.py
```
Zero disagreements, or a written reason for each one that remains.

## Report

Given when the verifier is green, or every remaining disagreement has its written reason,
in the conversation, in the user's language.

- **Read** — `prices.json` at its commit, `verify_prices.py`'s output before and after,
  and any live price read by hand from App Store Connect or the Lemon Squeezy dashboard,
  with the date.
- **Wrote** — `prices.json` first; then each file whose price line changed, by place: hub
  documents, store metadata, site pages, `.storekit` files; and each repo that got a
  commit.
- **Decided** — for each price, which place was taken as the source (reality moved, or the
  owner decided) and why store and direct differ; each occurrence left alone as a
  competitor's price, a historical note, or a caption tied to its screenshot.
- **Sources** — each changed line: the `prices.json` entry it quotes; that entry: the
  store's own answer or the owner's word, never another document.
- **Open** — live changes only the owner can make, with the exact values; captions waiting
  for a recapture; metadata held while a version is in review; site pages committed and
  not yet published.

The same entry is appended to the `content-log.md` of each app whose price moved
(`<slug>/content-log.md` in the hub), or to `CONTENT-LOG.md` at the repo root when there
is no hub.

## Boundaries
- **It does not change what a customer pays.** Raising or lowering a live price is the
  owner's decision. Propose it, show what it would align with, and let them act.
- **It does not edit Lemon Squeezy.** Its API serves `GET, HEAD` on products and
  variants — verified, not assumed. Give the owner the exact values to type.
- **It does not guess at a price.** When a live price cannot be read, stop and say so.
- **It does not decide the price.** The owner does; this skill carries it everywhere.

## Where a run of this lands

`places.json`, beside this file, is the same list in a form a machine can read: the five
places, how each one closes, which one must be entered rather than written from outside,
and the order. `python3 $REPO_GUARDS/tools/close.py --op price-sync` prints
it and then runs the verifier, so "did every place get closed" and "do they still agree"
are one question with one answer.
