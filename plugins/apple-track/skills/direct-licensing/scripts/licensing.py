#!/usr/bin/env python3
"""licensing.py — is a paid direct build's product the same everywhere it is written?

A direct licence is one product written in five places: the hub's prices.json, Paddle's
catalogue, the production licence server, the store page that opens the checkout, and
the LicenseConfig.swift an app commits. Nothing keeps them together.

Everything here works against the PRODUCTION licence server: it is where a sale becomes
a key. A second (staging) server is looked at only when asked, with --staging.

    licensing.py check [slug ...] [--config <LicenseConfig.swift>] [--link-source <file>] [--staging]
        Read-only. Compares every place for each app that sells a direct licence (or
        only the slugs named). Exit 0 in step, 1 on a disagreement, 2 on bad input.
        A place it could not read is reported as NOT CHECKED, never as in step.
        --link-source names the app's source file that holds its Buy link (with one
        slug): the link must be the store's address with ?product=<the app's store slug>.

    licensing.py plan <slug> [--limit N] [--name "<product name>"]
        Read-only. Prints exactly what `create-paddle` and `create-server` would send.
        It is the one way to see both requests before the Paddle product exists:
        `create-server` needs the pro_… id even to print.

    licensing.py create-paddle <slug> [--name ...] [--apply]
        Creates the product and its one-time USD price in Paddle. Without --apply it
        only prints the two requests.

    licensing.py create-server <slug> --paddle-product pro_... [--limit N] [--name ...]
                               [--env staging] [--apply]
        Creates the product on the production licence server, which allocates the
        product id an app checks. Without --apply it only prints the request.

The two `create-*` commands change a live system. They are run with --apply only after
the owner has seen the printed plan and said yes to that one call. Neither sets or changes a price that already exists, and
neither touches a product that is already there: each refuses when it finds one.

Where things are comes from the hub's descriptor, `$APP_HUB/licensing.json` (see the
skill's references/descriptor.md). Secrets are read from files it names under
$KEYS_ROOT, sent only to the host they belong to, and never printed.
"""
import argparse, json, os, re, subprocess, sys, urllib.error, urllib.parse, urllib.request

UA = "direct-licensing-skill/1"
PADDLE = {"live": "https://api.paddle.com", "sandbox": "https://sandbox-api.paddle.com"}


class Skip(Exception):
    """A place that could not be read. Reported as NOT CHECKED."""


def die(msg, code=2):
    print(f"licensing: {msg}", file=sys.stderr)
    sys.exit(code)


def env_dir(name):
    path = os.environ.get(name)
    return path if path and os.path.isdir(path) else None


def load_json(path, what):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError) as e:
        die(f"cannot read {what} ({path}): {e}")


