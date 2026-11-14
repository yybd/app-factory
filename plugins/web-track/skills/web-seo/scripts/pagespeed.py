#!/usr/bin/env python3
"""Core Web Vitals for a site's key pages, from Google's PageSpeed Insights API.

    pagespeed.py                                   # the home page of every property in the descriptor
    pagespeed.py --url https://www.example.com/pricing --url https://www.example.com/blog
    pagespeed.py --strategy desktop

Two kinds of number come back, and they are not the same thing:

    field   what real Chrome users experienced over the last 28 days (LCP, INP, CLS).
            This is what Google uses. A small site usually has none — there are too few
            visits to report — and the script says so rather than printing a zero.
    lab     one simulated load on a throttled phone (LCP, CLS, Total Blocking Time).
            Always available, repeatable, and only a proxy: Total Blocking Time stands
            in for INP, which cannot be measured without a person interacting.

The budget is Google's "good" thresholds: LCP ≤ 2.5 s, CLS ≤ 0.1, INP ≤ 200 ms (lab
proxy: TBT ≤ 200 ms). It is a pass/fail gate, not a growth lever — a page that passes
gains nothing by being faster still.

The API answers without credentials only at a small shared quota that is usually
exhausted. Two free ways to get a quota of your own, both needing the PageSpeed Insights
API enabled on a Google Cloud project:

    PAGESPEED_ACCESS_TOKEN   an OAuth access token for an account or service account of
                             that project (scope `openid` is enough). A site that already
                             reads Search Console through a service account needs no new
                             secret: enable the API on that project and mint a token.
    PAGESPEED_API_KEY        an API key created in that project.

Each URL takes ten to thirty seconds. Standard library only.
"""
import argparse, json, os, sys, urllib.error, urllib.parse, urllib.request

API = "https://www.googleapis.com/pagespeedonline/v5/runPagespeed"
BUDGET = {"lcp_ms": 2500, "cls": 0.1, "inp_ms": 200, "tbt_ms": 200}


def run(url, strategy):
    q = {"url": url, "strategy": strategy, "category": "performance"}
    if os.environ.get("PAGESPEED_API_KEY"):
        q["key"] = os.environ["PAGESPEED_API_KEY"]
    req = urllib.request.Request(API + "?" + urllib.parse.urlencode(q))
    if os.environ.get("PAGESPEED_ACCESS_TOKEN"):
        req.add_header("Authorization", "Bearer " + os.environ["PAGESPEED_ACCESS_TOKEN"])
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        return {"error": f"HTTP {e.code}: {e.read(300).decode('utf-8', 'replace')}"}
    except Exception as e:
        return {"error": str(e)}


def read(d):
    if "error" in d:
        return {"error": d["error"] if isinstance(d["error"], str) else d["error"].get("message", "refused")}
    out = {}
    audits = d.get("lighthouseResult", {}).get("audits", {})
    num = lambda k: audits.get(k, {}).get("numericValue")
    out["lab"] = {"lcp_ms": num("largest-contentful-paint"), "cls": num("cumulative-layout-shift"),
                  "tbt_ms": num("total-blocking-time")}
    score = d.get("lighthouseResult", {}).get("categories", {}).get("performance", {}).get("score")
    out["score"] = None if score is None else round(score * 100)
    m = d.get("loadingExperience", {}).get("metrics") or {}
    if d.get("loadingExperience", {}).get("origin_fallback"):
        out["field_scope"] = "origin"       # the page has too few visits; these are the whole site's
    field = {}
    if "LARGEST_CONTENTFUL_PAINT_MS" in m:
        field["lcp_ms"] = m["LARGEST_CONTENTFUL_PAINT_MS"]["percentile"]
    if "INTERACTION_TO_NEXT_PAINT" in m:
        field["inp_ms"] = m["INTERACTION_TO_NEXT_PAINT"]["percentile"]
    if "CUMULATIVE_LAYOUT_SHIFT_SCORE" in m:
        field["cls"] = m["CUMULATIVE_LAYOUT_SHIFT_SCORE"]["percentile"] / 100
    out["field"] = field or None
    return out


def verdict(r):
    """pass | fail | — judged on field data where there is any, else on the lab run."""
    src = r.get("field") or r.get("lab") or {}
    over = [k for k, limit in BUDGET.items() if src.get(k) is not None and src[k] > limit]
    return ("fail: " + ", ".join(over)) if over else "pass"


def urls_from_descriptor():
    path = os.path.join(".claude", "seo-site.json")
    if not os.path.exists(path):
        sys.exit("no --url given and no .claude/seo-site.json here.")
    with open(path, encoding="utf-8") as f:
        props = json.load(f).get("properties", {})
    return ["https://" + h + "/" for h in props if not h.startswith("_")]


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--url", action="append", help="a page to measure (repeatable)")
    p.add_argument("--strategy", choices=("mobile", "desktop"), default="mobile")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()

    results = {}
    for u in (a.url or urls_from_descriptor()):
        print(f"measuring {u} …", file=sys.stderr)
        results[u] = read(run(u, a.strategy))

    if a.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
        return
    f = lambda v, unit="": "—" if v is None else (f"{v:.2f}" if unit == "cls" else f"{v / 1000:.1f}s" if unit == "s" else f"{v:.0f}ms")
    print(f"\n{a.strategy} · budget: LCP ≤ 2.5s · CLS ≤ 0.10 · INP ≤ 200ms (lab proxy TBT ≤ 200ms)\n")
    print(f"{'page':46} {'score':>5}  {'lab LCP':>7} {'CLS':>5} {'TBT':>6}   {'field LCP':>9} {'INP':>6} {'CLS':>5}  verdict")
    failed = 0
    for u, r in results.items():
        if "error" in r:
            print(f"{u[:46]:46} could not be measured: {r['error'][:70]}")
            continue
        lab, field = r["lab"], r.get("field") or {}
        v = verdict(r)
        failed += v != "pass"
        scope = " (whole site)" if r.get("field_scope") == "origin" else ""
        print(f"{u[:46]:46} {r['score'] if r['score'] is not None else '—':>5}  {f(lab['lcp_ms'], 's'):>7} {f(lab['cls'], 'cls'):>5} "
              f"{f(lab['tbt_ms']):>6}   {f(field.get('lcp_ms'), 's'):>9} {f(field.get('inp_ms')):>6} {f(field.get('cls'), 'cls'):>5}  "
              f"{v}{scope}" + ("" if r.get("field") else "  · no field data: too few visits"))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
