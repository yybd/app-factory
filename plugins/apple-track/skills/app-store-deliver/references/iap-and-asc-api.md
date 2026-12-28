# Delivering In-App Purchases via the official App Store Connect API

`fastlane deliver` handles the app listing but **not** in-app purchases. IAPs go up
through the **official App Store Connect API** (token-auth with the same `.p8`).

> ⚠️ **There is NO IAP model in `Spaceship::ConnectAPI`** (verified through fastlane
> 2.234). `app.get_in_app_purchases`, `iap.upsert_localization`,
> `iap.set_price_schedule`, `iap.upload_review_screenshot`, `iap.submit_for_review`
> — **none of these exist.** The only IAP model that exists is the legacy
> `Spaceship::Tunes` one, which needs interactive Apple-ID/2FA login and does NOT
> work with the `.p8` token. So drive the IAP endpoints with **raw HTTP** through
> the token client (below). This is the path that works.

## Hub layout (the IAP source of truth)

Authored by **`app-store-metadata`** (orchestrated by `store-metadata-writer`) into
the hub; this skill only **syncs + uploads** it — it never writes this:

```
$APP_HUB/<slug>/store/apple/iap/<product-id>/
  product.txt            # key: value lines — product_id, reference_name, type, cleared_for_sale
  price.txt              # price point / tier (optional; may be set already in ASC)
  <locale>/display_name.txt    # the per-locale Display Name users see (≤30)
  <locale>/description.txt     # the per-locale Description (≤45)
  review/notes.txt             # review notes for the App Review team
  review/screenshot.png        # REQUIRED reviewer screenshot (copied here by app-store-metadata
                               #   from media/apple/<App>/<locale>/iap/review_screenshot.png)
```

The `Pro:` line in the app's README / profile tells you a product exists and its
product id; the per-locale copy is lifted from the profile like all other copy.

## The raw token client

```ruby
require "spaceship"
Spaceship::ConnectAPI.token = Spaceship::ConnectAPI::Token.create(
  key_id:    "<AppleCredentials.asc_key[:key_id]>",
  issuer_id: "<Issuer ID from DATA.md>",
  filepath:  File.expand_path("<.p8 path from DATA.md>")
)
rc = Spaceship::ConnectAPI.client.tunes_request_client   # has .get/.post/.patch/.delete
def body(r); r.body.is_a?(Hash) ? r.body : JSON.parse(r.body); end
# paths are prefixed with the API version: "v1/..." or "v2/..."
```

## Endpoint map — the paths that actually work

| Operation | Endpoint (note the version) |
|-----------|------------------------------|
| List an app's IAPs | `GET v1/apps/{appId}/inAppPurchasesV2` → `data[].{id, attributes.productId/name/inAppPurchaseType/state}` |
| Read / patch one IAP | **`GET`/`PATCH v2/inAppPurchases/{id}`**  ← single resource is **v2**; `v1/inAppPurchases/{id}` 404s |
| Create an IAP | `POST v2/inAppPurchases` (attributes `name`, `productId`, `inAppPurchaseType`; relationship `app`) |
| Reach a sub-resource | follow the IAP's `relationships.<name>.links.related` URL — do **not** hand-build `v1/inAppPurchases/{id}/<rel>` (404: "relationship does not exist") |
| Localizations (list) | follow `relationships.inAppPurchaseLocalizations.links.related` |
| Localization (create) | `POST v1/inAppPurchaseLocalizations` — attrs `{locale,name,description}`, relationship **`inAppPurchaseV2`** → `{type:"inAppPurchases", id}` |
| Localization (update) | `PATCH v1/inAppPurchaseLocalizations/{locId}` — attrs `{name,description}` — only a record that is **not** `APPROVED` / `WAITING_FOR_REVIEW` |
| Versions (list) | follow `relationships.versions.links.related` → `inAppPurchaseVersions`, attrs `{version, state}` |
| Version (open a draft) | `POST v1/inAppPurchaseVersions` — relationship `inAppPurchase` → `{type:"inAppPurchases", id}` |
| Localization in a version | `GET v1/inAppPurchaseVersions/{vId}/localizations`; create with `POST v2/inAppPurchaseLocalizations`, relationship **`version`** → `{type:"inAppPurchaseVersions", id}` |
| Review note | it's an **attribute** `reviewNote` on the IAP → `PATCH v2/inAppPurchases/{id}` `{attributes:{reviewNote}}` |
| Review screenshot | relationship `appStoreReviewScreenshot` — **use `scripts/upload_iap_screenshot.rb`** (reserve→upload→commit on `inAppPurchaseAppStoreReviewScreenshots`; there is no Spaceship model, so it drives raw HTTP). It refuses illegal sizes and alpha up front, `--force` replaces an attached shot, and it polls `assetDeliveryState.state` to `COMPLETE` — a commit that returns 200 can still fail delivery |
| Price | relationship `iapPriceSchedule` (schedule id == IAP id). Manual prices via `inAppPurchasePriceSchedules`; often already set in ASC — read before writing |