class Setup:
    """The hub, its descriptor, and what the descriptor points at."""

    def __init__(self):
        self.hub = env_dir("APP_HUB") or die("$APP_HUB is not set, or is not a folder: there is no prices.json to read")
        self.keys = env_dir("KEYS_ROOT")
        self.site = env_dir("SITE")
        self.server_repo = env_dir("LICENSE_SERVER")
        d_path = os.path.join(self.hub, "licensing.json")
        self.d = load_json(d_path, "the hub's descriptor") if os.path.isfile(d_path) else {}
        self.prices = load_json(os.path.join(self.hub, self.d.get("prices", "prices.json")), "prices.json")

    def hub_file(self, key):
        rel = self.d.get(key)
        return os.path.join(self.hub, rel) if rel else None

    def secret(self, rel, what):
        if not rel:
            raise Skip(f"the descriptor names no {what}")
        if not self.keys:
            raise Skip(f"$KEYS_ROOT is not set, so the {what} cannot be read")
        path = os.path.join(self.keys, rel)
        try:
            with open(path, encoding="utf-8") as f:
                return f.read().strip()
        except OSError:
            raise Skip(f"no {what} at $KEYS_ROOT/{rel}")

    def app(self, slug):
        a = self.prices.get("apps", {}).get(slug)
        return a if a is not None else die(f"no app {slug!r} in prices.json")

    def server_url(self, env):
        override = self.d.get("server", {}).get(env, {}).get("admin_url")
        if override:
            return override.rstrip("/")
        if not self.server_repo:
            raise Skip("$LICENSE_SERVER is not set, so the server's address is unknown")
        kit = load_json(os.path.join(self.server_repo, "install", "kit.config.json"), "the server's kit.config.json")
        url = kit.get(env, {}).get("url")
        if not url or not url.startswith("https://"):
            raise Skip(f"kit.config.json has no https url for {env}")
        return url.rstrip("/")

    def server_headers(self, env):
        s = self.d.get("server", {}).get(env, {})
        h = {"Authorization": "Bearer " + self.secret(s.get("admin_token"), f"{env} admin token"),
             "User-Agent": UA, "Accept": "application/json"}
        if s.get("access_token_file"):
            try:
                tok = json.loads(self.secret(s["access_token_file"], f"{env} Access service token"))
                h["CF-Access-Client-Id"], h["CF-Access-Client-Secret"] = tok["client_id"], tok["client_secret"]
            except (ValueError, KeyError):
                raise Skip(f"the {env} Access service token file is not the JSON it should be")
        return h

    def paddle(self):
        p = self.d.get("paddle", {})
        key = os.environ.get("PADDLE_API_KEY") or self.secret(p.get("api_key"), "Paddle API key")
        base = PADDLE["sandbox" if "_sdbx_" in key else "live"]
        return base, {"Authorization": "Bearer " + key, "Paddle-Version": "1", "User-Agent": UA,
                      "Accept": "application/json"}


def http(method, url, headers, body=None):
    """(status, parsed JSON or None). A network failure is a Skip, an HTTP error an answer."""
    data = None
    headers = dict(headers)
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            status, raw = r.status, r.read()
    except urllib.error.HTTPError as e:
        status, raw = e.code, e.read()
    except (urllib.error.URLError, OSError) as e:
        raise Skip(f"no answer from {urllib.parse.urlsplit(url).netloc}: {getattr(e, 'reason', e)}")
    try:
        return status, json.loads(raw) if raw else None
    except ValueError:
        return status, None


# ── reading each place ─────────────────────────────────────────────────────────────

def server_products(setup, env):
    status, body = http("GET", setup.server_url(env) + "/admin/api/products", setup.server_headers(env))
    if status != 200 or not isinstance(body, dict) or "products" not in body:
        raise Skip(f"{env} server answered {status} to the product list (token, or Access, refused?)")
    return body["products"]


def paddle_products(setup):
    """{pro_id: product with its prices}, active ones."""
    base, headers = setup.paddle()
    out, url = {}, base + "/products?include=prices&per_page=200&status=active"
    while url:
        status, body = http("GET", url, headers)
        if status == 403:
            raise Skip("the Paddle key may not read products (it needs product.read and price.read)")
        if status != 200 or not isinstance(body, dict):
            raise Skip(f"Paddle answered {status} to the product list")
        for p in body.get("data", []):
            out[p["id"]] = p
        page = body.get("meta", {}).get("pagination", {})
        url = page.get("next") if page.get("has_more") else None
    return out


ROW = re.compile(r'<li\b[^>]*class="[^"]*\bprice-row\b[^"]*"[^>]*>.*?</li>', re.S)


LINK = re.compile(r"""(https?://[^\s"'<>\\]+?)\?product=([A-Za-z0-9_-]+)""")


def buy_links(path):
    """[(address, store slug)] for every checkout link written in an app's source file."""
    try:
        with open(path, encoding="utf-8") as f:
            return LINK.findall(f.read())
    except OSError as e:
        die(f"cannot read --link-source ({path}): {e}")


