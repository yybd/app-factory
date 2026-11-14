#!/usr/bin/env python3
"""Can the bots that feed AI answers actually reach this site? Asked from outside.

    access_check.py                                  # every property in .claude/seo-site.json
    access_check.py --site https://www.example.com   # one origin, no descriptor needed
    access_check.py --site https://www.example.com --robots ./robots.txt --page /blog/

A repo's robots.txt is what the owner wrote. What a bot receives is what the edge serves,
and a CDN or a host's bot protection can prepend rules, challenge non-browser clients, or
refuse "agent" traffic without anything in the repo changing. Nothing reports that: the
site simply stops appearing in answers. So this asks the live site, three ways:

    robots    the served robots.txt, compared with the repo's file, and read for any rule
              that shuts out a search or user-triggered AI bot
    fetches   the same pages requested as each AI user agent and as a plain browser; a
              refusal, a challenge header or a much smaller body is reported
    headers   noindex / nosnippet / noarchive that would keep a page out of answers,
              in the response headers or the page's meta robots

**What it cannot see.** It sends a user-agent string from this machine's address, so it
catches rules keyed on the user agent and nothing else. A rule keyed on IP reputation or
on "verified bot" status passes or fails here for reasons that say nothing about the real
bot — which is why Googlebot and Bingbot are not impersonated at all (an edge is right to
refuse a fake one). Treat a failure as a reason to open the CDN's or host's own bot log,
and a pass as necessary, not sufficient.

GET requests only; nothing is written anywhere. Standard library only.
"""
import argparse, json, os, re, sys, urllib.error, urllib.parse, urllib.request

# token → (role, a user-agent string that carries it). The strings are shortened: edge
# rules match on the token, and the contact URL each vendor appends is left out. Roles: "search" bots build the
# index an engine answers from; "user" bots fetch a page because a person asked;
# "training" bots feed neither. Re-check against each vendor's documentation when
# references/volatile.json says `ai-crawlers` is due.
AGENTS = {
    "OAI-SearchBot": ("search", "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; OAI-SearchBot/1.3)"),
    "ChatGPT-User": ("user", "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; ChatGPT-User/1.0)"),
    "Claude-SearchBot": ("search", "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; Claude-SearchBot/1.0)"),
    "Claude-User": ("user", "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; Claude-User/1.0)"),
    "PerplexityBot": ("search", "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; PerplexityBot/1.0)"),
    "Perplexity-User": ("user", "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; Perplexity-User/1.0)"),
    "GPTBot": ("training", "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; GPTBot/1.3)"),
    "ClaudeBot": ("training", "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; ClaudeBot/1.0)"),
}
# Read from robots.txt but never impersonated — see the docstring.
ROBOTS_ONLY = {"Googlebot": "search", "Bingbot": "search", "Google-Extended": "training",
               "Applebot-Extended": "training", "CCBot": "training"}
BROWSER = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Safari/605.1.15"
BLOCKING = ("noindex", "nosnippet", "noarchive", "max-snippet:0", "none")
TIMEOUT = 20


def fetch(url, ua, accept=None):
    """(status, headers-lowercased, body) — a refusal is a result, not an exception."""
    req = urllib.request.Request(url, headers={"User-Agent": ua, "Accept": accept or "text/html,*/*;q=0.8"})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            return r.status, {k.lower(): v for k, v in r.headers.items()}, r.read(2_000_000)
    except urllib.error.HTTPError as e:
        return e.code, {k.lower(): v for k, v in e.headers.items()}, e.read(200_000)
    except Exception as e:  # DNS, TLS, timeout
        return 0, {"error": str(e)}, b""


def robots_groups(text):
    """[(agents-lowercased, [(directive, value)])] in file order."""
    groups, agents, rules, open_group = [], [], [], False
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if ":" not in line:
            continue
        k, v = (s.strip() for s in line.split(":", 1))
        k = k.lower()
        if k == "user-agent":
            if open_group and rules:
                groups.append((agents, rules))
                agents, rules = [], []
            agents.append(v.lower())
            open_group = True
        elif k in ("allow", "disallow") and open_group:
            rules.append((k, v))
    if agents:
        groups.append((agents, rules))
    return groups


def robots_blocks(text, token):
    """True when the group that governs `token` disallows the whole site."""
    groups = robots_groups(text)
    own = [r for a, r in groups if token.lower() in a]
    rules = own[0] if own else next((r for a, r in groups if "*" in a), [])
    allow_all = any(k == "allow" and v == "/" for k, v in rules)
    return any(k == "disallow" and v == "/" for k, v in rules) and not allow_all


def meta_robots(body):
    m = re.search(rb'<meta[^>]+name=["\']robots["\'][^>]*content=["\']([^"\']*)', body, re.I)
    return m.group(1).decode("utf-8", "replace").lower() if m else ""


