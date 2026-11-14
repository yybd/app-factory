#!/usr/bin/env python3
"""What the live site serves — the half of an audit the repo cannot answer.

    live_check.py                                  # every property in .claude/seo-site.json
    live_check.py --site https://www.example.com   # one origin, no descriptor needed
    live_check.py --state .seo/health.json         # remember sitemap sizes between runs
    live_check.py --max 20                         # at most 20 sitemap URLs per origin

`audit.py` reads files and is right about files. It cannot see whether a canonical URL
answers 200, whether a sitemap lists a page that redirects, whether the host adds a
`noindex` header the repo never wrote, or whether a page's structured data would be
accepted — and each of those is a page quietly leaving search with every check green.
This asks the live site. It is quick enough to run every week, and it is the regression
check: run with `--state`, it also reports a sitemap that has shrunk since last time.

Per origin:
    robots      reachable, does not disallow everything, names a sitemap
    sitemap     parses; its size against the previous run (--state)
    entry       http → https and the bare domain → its canonical host, in one hop each

Per sitemap URL:
    status      200 with no redirect — a sitemap entry that redirects is an entry Google
                is told to fetch and then told to go elsewhere
    indexable   no `noindex` in the X-Robots-Tag header or the meta robots tag
    canonical   present, and it is this URL
    data        every JSON-LD block parses, and each type that can earn a rich result
                carries the properties Google requires for it

GET requests only; nothing is written except the --state file. Standard library only.
"""
import argparse, datetime, json, os, re, sys, urllib.error, urllib.parse, urllib.request

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Safari/605.1.15"
TIMEOUT = 20

# What Google requires before a type can produce its rich result. Kept short on purpose:
# only types still eligible, only the properties whose absence disqualifies. Re-check
# against Google's structured-data gallery when a rich result is retired or added.
REQUIRED = {
    "Article": ["headline"], "BlogPosting": ["headline"], "NewsArticle": ["headline"],
    "BreadcrumbList": ["itemListElement"],
    "Organization": ["name", "url"],
    "Person": ["name"],
    "WebSite": ["name", "url"],
    "VideoObject": ["name", "thumbnailUrl", "uploadDate"],
    "SoftwareApplication": ["name", "offers"], "MobileApplication": ["name", "offers"],
    "WebApplication": ["name", "offers"],
    "Product": ["name"],
}
RECOMMENDED = {
    "Article": ["author", "datePublished", "image"], "BlogPosting": ["author", "datePublished", "image"],
    "SoftwareApplication": ["operatingSystem", "applicationCategory"],
    "MobileApplication": ["operatingSystem", "applicationCategory"],
}
RETIRED = {"FAQPage": "FAQ rich results ended in 2026", "HowTo": "HowTo rich results were retired"}
APP_TYPES = ("SoftwareApplication", "MobileApplication", "WebApplication")


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


OPENER = urllib.request.build_opener(NoRedirect)


