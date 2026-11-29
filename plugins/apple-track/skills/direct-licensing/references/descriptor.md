# The hub's descriptor: `licensing.json`

This skill is published, so it names nothing of any one installation: no address, no
id, no folder layout. What it needs to know about yours is in one file at the root of
the hub, `licensing.json`, which the script reads and the hub's own repo keeps private.

It holds **where things are, never the things themselves**: a path to a token file, not
the token.

```json
{
  "prices": "prices.json",
  "notes": "<the hub's own account of its licensing, a Markdown file>",
  "config_generator": "<the script that writes an app's LicenseConfig.swift>",
  "catalogue": "<the Markdown table of Paddle product and price ids>",
  "store": {
    "page": "<the store page's HTML file, relative to $SITE>",
    "url": "https://<the store's address>/"
  },
  "server": {
    "production": {
      "admin_token": "<file under $KEYS_ROOT>",
      "access_token_file": "<JSON with client_id and client_secret, when the admin page is behind Cloudflare Access>"
    },
    "test_keys": "<file under $KEYS_ROOT>"
  },
  "paddle": {
    "api_key": "<file under $KEYS_ROOT>",
    "tax_category": "standard",
    "price_defaults": { "quantity": { "minimum": 1, "maximum": 1 } }
  }
}
```

| Field | Relative to | Used for |
|---|---|---|
| `prices` | the hub | each app's `direct` price, `ls_product_id` and `store_slug`; default `prices.json` |
| `notes` | the hub | read at step 0; updated when an app is added |
| `config_generator` | the hub | step 6, and `check`. It takes `<slug>`, and `--out`, `--check` or `--license-server` |
| `catalogue` | the hub | `check` looks for each product's `pro_…` and `pri_…` in it |
| `store.page` | `$SITE` | `check` reads the price list from it |
| `store.url` | — | the Buy link is this address with `?product=<store slug>` |
| `server.production.admin_token` | `$KEYS_ROOT` | reading the product list; `create-server` |
| `server.production.access_token_file` | `$KEYS_ROOT` | only where the admin page sits behind Access |
| `server.production.admin_url` | — | optional; default is production's `url` in the server repo's `install/kit.config.json` |
| `server.test_keys` | `$KEYS_ROOT` | where the test keys the owner issued are kept (skill step 9) |
| `server.staging` | `$KEYS_ROOT` | optional, same fields as `production`; read only by `check --staging` |
| `paddle.api_key` | `$KEYS_ROOT` | `check` (read) and `create-paddle` (write). `PADDLE_API_KEY` in the environment overrides it |
| `paddle.tax_category` | — | sent when a product is created; default `standard` |
| `paddle.price_defaults` | — | merged into a new price's request, e.g. the account's usual quantity limits |

A field left out is a place the check reports as NOT CHECKED, not an error.

## The store slug in the prices file

Each app's entry in the prices file may carry `"store_slug"`: the `id` of its row on
the store page, which is what the app's Buy link ends with (`?product=<store slug>`).
It is not always the hub slug, and until it is written here it exists only inside the
site and inside the app, where nothing can compare the two. The check reads it:

- a store row matched by its price whose `id` differs from `store_slug` is a
  disagreement;
- an entry with a row and no `store_slug` is a note, not a failure, so a hub written
  before the field existed stays in step;
- with `--link-source`, the app's link must end in `store_slug` (or, where the field is
  absent, in the one matched row's `id`) and open `store.url`.

A prices file whose own verifier rejects unknown fields needs that verifier taught the
field first; that is a change in the hub, made there.

## The Paddle key

Paddle → Developer Tools → Authentication → API keys. `product.read` and `price.read`
are enough for `check`; `product.write` and `price.write` are needed only for
`create-paddle`. Keys expire (a year at most): record the date where the owner will see
it. It is a separate key from the one the licence server holds to read a buyer's email,
and the two should stay separate, so that the server's key cannot change the catalogue.
The owner creates it and saves it to the file named above; the agent never sees it
typed.

## The store page

`check` reads the price list out of the store page's HTML. Each product is one list
item of this shape, and the till on that page reads the same item, so nothing about a
product is written twice:

```html
<li class="price-row" id="<store slug>" data-price="pri_…" data-icon="<icon path>">
  <h3><a href="<the product's own page>">Product name</a></h3>
  <span class="price-amount">$0.00</span>
  <p>One line on what the licence covers.</p>
  <a class="price-buy" href="./?product=<store slug>">Buy</a>
</li>
```

The script matches a row to a product by `data-price`, and compares `price-amount` to
the prices file. A store page built another way is reported as having no row; adapt the
page or accept that this place stays unchecked.

## What the check compares

For each app with a `direct` price or an `ls_product_id` in the prices file:

| Place | Must hold |
|---|---|
| prices file | both `direct` and `ls_product_id` |
| production server | a product with that `ls_product_id`, naming a `pro_…` |
| Paddle | that `pro_…`, active, with exactly one active one-time USD price equal to `direct` |
| catalogue | the `pro_…` and the `pri_…` |
| store page | a row for the `pri_…`, showing the same amount, its `id` equal to `store_slug` where one is recorded |
| the app's source (`--link-source`) | a Buy link that is `store.url` with `?product=<store slug>` |
| config generator | writes a file for the slug; with `--config`, the committed file matches |

When Paddle cannot be read, the price id is taken from the catalogue's own row so the
store page can still be checked, and the output says so. After the apps, it lists
products on the server that no app names, and Paddle products tied to no server product.

`check --staging` also looks for each product on a staging server, for an installation
that keeps one in use. Each server allocates its own product ids, so a product made on
both can come out with two numbers; that is one reason this flow uses production alone.