def store_rows(setup):
    """{pri_id: {"slug", "amount"}} from the store page's price list."""
    rel = setup.d.get("store", {}).get("page")
    if not rel:
        raise Skip("the descriptor names no store page")
    if not setup.site:
        raise Skip("$SITE is not set, so the store page cannot be read")
    try:
        html = open(os.path.join(setup.site, rel), encoding="utf-8").read()
    except OSError as e:
        raise Skip(f"cannot read the store page: {e}")
    rows = {}
    for m in ROW.finditer(html):
        row = m.group(0)
        head = row[: row.index(">") + 1]
        price = re.search(r'data-price="(pri_[a-z0-9]+)"', head)
        slug = re.search(r'\bid="([a-z0-9-]+)"', head)
        amount = re.search(r'class="price-amount"[^>]*>\s*\$?([0-9]+(?:\.[0-9]{2})?)', row)
        if price and slug:
            rows[price.group(1)] = {"slug": slug.group(1), "amount": amount.group(1) if amount else None}
    return rows


def cents(price):
    whole, _, frac = str(price).partition(".")
    return int(whole) * 100 + int((frac + "00")[:2])


def one_time_usd(product):
    return [p for p in product.get("prices", [])
            if p.get("status") == "active" and not p.get("billing_cycle")
            and p.get("unit_price", {}).get("currency_code") == "USD"]


# ── check ──────────────────────────────────────────────────────────────────────────

