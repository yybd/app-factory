---
name: direct-licensing
description: >-
  Make a paid direct-download build (Developer ID, outside the App Store) unlock with a
  licence key, end to end, where sales go through Paddle as Merchant of Record and keys
  come from the owner's own License Worker server: the price, the Paddle product and
  price, the product on the licence server and the id the app checks, the store-page
  checkout link, the generated LicenseConfig.swift and its drift test, LicenseWorkerKit
  in the Direct target only, the tests, the release checklist — and one command
  that checks all of it is in step. Use when the user wants to charge for the direct
  build: "add payment to the direct build", "license key", "sell the direct version",
  "מפתח רישיון", "תשלום בגרסה הישירה", "האם הרישוי מסונכרן", or when a licence config
  refuses to generate. It does NOT create the Direct target or Sparkle
  (macos-direct-distribution), does not propagate a price (price-sync), and never
  creates a product or changes a price without the owner's yes for that one call.
---

# A paid direct build: from a product that can be bought to an app that unlocks

> **Conversational language:** talk to the user — questions, summaries, reports — in **the language the user writes in** — unless a `conversational language` is set in the hub `DATA.md` (`$APP_HUB/DATA.md`), which overrides it. This sets the *conversation* language only — content/deliverables follow the app's target locales.

The App Store build is paid through StoreKit. The direct build cannot be, so it is
unlocked with a licence key. This skill is the whole chain for an owner who sells
through **Paddle** (Merchant of Record: it takes the payment, the tax and the refunds)
and issues keys from **their own licence server** (a License Worker installation):

```
price decided ─▶ Paddle product + price ─▶ product on the licence server ─▶ the id the app checks
      │                    │                          │                              │
  prices file          catalogue             the server allocates it       prices file ─▶ LicenseConfig.swift
                           │
                 store page row ─▶ Buy link ─▶ Paddle checkout ─▶ webhook ─▶ key by mail ─▶ activation in the app
```

Paddle issues no licence keys; the server does, on Paddle's `transaction.completed`
webhook. Field names that begin with `ls_` (`ls_product_id`, `ls_store_id`) are
history from the Lemon Squeezy licence API this server is compatible with. They are
kept because shipped apps and the server's own schema use them, and they do not mean a
Lemon Squeezy product has to exist: **do not set one up.**

One product ends up written in five places — the hub's prices file, Paddle, the licence
server, the store page, and the file each app commits — and nothing keeps them together
but the check in step 0. Run it first and last.

**Everything here works against the production licence server.** It is the only server
Paddle is connected to, so it is the only place a sale becomes a key, and one server
means one product id and nothing to keep in step with a copy. A staging server, where
an installation has one, is for work on the server itself; this flow does not create
products on it, test against it, or build apps that talk to it.

## Prerequisites

- **Tools:** Python 3 (stdlib) for this skill's script and the hub's config generator;
  Xcode and `swift test` for the app side. Nothing is installed by this skill.
- **Credentials:** all read from files the hub's descriptor names under `$KEYS_ROOT`,
  by the script, never printed: the production licence server's admin token (and the
  Access service token where the admin page sits behind Cloudflare Access), and a
  Paddle API key with `product.read` and `price.read` (`product.write` and
  `price.write` too, only if products are to be created from here). That key is the
  owner's to issue, and is not the one the licence server itself holds.