## An approved product: two records per locale

Once an IAP is `APPROVED`, its text is no longer edited in place. The product has
**versions** (`inAppPurchaseVersions`, numbered, each with a `state`), and each version
has its own localization records. The product's `inAppPurchaseLocalizations` list returns
**all** of them, so one locale can appear **twice**:

| Record | `state` | Version | Editable |
|--------|---------|---------|----------|
| the text that is live | `APPROVED` | 1, `APPROVED` | no |
| the next text | `PREPARE_FOR_SUBMISSION` | 2, `PREPARE_FOR_SUBMISSION` | yes |

PATCHing the approved record is refused:

> Cannot edit InAppPurchaseLocalization when it is in ACTIVE state

So **group by locale and write to the record that is not `APPROVED`** (nor
`WAITING_FOR_REVIEW`, which is locked until the verdict). A hash keyed by locale keeps
whichever record came last — on a live non-consumable (2026-11-09) that was
the approved one, and the run failed. PATCHing the draft's id in each of the six locales
worked; the drafts ship with the next app-version submission. A locale the approved
version never had (en-GB there) appears only as a draft.

**When only the approved record exists** and the text changed, there is nowhere to write
until a draft version is open. The API (OpenAPI spec 4.6) has `POST v1/inAppPurchaseVersions`
to open one and `POST v2/inAppPurchaseLocalizations` with a `version` relationship to add a
locale to it. **Not yet seen on a live product:** whether opening a version copies the
approved text forward into drafts (on that product version 2 held a draft for every locale,
created before this script knew about versions), and what `POST v1/inAppPurchaseLocalizations`
does for a locale that already has an approved record. `provision_iap.rb` therefore opens a
version only with `--open-version`, re-reads the localizations afterwards (patching a draft
if one was copied, creating one otherwise), and without the flag stops and says what is
needed. Record what the first real run shows here.

## Working recipe (idempotent — localization + review note)

Covers the common case: the IAP already exists (price + reviewer screenshot set in
ASC), and only the per-locale text + review note are missing (state
`MISSING_METADATA`). Setting them flips it to `READY_TO_SUBMIT`.