def check(setup, slugs, config, staging=False, link_source=None):
    apps = setup.prices.get("apps", {})
    named = bool(slugs)
    slugs = slugs or [s for s, a in apps.items() if a.get("direct") or a.get("ls_product_id")]
    for s in slugs:
        setup.app(s)
    if link_source and len(slugs) != 1:
        die("--link-source is one app's file: name exactly one slug with it")
    links = buy_links(link_source) if link_source else None

    places, skipped = {}, []
    readers = [("production", lambda: server_products(setup, "production")),
               ("paddle", lambda: paddle_products(setup)),
               ("store", lambda: store_rows(setup))]
    if staging:
        readers.insert(1, ("staging", lambda: server_products(setup, "staging")))
    for name, read in readers:
        try:
            places[name] = read()
        except Skip as e:
            skipped.append(f"{name}: {e}")
    catalogue = None
    cat_path = setup.hub_file("catalogue")
    if cat_path and os.path.isfile(cat_path):
        catalogue = open(cat_path, encoding="utf-8").read()
    else:
        skipped.append("catalogue: the descriptor names none, or it is not there")
    generator = setup.hub_file("config_generator")
    if not (generator and os.path.isfile(generator)):
        skipped.append("config generator: the descriptor names none, or it is not there")
        generator = None

    bad = 0
    for slug in slugs:
        a = apps[slug]
        problems, notes = [], []
        direct, pid = a.get("direct"), a.get("ls_product_id")
        if not direct and not pid:
            print(f"· {slug}: sells no direct licence (no `direct`, no `ls_product_id`)")
            if named:
                bad += 1
            continue
        if not direct:
            problems.append("prices.json has an `ls_product_id` and no `direct` price")
        if not pid:
            problems.append("prices.json has a `direct` price and no `ls_product_id`: no config can be generated")
        pid = int(pid) if pid else None

        pro = None
        if pid and "production" in places:
            mine = [p for p in places["production"] if p.get("ls_product_id") == pid]
            if not mine:
                problems.append(f"production server has no product with id {pid}")
            else:
                pro = mine[0].get("provider_product_id")
                notes.append(f"production: \"{mine[0].get('name')}\", limit {mine[0].get('default_activation_limit')}")
                if not pro:
                    problems.append("production product names no id at the payment provider: a paid order would issue no key")
                elif not str(pro).startswith("pro_"):
                    notes.append(f"its id at the payment provider is not a Paddle product ({pro})")
                    pro = None
        if pid and "staging" in places:
            mine = [p for p in places["staging"] if p.get("ls_product_id") == pid]
            if not mine:
                same = [p for p in places["staging"] if "production" in places and any(
                    q.get("ls_product_id") == pid and q.get("name") == p.get("name") for q in places["production"])]
                problems.append(f"staging server has no product with id {pid}" + (
                    f" (a product of the same name has id {same[0].get('ls_product_id')}: the two servers allocated different ids)"
                    if same else ""))

        price_ids, row_slugs = [], set()
        if pro and "paddle" in places:
            product = places["paddle"].get(pro)
            if not product:
                problems.append(f"Paddle has no active product {pro}")
            else:
                prices = one_time_usd(product)
                price_ids = [p["id"] for p in prices]
                if len(prices) != 1:
                    problems.append(f"Paddle product {pro} has {len(prices)} active one-time USD prices, not one")
                elif direct and int(prices[0]["unit_price"]["amount"]) != cents(direct):
                    problems.append(f"Paddle charges {int(prices[0]['unit_price']['amount']) / 100:.2f}, prices.json says {direct}")
                tagged = (product.get("custom_data") or {}).get("ls_product_id")
                if tagged is not None and str(tagged) != str(pid):
                    problems.append(f"Paddle product's custom data names product {tagged}, not {pid}")
        if catalogue is not None and pro and pro not in catalogue:
            problems.append(f"the catalogue has no row for {pro}")
        if catalogue is not None and pro and "paddle" not in places:
            # Paddle was not read: follow the catalogue's own row to the price, and say so.
            line = next((l for l in catalogue.splitlines() if pro in l), "")
            price_ids = re.findall(r"pri_[a-z0-9]+", line)
            if price_ids:
                notes.append("price id taken from the catalogue, not from Paddle")
        for pri in price_ids:
            if catalogue is not None and pri not in catalogue:
                problems.append(f"the catalogue does not name the price {pri}")
            if "store" in places:
                row = places["store"].get(pri)
                if not row:
                    problems.append(f"the store page has no row for the price {pri}: there is no Buy link")
                else:
                    notes.append(f"store: ?product={row['slug']}")
                    row_slugs.add(row["slug"])
                    if direct and row["amount"] and cents(row["amount"]) != cents(direct):
                        problems.append(f"the store page shows {row['amount']}, prices.json says {direct}")

        # The store slug: the row's `id`, and what the app's Buy link ends with. The prices
        # file is the one place that can say it before the row exists.
        recorded = a.get("store_slug")
        if recorded:
            if row_slugs and recorded not in row_slugs:
                problems.append(f"prices.json says `store_slug` {recorded}, the store row's id is {', '.join(sorted(row_slugs))}")
            elif not row_slugs and "store" in places:
                taken = [pri for pri, r in places["store"].items() if r["slug"] == recorded]
                notes.append(f"a store row with id {recorded} exists (price {taken[0]}), not matched to this product's price"
                             if taken else f"the store page has no row with id {recorded} yet: the Buy link shows no product")
        elif row_slugs:
            notes.append("prices.json records no `store_slug`: add it, so the Buy link can be checked before and after the row")
        if links is not None:
            expected = recorded or (sorted(row_slugs)[0] if len(row_slugs) == 1 else None)
            store_url = (setup.d.get("store", {}).get("url") or "").rstrip("/")
            if not links:
                problems.append(f"{link_source} holds no link ending in ?product=<store slug>")
            elif not expected:
                problems.append("the Buy link cannot be checked: prices.json records no `store_slug` and no store row was matched")
            for address, link_slug in links or []:
                if expected and link_slug != expected:
                    problems.append(f"the app's Buy link says ?product={link_slug}, the store slug is {expected}")
                if store_url and address.rstrip("/") != store_url:
                    problems.append("the app's Buy link does not open the store address the descriptor names")
            if links and not store_url:
                notes.append("the descriptor names no store address, so only the slug of the Buy link was compared")

        if generator and pid:
            args = [sys.executable, generator, slug]
            if setup.server_repo:
                args += ["--license-server", setup.server_repo]
            if config and len(slugs) == 1:
                args += ["--check", config]
            r = subprocess.run(args, capture_output=True, text=True)
            if r.returncode == 1:
                problems.append(f"{config} no longer matches its sources: regenerate it")
            elif r.returncode != 0:
                problems.append("the config generator refuses: " + r.stderr.strip().splitlines()[-1])

        mark = "✗" if problems else "✓"
        print(f"{mark} {slug}: product {pid or '—'}, direct {direct or '—'}" + (f", {pro}" if pro else ""))
        for n in notes:
            print(f"    {n}")
        for p in problems:
            print(f"    ✗ {p}")
        bad += bool(problems)

    # What a server holds that no app in prices.json names: a product made and never recorded.
    known = {int(x["ls_product_id"]) for x in apps.values() if x.get("ls_product_id")}
    if not named:
        for env in ("production", "staging"):
            for p in places.get(env, []):
                if p.get("ls_product_id") not in known and (env == "production" or p.get("provider_product_id")):
                    print(f"· on {env}, in no prices.json entry: \"{p.get('name')}\""
                          f"{' / ' + p['variant_name'] if p.get('variant_name') else ''}, product {p.get('ls_product_id')}"
                          f"{', ' + p['provider_product_id'] if p.get('provider_product_id') else ''}")
        tied = {p.get("provider_product_id") for p in places.get("production", [])}
        for pro_id, p in places.get("paddle", {}).items():
            if pro_id not in tied:
                print(f"· in Paddle, tied to no product on the production server: \"{p.get('name')}\", {pro_id}")

    if skipped:
        print("\nNOT CHECKED — these places could not be read, so nothing above vouches for them:")
        for s in skipped:
            print(f"    · {s}")
    print(f"\n{len(slugs) - bad} of {len(slugs)} in step" + (", with places unread" if skipped else "") + ".")
    return 1 if bad else 0