- **Hub (`$APP_HUB`):** required. Its descriptor, `licensing.json` at the hub root,
  says where everything else is: [references/descriptor.md](references/descriptor.md).
  Also used: `$LICENSE_SERVER` (the installation's repo), `$KEYS_ROOT`, `$SITE` (the
  store page), `$LICENSE_WORKER_CLIENT` (optional). See
  [When an anchor is not set](#when-an-anchor-is-not-set).
- **Other tracks:** `price-sync` (shared-track) propagates the price;
  `macos-direct-distribution` and `notarize-and-distribute` ship in this plugin.

And before starting: the app already has a **Direct target** with its own compile flag
(`macos-direct-distribution` creates it). Without one there is nowhere to put any of
this.

## What is never done by hand, and what needs the owner's yes

- **Never type a server URL, a public key, a store id or a product id into an app**, and
  never copy one from another app. They reach the app only through the generated
  `LicenseConfig.swift` (step 6).
- **Creating a product or a price is done only with the owner's yes for that one call.**
  Show the printed plan, wait for a clear yes, then run that command with `--apply`.
  Paddle and the licence server are two separate questions; a yes to one is not a yes
  to the other. An earlier or general go-ahead does not count.
- **Never change or archive a product, a price or a key that already exists**, and never
  change a setting, from here. The script has no command for it on purpose: say what
  should change and let the owner do it.
- **Never move money**: no purchase, no refund, no payout setting. The one real purchase
  and its refund at the end are the owner's.
- **Nothing of this installation goes into a public repository**: not into the client
  package (`$LICENSE_WORKER_CLIENT`), and not into this skill. URLs, ids, names and
  paths of one installation belong in its hub.
- **Never deploy the licence server or rotate its signing key** as part of this work.
- **No price in the binary.** The window says "Buy" and opens the checkout link.

## 0. Read the state before changing anything

Read the hub's own notes on licensing (the descriptor's `notes`), then the server's
`PRODUCTION.md` and its guides on selling with Paddle, adding a product and connecting
an app. **Installed configuration and code beat prose, a dated record beats an undated
one, and what files cannot settle is asked, not guessed.** Then:

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/direct-licensing/scripts/licensing.py check
```

Read-only. For every app that sells a direct licence it compares the prices file, the
product on the production server, the Paddle product and its price, the
catalogue, the store page row and whether a config can be generated; then it lists what
a server or Paddle holds that no app names — a product someone made and never recorded.
`check <slug> --config <path to LicenseConfig.swift>` also compares an app's committed
file, and `--link-source <the source file holding the Buy link>` compares the link in
the app with the store's address and the app's `store_slug`.

**A place it could not read is printed under NOT CHECKED.** That is not a pass: say
which places were unread whenever you report the result. For an app whose product was
never set up it says so, and the config generator refuses with *"has no
ls_product_id"*. That is the signal that steps 1 to 4 are ahead, not a fault to work
around. Tell the owner which steps are open before doing any of them.

## 1. The decision and the price — owner decides, agent records

**Owner:** what the free build does, what the licence unlocks, the price, and how many
Macs one key may run on. **Agent:** set the app's `direct` price in the prices file and
rewrite its `note` (an entry that says the app is App Store only is now wrong).
Propagating that price to profiles and pages is `price-sync`.

**Verify:** `price-sync`'s verifier reports no **new** disagreement for the app. A hub
with standing disagreements never prints a clean run, so compare: save the verifier's
output to the session's scratch folder **before** the prices file is edited, run it
again after, and `diff` the two. Every line that differs should be about this app, and
each one is either the old price still written somewhere (`price-sync`'s to
propagate) or a fault to settle now.

## 2. The Paddle product and price — owner's yes, then the script (or the dashboard)

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/direct-licensing/scripts/licensing.py create-paddle <slug>
```

Without `--apply` it sends nothing: it prints the product (name, tax category) and the
price (one-time, USD, the amount from the prices file) and refuses if Paddle already
has a product of that name. Show the owner exactly that; with their yes, run it again
with `--apply`. It prints the product id `pro_…` and the price id `pri_…`. The same two
things can be made by the owner in Paddle's dashboard (Catalog → Products) instead; then
ask for both ids.

A key with `_sdbx_` in it goes to Paddle's sandbox by itself; sandbox ids are different
ids in a different account and are never recorded as the product's.

**Agent:** add the row to the catalogue with both ids and the price as entered.
**Verify:** `licensing.py check <slug>` no longer reports the price or the catalogue.

There is no payment test here. The proof that a sale becomes a key is the one real
purchase in step 10.