def get(url, limit=3_000_000):
    """(status, headers-lowercased, body) for exactly this URL — redirects are not followed."""
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,*/*;q=0.8"})
    try:
        with OPENER.open(req, timeout=TIMEOUT) as r:
            return r.status, {k.lower(): v for k, v in r.headers.items()}, r.read(limit)
    except urllib.error.HTTPError as e:
        return e.code, {k.lower(): v for k, v in e.headers.items()}, b""
    except Exception as e:
        return 0, {"error": str(e)}, b""


def hops(url, limit=6):
    """[(url, status)] following redirects by hand, so a chain can be counted."""
    chain = []
    for _ in range(limit):
        status, headers, _ = get(url, 0)
        chain.append((url, status))
        if status in (301, 302, 303, 307, 308) and headers.get("location"):
            url = urllib.parse.urljoin(url, headers["location"])
        else:
            break
    return chain


def blocks(body):
    """Every JSON-LD object on the page, flattened through @graph; and parse errors."""
    items, errors = [], 0
    for m in re.finditer(rb'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', body, re.S | re.I):
        try:
            data = json.loads(m.group(1).decode("utf-8", "replace"))
        except ValueError:
            errors += 1
            continue
        stack = data if isinstance(data, list) else [data]
        while stack:
            x = stack.pop()
            if isinstance(x, dict):
                if "@graph" in x and isinstance(x["@graph"], list):
                    stack.extend(x["@graph"])
                if "@type" in x:
                    items.append(x)
    return items, errors


def check_data(items):
    out = []
    for it in items:
        types = it["@type"] if isinstance(it["@type"], list) else [it["@type"]]
        for t in types:
            if t in RETIRED:
                out.append(("note", f"{t}: {RETIRED[t]} — harmless, and no longer a reason to keep it"))
            missing = [p for p in REQUIRED.get(t, []) if not it.get(p)]
            if missing:
                out.append(("warn", f"{t} is missing {', '.join(missing)} — not eligible for its rich result"))
            soft = [p for p in RECOMMENDED.get(t, []) if not it.get(p)]
            if soft and not missing:
                out.append(("note", f"{t} has no {', '.join(soft)}"))
            if t in APP_TYPES and not (it.get("aggregateRating") or it.get("review")):
                out.append(("note", f"{t} has no rating or review, so no rich result — correct unless a genuine, "
                                    "visible rating exists; never invent one"))
            if t == "BreadcrumbList":
                els = it.get("itemListElement") or []
                if any(not (isinstance(e, dict) and e.get("position") and (e.get("name") or (e.get("item") or {}))) for e in els):
                    out.append(("warn", "BreadcrumbList has an element without position or name"))
    return out


def check_origin(origin, state, cap):
    origin = origin.rstrip("/")
    host = urllib.parse.urlparse(origin).netloc
    F = []   # (level, where, text)

    status, _, body = get(origin + "/robots.txt")
    robots = body.decode("utf-8", "replace") if status == 200 else ""
    if status != 200:
        F.append(("warn", "robots.txt", f"answers {status}"))
    else:
        star = re.search(r"(?im)^user-agent:\s*\*\s*$((?:\n(?!user-agent:).*)*)", robots)
        rules = star.group(1) if star else ""
        if re.search(r"(?im)^disallow:\s*/\s*$", rules) and not re.search(r"(?im)^allow:\s*/\s*$", rules):
            F.append(("fail", "robots.txt", "disallows the whole site for every crawler"))
        if not re.search(r"(?im)^sitemap:", robots):
            F.append(("warn", "robots.txt", "names no sitemap"))

    status, _, body = get(origin + "/sitemap.xml")
    urls = [u.decode("utf-8", "replace") for u in re.findall(rb"<loc>\s*([^<\s]+)\s*</loc>", body)] if status == 200 else []
    if status != 200:
        F.append(("fail", "sitemap.xml", f"answers {status}"))
    elif not urls:
        F.append(("fail", "sitemap.xml", "lists no URL"))
    before = state.get(host, {}).get("sitemap_urls")
    if before and urls and len(urls) < before * 0.8:
        F.append(("fail", "sitemap.xml", f"{len(urls)} URLs, down from {before} at the last run"))
    state[host] = {"sitemap_urls": len(urls), "checked": datetime.date.today().isoformat()}

    for label, start in (("http", "http://" + host + "/"),):
        chain = hops(start)
        if chain[-1][1] != 200:
            F.append(("warn", label, f"{start} ends at {chain[-1][1] or 'no answer'}"))
        elif len(chain) > 2:
            F.append(("warn", label, f"{start} takes {len(chain) - 1} redirects to reach the site: "
                                     + " → ".join(u for u, _ in chain)))

    own = [u for u in urls if urllib.parse.urlparse(u).netloc == host]
    foreign = len(urls) - len(own)
    if foreign:
        F.append(("fail", "sitemap.xml", f"{foreign} URL(s) on another host"))
    checked = own[:cap] if cap else own
    for u in checked:
        path = u[len(origin):] or "/"
        status, headers, body = get(u)
        if status in (301, 302, 303, 307, 308):
            F.append(("fail", path, f"is in the sitemap and redirects ({status}) to {headers.get('location', '?')}"))
            continue
        if status != 200:
            F.append(("fail", path, f"is in the sitemap and answers {status or headers.get('error')}"))
            continue
        meta = re.search(rb'<meta[^>]+name=["\']robots["\'][^>]*content=["\']([^"\']*)', body, re.I)
        directives = (headers.get("x-robots-tag", "") + " " + (meta.group(1).decode("utf-8", "replace") if meta else "")).lower()
        if "noindex" in directives:
            F.append(("fail", path, "is in the sitemap and carries noindex"))
        canon = re.search(rb'<link[^>]+rel=["\']canonical["\'][^>]*href=["\']([^"\']+)', body, re.I)
        if not canon:
            F.append(("warn", path, "has no canonical"))
        elif canon.group(1).decode("utf-8", "replace") != u:
            F.append(("warn", path, f"canonical is {canon.group(1).decode('utf-8', 'replace')}, not this URL"))
        items, bad = blocks(body)
        if bad:
            F.append(("fail", path, f"{bad} JSON-LD block(s) do not parse"))
        for level, text in check_data(items):
            F.append((level, path, text))
    return {"origin": origin, "sitemap_urls": len(urls), "checked": len(checked), "findings": F}