# ── plan and create ────────────────────────────────────────────────────────────────

def product_name(setup, slug, name):
    return name or setup.app(slug).get("name") or slug


def paddle_requests(setup, slug, name):
    a = setup.app(slug)
    if not a.get("direct"):
        die(f"prices.json has no `direct` price for {slug}: the owner decides it first")
    name = product_name(setup, slug, name)
    cfg = setup.d.get("paddle", {})
    product = {"name": name, "tax_category": cfg.get("tax_category", "standard")}
    price = {"description": f"{name} — one-time licence", "unit_price": {"amount": str(cents(a["direct"])), "currency_code": "USD"},
             "tax_mode": "account_setting"}
    price.update(cfg.get("price_defaults") or {})      # e.g. the account's usual quantity limits
    return name, product, price


def server_request(setup, slug, name, limit, pro):
    if not re.fullmatch(r"pro_[a-z0-9]{20,40}", pro or ""):
        die("--paddle-product must be the Paddle product id (pro_…), not the price id")
    return {"name": product_name(setup, slug, name), "default_activation_limit": limit, "provider_product_id": pro}


def plan(setup, a):
    name, product, price = paddle_requests(setup, a.slug, a.name)
    print(f"Paddle  POST /products  {json.dumps(product, ensure_ascii=False)}")
    print(f"Paddle  POST /prices    {json.dumps(dict(price, product_id='<the new pro_…>'), ensure_ascii=False)}")
    print(f"server  POST /admin/api/products  "
          f"{json.dumps({'name': name, 'default_activation_limit': a.limit, 'provider_product_id': '<the new pro_…>'}, ensure_ascii=False)}")
    print("\nThe server answers with ls_product_id and ls_variant_id: the first goes into prices.json.")
    return 0