## 3. The product on the licence server — owner's yes, then the script

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/direct-licensing/scripts/licensing.py create-server <slug> --paddle-product pro_… --limit 3
```

On the production server. Without `--apply` it prints the one request; with the owner's
yes, run it again with `--apply`. It sends the name, the activation limit and the **id
at the payment provider** (the `pro_…`, not the price id), and refuses if the server
already has that product. The owner can do the same in the admin page instead. A
product that mails under another brand also needs its sender and support address; set
those in the admin page, as the server's own guide describes.

`create-server` cannot print its request before the `pro_…` exists (the id is a required
argument). To show the owner both requests before step 2 is taken, use
`licensing.py plan <slug>`; the two yeses are still asked one call at a time.

Order matters: a paid order for a `pro_…` that no product on the server names raises an
`unknown_product` alert and issues **no key**. So the server product exists before any
Buy link is public.

The server answers with a **product id** and a variant id. For a product that never
existed anywhere else the server allocates them itself, one above the highest it holds.
**That product id is the number the app checks.**

**Verify:** `licensing.py check <slug>` finds the product and its `pro_…`. For the
answer an app will see, the owner issues one **test key** in the admin page (it is used
again in step 9); activate it with the server's own `curl` example, read
`meta.product_id` and `meta.store_id`, and deactivate it so the key is left with no
activations.

## 4. The id the app checks — agent records it

Write that product id into the app's `ls_product_id` in the prices file.
The field keeps its old name because the generator, the price verifier and the server's
`products` table all use it; for a new product its value is the server's number from
step 3. The store id is not touched: one store id serves every product.

**Verify:** the config generator now prints a Swift file whose `productIDs` holds that
number, and `licensing.py check <slug>` is in step for the server. Commit the prices
file and the catalogue row in the hub.

## 5. The checkout link — agent edits the site, owner publishes

Every direct purchase is completed on **one store page**, which is the Paddle account's
default payment link. Paddle checks the domain a checkout opens on, so that one approved
domain serves every product, and **a new product needs no new domain approval**. An app
never opens a Paddle URL itself.

Add the product's row to the store page's price list, from **inside `$SITE`** (the
site's own rules load only there, and committing there may not publish). The row
carries the store slug as its `id`, the `pri_…`, the name, the price, and one line on
what the licence covers: [references/descriptor.md](references/descriptor.md#the-store-page).
Publishing is the site's own step and the owner's call.

The app's Buy link is the store's address with `?product=<store slug>`. The store slug
is the row's `id` and is not always the hub slug. **Record it as `store_slug` in the
app's entry in the prices file** the moment it is chosen, and commit it in the hub:
it is then written in three places (the prices file, the row, the app's link) and
`check` compares them. Where the app side is built before the row exists, the prices
file is the only place the link can be taken from, so record it first.

**Verify:** `check <slug>` finds the row, its amount, and a row `id` equal to
`store_slug`; after the site is published, opening the link shows the till with this
product's name and price. Do not press pay.

## Building the app side before the product exists

Steps 2 to 4 wait on the owner, and until step 4 the config generator refuses, so step
6 cannot be done. Steps 7, 8 and 9.1 can be, with **one sanctioned stand-in** and
nothing else: in the one file of the licensing package that is the app's own, a
configuration that reaches no server and trusts no key, behind `#warning` in Debug and
`#error` in Release. The template is in
[references/app-side.md](references/app-side.md#before-licenseconfigswift-exists).

- A Release build does not compile while the stand-in is there, so a build that can
  never be unlocked is never the one that ships. Do not weaken the `#error`.
- **No real value goes into the stand-in**: no server address, no key, no id copied
  from the server, a note or another app. Its ids only give the unit tests something to
  sign tokens for.
- The drift test is written now and skips while `LicenseConfig.swift` is absent.
- Still open, and to be said so in every report: steps 2 to 6, step 8's proof on the
  Direct build in Release, 9.2 to 9.4, and all of step 10.
- When step 4 is done: generate the file (step 6), replace the stand-in with the two
  lines the template names, run the tests, and build Release.

Without the stand-in the other honest choice is to stop after step 1 and tell the owner
which steps are theirs. A `LicenseConfig.swift` written by hand is never the way through.

## 6. `LicenseConfig.swift` and its drift test — agent

Run the hub's config generator (the descriptor's `config_generator`) for the slug, with
`--out` pointing into the app's licensing package. It writes the server's URL, both of
its public keys (active and backup, so the server can rotate without an app release),
the store id and the product id. Where the generator also writes a staging server, the
app does not use it. **Commit it in the app's repo**: a build must
never need the hub or the server on the machine. Never edit it; change the source and
regenerate.