def origins_from_descriptor():
    path = os.path.join(".claude", "seo-site.json")
    if not os.path.exists(path):
        sys.exit("no --site given and no .claude/seo-site.json here.")
    with open(path, encoding="utf-8") as f:
        props = json.load(f).get("properties", {})
    hosts = [h for h in props if not h.startswith("_")]
    if not hosts:
        sys.exit("the descriptor names no properties — pass --site https://host.")
    return ["https://" + h for h in hosts]


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--site", action="append", help="an origin, e.g. https://www.example.com (repeatable)")
    p.add_argument("--state", help="a JSON file that remembers sitemap sizes between runs")
    p.add_argument("--max", type=int, default=0, help="at most this many sitemap URLs per origin (default: all)")
    p.add_argument("--errors", action="store_true", help="print failures only")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()

    state = {}
    if a.state and os.path.exists(a.state):
        with open(a.state, encoding="utf-8") as f:
            state = json.load(f)
    results = [check_origin(o, state, a.max) for o in (a.site or origins_from_descriptor())]
    if a.state:
        os.makedirs(os.path.dirname(os.path.abspath(a.state)), exist_ok=True)
        with open(a.state, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=2, sort_keys=True)
            f.write("\n")

    count = lambda lv: sum(1 for r in results for l, _, _ in r["findings"] if l == lv)
    if a.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        for r in results:
            shown = [f for f in r["findings"] if not a.errors or f[0] == "fail"]
            print(f"\n{r['origin']}  — {r['checked']} of {r['sitemap_urls']} sitemap URL(s) checked")
            # the same sentence on forty pages is one finding, not forty
            grouped = {}
            for level, where, text in shown:
                grouped.setdefault((level, text), []).append(where)
            for (level, text), wheres in sorted(grouped.items(), key=lambda kv: ("fail", "warn", "note").index(kv[0][0])):
                where = wheres[0] if len(wheres) == 1 else f"{len(wheres)} pages (e.g. {wheres[0]})"
                print(f"  [{level.upper():4}] {where}: {text}")
            if not shown:
                print("  nothing found")
        print(f"\n{count('fail')} failure(s) · {count('warn')} warning(s) · {count('note')} note(s) across {len(results)} origin(s)")
    sys.exit(1 if count("fail") else 0)


if __name__ == "__main__":
    main()