def create_paddle(setup, a):
    name, product, price = paddle_requests(setup, a.slug, a.name)
    try:
        base, headers = setup.paddle()
        existing = [p for p in paddle_products(setup).values() if p.get("name", "").strip().lower() == name.lower()]
    except Skip as e:
        die(str(e))
    if existing:
        die(f"Paddle already has an active product named \"{name}\" ({existing[0]['id']}): nothing created", 1)
    print(f"{base}\n  POST /products  {json.dumps(product, ensure_ascii=False)}\n  POST /prices    {json.dumps(price, ensure_ascii=False)}")
    if not a.apply:
        print("\nNothing sent. Show this to the owner; with their yes for this call, run it again with --apply.")
        return 0
    try:
        status, body = http("POST", base + "/products", headers, product)
        if status != 201:
            die(f"Paddle refused the product ({status}): {json.dumps(body)[:300]}", 1)
        pro = body["data"]["id"]
        status, body = http("POST", base + "/prices", headers, dict(price, product_id=pro))
    except Skip as e:
        die(str(e), 1)
    if status != 201:
        die(f"the product {pro} was created, but Paddle refused the price ({status}): {json.dumps(body)[:300]}. "
            "Do not run this again: add the price to that product.", 1)
    print(f"\ncreated  product {pro}  price {body['data']['id']}")
    return 0


def create_server(setup, a):
    body = server_request(setup, a.slug, a.name, a.limit, a.paddle_product)
    try:
        url, headers = setup.server_url(a.env), setup.server_headers(a.env)
        existing = [p for p in server_products(setup, a.env)
                    if p.get("provider_product_id") == body["provider_product_id"] or p.get("name") == body["name"]]
    except Skip as e:
        die(str(e))
    if existing:
        die(f"the {a.env} server already has \"{existing[0]['name']}\" (product id {existing[0]['ls_product_id']}): nothing created", 1)
    print(f"{a.env}: {url}\n  POST /admin/api/products  {json.dumps(body, ensure_ascii=False)}")
    if not a.apply:
        print("\nNothing sent. Show this to the owner; with their yes for this call, run it again with --apply.")
        return 0
    try:
        status, answer = http("POST", url + "/admin/api/products", dict(headers, **{"X-Admin-Request": "1"}), body)
    except Skip as e:
        die(str(e), 1)
    if status != 200 or not (answer or {}).get("ok"):
        die(f"the {a.env} server refused ({status}): {json.dumps(answer)[:300]}", 1)
    print(f"\ncreated on {a.env}:  ls_product_id {answer['ls_product_id']}  ls_variant_id {answer['ls_variant_id']}")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter,
                                 epilog=__doc__.split("\n", 2)[2])
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check", help="read-only: compare every place")
    c.add_argument("slugs", nargs="*")
    c.add_argument("--config", help="an app's committed LicenseConfig.swift (with one slug)")
    c.add_argument("--link-source", help="the app's source file that holds its Buy link (with one slug)")
    c.add_argument("--staging", action="store_true", help="also compare a staging server's products")
    for name, help_ in (("plan", "read-only: what the create commands would send"),
                        ("create-paddle", "the Paddle product and price"),
                        ("create-server", "the product on the licence server")):
        p = sub.add_parser(name, help=help_)
        p.add_argument("slug")
        p.add_argument("--name", help="the product's name (default: the app's name in prices.json)")
        if name != "create-paddle":
            p.add_argument("--limit", type=int, default=3, help="Macs one key may run on (default 3)")
        if name == "create-server":
            p.add_argument("--env", default="production", choices=("production", "staging"),
                           help="default production; staging only when the owner keeps one in use")
            p.add_argument("--paddle-product", required=True)
        if name != "plan":
            p.add_argument("--apply", action="store_true", help="send it (only with the owner's yes for this call)")
    a = ap.parse_args()
    setup = Setup()
    if a.cmd == "check":
        return check(setup, a.slugs, a.config, a.staging, a.link_source)
    return {"plan": plan, "create-paddle": create_paddle, "create-server": create_server}[a.cmd](setup, a)


if __name__ == "__main__":
    sys.exit(main())