Add the drift test beside it: it runs the generator with `--check` against the committed
file and fails when they differ; it skips on a machine without the hub or the server.
The template is in [references/app-side.md](references/app-side.md#the-drift-test).

**Verify:** the test passes; then change one character in the committed file, see it
fail, and regenerate. A test that has never been seen failing proves nothing.

## 7. The app side — agent

The code and its rules are in [references/app-side.md](references/app-side.md). In short:

- **LicenseWorkerKit only in the Direct target.** A local Swift package (`<App>Licensing`)
  depends on the public `license-worker-client` package; only the Direct target links it,
  and every call site is inside the Direct compile flag.
- **Storage:** `KeychainLicenseStorage(service: "<bundle id>.license")`. Not
  `UserDefaults`.
- **Which server:** production, always: `LicenseConfig.configuration(.production)`. There
  is no switch in the Info.plist and no staging build.
- **The licence window:** a key field and Activate, Buy (opens the link from step 5),
  Deactivate this Mac, and a sentence for each `LicenseError` and each lock reason.
- **Free tier and unlocked:** the app always runs; `status.isUnlocked` opens what the
  licence sells and nothing else decides it.
- **Offline:** the kit's rules, not the app's. A stored signed licence opens the app
  whatever the network; a timeout, 5xx, 429 or unsigned answer changes nothing; only a
  **signed revocation** locks. Do not add a check of your own on top.
- **Deactivation** frees the seat on the server and clears the Keychain only when the
  server confirmed.

## 8. Keep all of it out of the App Store build, and prove it

App Review Guideline 3.1.1 names licence keys. The App Store build carries no licensing
code, no server address, no checkout link, not dormant and not behind a flag that is
off. Prove it on the **built product**, into the session's scratch folder:

```bash
xcodebuild -scheme '<App Store scheme>' -configuration Release -derivedDataPath "<scratch>/mas_check" CODE_SIGNING_ALLOWED=NO build
```

```bash
APP="<scratch>/mas_check/Build/Products/Release/<Product>.app"; nm -a "$APP/Contents/MacOS/<Product>" 2>/dev/null | grep -ci licenseworker; strings -a "$APP/Contents/MacOS/<Product>" | grep -iE "v1/licenses|<licence server host>|<store host>"; find "$APP" -iname '*licens*'
```

Expected: `0`, then nothing, then nothing (a third-party licence *text* file is not a
finding; a framework or bundle is). Take the host from the server's
`install/kit.config.json` and the descriptor's store address, not from memory. Run the
same on every other App Store product of the app (iOS, extensions). Then build the
Direct scheme **in Release as well** and confirm the opposite: the same `nm` count is
above `0`.

A Debug build proves nothing either way. Xcode puts a Debug app's code in
`Contents/MacOS/<Product>.debug.dylib` and leaves the main executable a stub, so the
count is `0` for the Direct build too. Where only a Debug build of the Direct target
compiles (the stand-in above), run `nm` and `strings` on that dylib instead, and say the
Release proof is still owed.

## 9. Tests — agent

1. **Unit, no network:** with `LicenseWorkerKitTesting` (`FakeServer`, `TestKeys`,
   `TestClock`): clean install → activate → deactivate; a key of another product is
   refused and its seat given back; an unsigned "not valid" does not lock; a signed
   revocation locks and a new key opens again; offline with a stored licence stays open.
   `InMemoryLicenseStorage` is in `LicenseWorkerKit` itself, not in the Testing product.
   Tokens signed with `TestKeys.token` must be given `storeID: LicenseConfig.storeID` and
   the app's product id; its defaults are placeholders.
2. **The drift test** from step 6.
3. **Against the real server, with test keys only.** The owner issues the keys by hand
   in the admin page: one of this product, one of another product, and one to disable.
   They are kept where the descriptor's `test_keys` says and never appear in the
   conversation, a commit or a log. The tests run only when their environment variables
   are set: activate, validate, deactivate; another product's key is refused; the
   disabled key is refused. **Each test leaves its key with no activations.** These are
   real rows on the server customers use: never run them with a customer's key, never
   in a loop, and tell the owner how many activations a run made.
4. **By hand, on a Developer ID-signed build** (an unsigned build makes the Keychain
   prompt): activate with the test key; quit, go offline, reopen (still unlocked); a
   wrong key and another product's key each show their own message; the owner disables
   the test key in the admin page, and with the clock a day forward the app locks and
   says why; the owner releases the activation (stays unlocked, a new activation
   appears); Deactivate (locks, the seat is free, the key activates again). Where a
   second process (a widget, a helper) shows the verdict, watch it unlock and lock
   again at each of those points: an unsigned build has no App Group container, so
   this is the first build on which that path runs at all. Afterwards the owner
   disables the test keys that are no longer needed.

## 10. Release checklist

- [ ] `licensing.py check <slug> --config <the app's LicenseConfig.swift> --link-source
      <the file holding the Buy link>` is in step **with nothing under NOT CHECKED**,
      run today.
- [ ] No stand-in configuration is left in the licensing package, and the Direct scheme
      builds in Release.
- [ ] The store row is published and the Buy link shows the right till.
- [ ] Step 8's proof was run on this build of the App Store product.
- [ ] Steps 9.1 to 9.4 passed.
- [ ] **Owner:** one real purchase through the Buy link on the released build. The
      server's events log shows `transaction.completed` and `license_key:sent`, the mail
      arrives, the key activates. Then the owner refunds it and the app locks at its next
      check. This is the only test of the whole chain, and it is theirs.
- [ ] The hub's licensing notes list the app.

Afterwards: a key rotation or URL change on the server, or a product id change in the
hub, fails every app's drift test until its file is regenerated, committed and
released. An app trusts only the keys it was built with, so a new key must be in the
released apps before the server signs with it.

## When an anchor is not set

| Anchor | Without it |
|---|---|
| `$APP_HUB` | Stop. There is no prices file, descriptor or generator; this skill does not apply. An app with no hub and no licence server of its own is `macos-direct-distribution`'s generic licensing reference. |
| the descriptor | The script still reads the prices file and reports every other place as NOT CHECKED. Write the descriptor with the owner before going on: [references/descriptor.md](references/descriptor.md). |
| `$LICENSE_SERVER` | The server's address is unknown unless the descriptor gives one, and no config can be generated: say so and do not write a config from memory. An already-committed `LicenseConfig.swift` still builds. |
| `$LICENSE_WORKER_CLIENT` | Not needed. The app takes the package from its public URL. |
| `$KEYS_ROOT` | No token and no key can be read: the server and Paddle are NOT CHECKED, nothing can be created, and step 9.3 is skipped and reported as not run. Never ask for a secret to be pasted into the conversation. |
| `$SITE` | The store page is NOT CHECKED and the Buy link cannot be made: tell the owner step 5 is open. |

## Scripts and references

- [scripts/licensing.py](scripts/licensing.py) — `check` (read-only), `plan`
  (read-only), `create-paddle` and `create-server` (send only with `--apply`).
- [references/descriptor.md](references/descriptor.md) — the hub's `licensing.json`,
  and the store page format the check reads.
- [references/app-side.md](references/app-side.md) — the Swift side.

## Where a run of this lands

`places.json`, beside this file, lists the places (the hub, the site, the app's repo,
Paddle and the licence server) and the order.
`python3 $REPO_GUARDS/tools/close.py --op direct-licensing` reports on them.

## Report

Given in the conversation when the run stops, in the owner's language, at whichever
step that is.

- **Read** — the hub's licensing notes and descriptor, the server's guides, and
  `licensing.py check <slug>`: what was in step, what was not, and every place printed
  under NOT CHECKED, by name.
- **Changed** — per place: the hub (`direct` price, `ls_product_id`, `store_slug`, the
  catalogue row), `$SITE` (the store page row; committed is not published), the app's
  repo (`LicenseConfig.swift`, the drift test, the licensing package). Then what was
  created off the machine: the Paddle `pro_…` and `pri_…` and the server's product id,
  each with the yes that allowed it, and how many activations step 9.3 made. A run
  without `--apply` sent nothing; say so.
- **Verified** — step 8's three results on the Release build of each App Store product,
  the opposite on the Direct build, and which of 9.1 to 9.4 ran.
- **Open** — every unticked line of the release checklist; a stand-in still in place;
  the owner's part: publishing the site, the real purchase and refund, the test keys.

## Boundaries

- **The Direct target, Sparkle and the appcast** are `macos-direct-distribution`'s; the
  signed, notarized DMG is `notarize-and-distribute`'s.
- **Deciding a price, or changing one anywhere it is written,** is the owner's and
  `price-sync`'s. This skill records the direct price once, and creates a Paddle price
  only for a product that has none.
- **An app with no licence server of the owner's** (a hosted provider's own licence
  API) is the generic reference in `macos-direct-distribution`. Where both could apply,
  this skill wins: an owner with a licence server does not add a second issuer of keys.
- **StoreKit and the in-app purchase of the App Store build** are `app-store-deliver`'s.
- **Installing, deploying or upgrading the licence server, and connecting Paddle to it,**
  are that repository's own documents, and the owner's to run.
- **Other platforms:** the same server and the same steps 0 to 5 serve a Tauri or
  Windows build through the client's Rust crate or C interface; this skill's app side is
  Swift only.