```ruby
iid = body(rc.get("v1/apps/#{app_id}/inAppPurchasesV2", {limit:200}))["data"]
        .find { |p| p.dig("attributes","productId") == PID }["id"]

iap  = body(rc.get("v2/inAppPurchases/#{iid}"))
locs = body(rc.get(iap.dig("data","relationships","inAppPurchaseLocalizations","links","related")
                      .sub("https://api.appstoreconnect.apple.com/","")))["data"]

locales.each do |loc|
  name = File.read("#{iap_dir}/#{loc}/display_name.txt").strip
  desc = File.read("#{iap_dir}/#{loc}/description.txt").strip
  # never the APPROVED record — see "An approved product" above
  if (m = locs.find { |x| x.dig("attributes","locale") == loc &&
                          !%w[APPROVED WAITING_FOR_REVIEW].include?(x.dig("attributes","state")) })
    rc.patch("v1/inAppPurchaseLocalizations/#{m['id']}",
      {data:{type:"inAppPurchaseLocalizations", id:m['id'], attributes:{name:name, description:desc}}})
  else
    rc.post("v1/inAppPurchaseLocalizations",
      {data:{type:"inAppPurchaseLocalizations",
             attributes:{locale:loc, name:name, description:desc},
             relationships:{inAppPurchaseV2:{data:{type:"inAppPurchases", id:iid}}}}})
  end
end

rc.patch("v2/inAppPurchases/#{iid}",
  {data:{type:"inAppPurchases", id:iid, attributes:{reviewNote: File.read("#{iap_dir}/review/notes.txt").strip}}})
```

A ready-to-run version is `scripts/provision_iap.rb`, which also creates the product,
sets the price and attaches the reviewer screenshot.

## Rules
- **The reviewer screenshot is mandatory** — a product without it can't be
  submitted. Check its `assetDeliveryState`; if missing, upload it (reserve→commit)
  before relying on `READY_TO_SUBMIT`. If neither the hub nor ASC has one, stop and
  report it (same verify-or-block gate as the metadata sync).
- **Don't submit the IAP standalone for a metadata push.** Setting localization +
  review note + price + screenshot moves it to `READY_TO_SUBMIT`; it then ships
  **attached to the next app-version submission** (`ship-apple-app`'s job).
- **Confirm before writing** — creating/patching IAPs is outward-facing.
- **Never invent copy or prices** — everything traces to the hub; missing → fill it
  in `store-metadata-writer` / `app-store-metadata`, then re-run.
- **Read before you write** — price schedule and reviewer screenshot are often
  already set in ASC; GET the IAP's relationships first and skip what's done.
- **Price points are paged, 200 at a time, cheapest first** — a USA price above about
  $24.49 is not on the first page. Page through, but not by following `links.next` as
  a path: the tunes client drops the query string, so page two comes back without
  `filter[territory]` and the same cursor repeats forever. Take `cursor` out of the
  next link and send it as a param together with `filter[territory]` and `limit`, and
  cap the number of pages. `provision_iap.rb` does this.

## Running `provision_iap.rb`

Read with step 4 of the skill.

It owns the whole lifecycle in one idempotent pass — **create → localizations (every
locale dir in the hub) → review note → price → availability → reviewer screenshot** —
and reports "already set" per step instead of rewriting, so it is safe to re-run
after a partial failure. `--mirror-from <other-product-id>` copies a sibling
product's territory set rather than every territory Apple lists; `--territory`,
`--type`, `--no-price`, `--no-screenshot`, `--locales` narrow it. Price comes from
the hub `price.txt` (first `NN.NN` found), matched against the product's own price
points, every page of them — price-point ids are per-product, so a sibling's id is not
reusable. The reference name and type of a product it creates come from `product.txt`'s
`reference_name:` and `type:` lines (`--type` overrides). A `product.txt` without a
`reference_name:` line stops the creation and says so: `store-metadata-writer` (or
`app-store-metadata`) writes the file.

**Changing the text of an APPROVED product** works through a draft, not in place. Once a
product is approved, each locale can hold **two** localization records: the approved one,
read-only, and a `PREPARE_FOR_SUBMISSION` draft beside it inside a newer
`inAppPurchaseVersion`. PATCHing the approved record fails with *"Cannot edit
InAppPurchaseLocalization when it is in ACTIVE state"*. The script compares against and
writes to the draft; a locale whose approved text already matches the hub is left alone.
When the text changed and **no draft version is open**, it stops and says so —
`--open-version` opens one (`POST v1/inAppPurchaseVersions`), and the drafts then ship with
the next app-version submission. Opening a version is outward-facing: confirm it with the
owner first. First seen 2026-11-09.