def sitemap_pages(origin, limit):
    status, _, body = fetch(origin + "/sitemap.xml", BROWSER, "application/xml,*/*")
    if status != 200:
        return []
    locs = re.findall(rb"<loc>\s*([^<\s]+)\s*</loc>", body)
    out = []
    for loc in locs:
        u = loc.decode("utf-8", "replace")
        if u.startswith(origin) and not u.endswith(".xml") and u.rstrip("/") != origin:
            out.append(u[len(origin):] or "/")
    # spread across the sitemap rather than taking its first folder
    step = max(1, len(out) // max(1, limit))
    return out[::step][:limit]


def check_origin(origin, robots_file, pages, sample):
    origin = origin.rstrip("/")
    findings = []   # (level, text) — level: fail | warn | info

    status, headers, body = fetch(origin + "/robots.txt", BROWSER, "text/plain,*/*")
    served = body.decode("utf-8", "replace") if status == 200 else ""
    if status != 200:
        findings.append(("warn", f"robots.txt answered {status or headers.get('error')} — with none, everything is allowed, but confirm that is intended"))
    if robots_file:
        if not os.path.exists(robots_file):
            findings.append(("warn", f"no local robots file at {robots_file} to compare with"))
        else:
            with open(robots_file, encoding="utf-8") as f:
                local = f.read()
            norm = lambda t: [l.strip() for l in t.replace("\r", "").splitlines() if l.strip()]
            if norm(local) != norm(served):
                extra = [l for l in norm(served) if l not in norm(local)]
                findings.append(("fail", "the served robots.txt is not the repo's file — the edge is rewriting it. "
                                 f"{len(extra)} line(s) the repo did not write" +
                                 (": " + " | ".join(extra[:6]) if extra else "")))
            else:
                findings.append(("info", "served robots.txt matches the repo's file"))
    if served:
        for token, role in {**{t: r for t, (r, _) in AGENTS.items()}, **ROBOTS_ONLY}.items():
            if robots_blocks(served, token):
                level = "warn" if role == "training" else "fail"
                findings.append((level, f"robots.txt disallows {token} ({role})" +
                                 (" — a choice, with no search cost" if role == "training"
                                  else " — the site is out of that engine's answers")))
        if re.search(r"content-signal\s*:.*(ai-input|search)\s*=\s*no", served, re.I):
            findings.append(("fail", "robots.txt carries a Content-Signal that refuses search or AI input"))

    paths = list(dict.fromkeys(["/"] + list(pages) + sitemap_pages(origin, sample)))
    for path in paths:
        url = origin + path
        b_status, b_headers, b_body = fetch(url, BROWSER)
        if b_status != 200:
            findings.append(("warn", f"{path}: a browser gets {b_status or b_headers.get('error')} — skipped"))
            continue
        directives = (b_headers.get("x-robots-tag", "") + " " + meta_robots(b_body)).lower()
        hit = [d for d in BLOCKING if re.search(r"(^|[\s,])" + re.escape(d) + r"($|[\s,])", directives)]
        if hit:
            findings.append(("warn", f"{path}: {', '.join(hit)} — kept out of search or of answers; fine only if deliberate"))
        for token, (role, ua) in AGENTS.items():
            s, h, body = fetch(url, ua)
            problem = None
            if s != 200:
                problem = f"answers {s or h.get('error')}"
            elif h.get("cf-mitigated"):
                problem = f"is challenged (cf-mitigated: {h['cf-mitigated']})"
            elif len(b_body) > 2000 and len(body) < len(b_body) * 0.5:
                problem = f"gets {len(body):,} bytes where a browser gets {len(b_body):,}"
            if problem:
                level = "warn" if role == "training" else "fail"
                findings.append((level, f"{path}: {token} ({role}) {problem} — confirm in the CDN's or host's bot log"))
        s, h, _ = fetch(url, BROWSER, "text/markdown")
        if "text/markdown" in h.get("content-type", ""):
            ok = "accept" in h.get("vary", "").lower()
            findings.append(("info" if ok else "warn", f"{path}: serves Markdown on Accept: text/markdown" +
                             ("" if ok else " but without `Vary: Accept` — a cache may hand Markdown to browsers")))
    return {"origin": origin, "pages": paths, "findings": findings}


def from_descriptor():
    path = os.path.join(".claude", "seo-site.json")
    if not os.path.exists(path):
        sys.exit("no --site given and no .claude/seo-site.json here.")
    with open(path, encoding="utf-8") as f:
        desc = json.load(f)
    root = desc.get("root", ".")
    props = {k: v for k, v in desc.get("properties", {}).items() if not k.startswith("_")}
    if not props:
        sys.exit("the descriptor names no properties — pass --site https://host.")
    return [("https://" + host, os.path.join(root, d, "robots.txt")) for host, d in props.items()]


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--site", action="append", help="an origin, e.g. https://www.example.com (repeatable)")
    p.add_argument("--robots", help="the repo's robots.txt to compare the served one with (single --site only)")
    p.add_argument("--page", action="append", default=[], help="an extra path to request (repeatable)")
    p.add_argument("--sample", type=int, default=2, help="pages to take from the sitemap, besides / (default 2)")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()

    targets = [(s, a.robots) for s in a.site] if a.site else from_descriptor()
    results = [check_origin(origin, robots, a.page, a.sample) for origin, robots in targets]

    if a.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        for r in results:
            print(f"\n{r['origin']}  ({len(r['pages'])} page(s): {', '.join(r['pages'])})")
            for level, text in r["findings"] or [("info", "nothing found")]:
                print(f"  [{level.upper():4}] {text}")
        fails = sum(1 for r in results for lv, _ in r["findings"] if lv == "fail")
        print(f"\n{fails} failure(s) across {len(results)} origin(s). "
              "A pass covers user-agent rules only — see the docstring.")
    sys.exit(1 if any(lv == "fail" for r in results for lv, _ in r["findings"]) else 0)


if __name__ == "__main__":
    main()
