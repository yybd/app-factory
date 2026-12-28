#!/usr/bin/env python3
"""Read where an app stands on each release route, from three sources.

    python3 read_routes.py --repo <app repo> [--slug <slug>] [--hub $APP_HUB]
    python3 read_routes.py --repo . --offline        no network: the live column is unknown
    python3 read_routes.py --repo . --json           the same, as JSON

For each of seven routes — App Store, Google Play, Microsoft Store, direct for Mac, direct
for Windows, direct for Linux, the site — it asks three questions and never trusts one of them alone:

    builds    does the code build for this route?        the repo's project files
    live      is something public on it right now?       the store's public record, the URL
    recorded  what do the hub's notes say?               the state file, the profile

and classifies the route as one of four:

    not relevant   the code does not build for it, nothing is live, nothing is recorded
    first          the code builds, nothing is live       → the launch steps
    update         the code builds, something is live     → the update steps
    conflict       two sources disagree                   → stop and ask

**It reads; it changes nothing.** No file is written, no store is signed in to: every
network call is an anonymous GET of a public page, and `--offline` makes none. A route
whose live state could not be read is classified from the record and marked
`unverified`, never guessed as live.

Standard library only.
"""
import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

ROUTES = ["app-store", "google-play", "microsoft-store", "direct-mac", "direct-windows", "direct-linux", "site"]
TITLES = {
    "app-store": "App Store", "google-play": "Google Play", "microsoft-store": "Microsoft Store",
    "direct-mac": "direct, Mac", "direct-windows": "direct, Windows", "direct-linux": "direct, Linux",
    "site": "the site",
}
SKIP_DIRS = {"node_modules", ".git", "Pods", "build", "DerivedData", "dist", ".build", "target",
             ".gradle", "vendor", ".next", "out", "Carthage", ".expo"}
UA = "release-app-read-routes/1 (+public pages only)"


# ── the code ────────────────────────────────────────────────────────────────────────

def walk(repo, max_depth=5):
    repo = os.path.abspath(repo)
    for root, dirs, files in os.walk(repo):
        depth = root[len(repo):].count(os.sep)
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
        if depth >= max_depth:
            dirs[:] = []
        yield root, dirs, files


def read(path, limit=4_000_000):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read(limit)
    except OSError:
        return ""


def scan_code(repo):
    """What the repo builds, per route: {route: [evidence, …]} and the identifiers found."""
    builds = {r: [] for r in ROUTES}
    ids = {"bundle": set(), "package": set(), "feeds": set()}
    rel = lambda p: os.path.relpath(p, repo)

    for root, dirs, files in walk(repo):
        for d in list(dirs):
            if d.endswith(".xcodeproj"):
                text = read(os.path.join(root, d, "project.pbxproj"))
                sdks = set(re.findall(r"SDKROOT = \"?(\w+)\"?;", text))
                plats = " ".join(re.findall(r"SUPPORTED_PLATFORMS = \"?([^\";]+)\"?;", text))
                for b in re.findall(r"PRODUCT_BUNDLE_IDENTIFIER = \"?([\w.\-]+)\"?;", text):
                    if "$" not in b and not re.search(r"(Tests|UITests)$", b):
                        ids["bundle"].add(b)
                ios = "iphoneos" in sdks or "iphoneos" in plats
                mac = "macosx" in sdks or "macosx" in plats
                if ios:
                    builds["app-store"].append(f"{rel(os.path.join(root, d))}: an iOS target")
                sparkle = bool(re.search(r"Sparkle|SUFeedURL", text))
                if mac:
                    if sparkle:
                        builds["direct-mac"].append(f"{rel(os.path.join(root, d))}: a Mac target with Sparkle")
                    sandboxed_only = not sparkle
                    if sandboxed_only or re.search(r"(?i)mas|appstore|app-store", text):
                        builds["app-store"].append(f"{rel(os.path.join(root, d))}: a Mac target for the store")
        for f in files:
            p = os.path.join(root, f)
            if f == "Info.plist" or f.endswith(".entitlements"):
                text = read(p, 200_000)
                m = re.search(r"<key>SUFeedURL</key>\s*<string>([^<]+)</string>", text)
                if m:
                    ids["feeds"].add(m.group(1).strip())
                    if not builds["direct-mac"]:
                        builds["direct-mac"].append(f"{rel(p)}: SUFeedURL")
            elif f in ("build.gradle", "build.gradle.kts"):
                text = read(p, 400_000)
                if "com.android.application" in text:
                    builds["google-play"].append(f"{rel(p)}: an Android application module")
                    for a in re.findall(r"applicationId\s*=?\s*[\"']([\w.]+)[\"']", text):
                        ids["package"].add(a)
            elif f in ("app.json", "app.config.json"):
                try:
                    expo = json.loads(read(p)).get("expo") or {}
                except ValueError:
                    expo = {}
                b = (expo.get("ios") or {}).get("bundleIdentifier")
                a = (expo.get("android") or {}).get("package")
                if b:
                    ids["bundle"].add(b)
                    builds["app-store"].append(f"{rel(p)}: expo.ios.bundleIdentifier")
                if a:
                    ids["package"].add(a)
                    builds["google-play"].append(f"{rel(p)}: expo.android.package")
            elif f == "tauri.conf.json":
                text = read(p)
                try:
                    conf = json.loads(text)
                except ValueError:
                    conf = {}
                targets = json.dumps((conf.get("bundle") or conf.get("tauri", {}).get("bundle") or {}).get("targets", "all"))
                every = "all" in targets
                if every or re.search(r"dmg|app", targets):
                    builds["direct-mac"].append(f"{rel(p)}: a Tauri bundle for macOS")
                if every or re.search(r"nsis|msi", targets):
                    builds["direct-windows"].append(f"{rel(p)}: a Tauri bundle for Windows")
                # Linux only when it is named. "all" builds a deb on a Linux machine too, but
                # an app that never asked for one would otherwise get a first route here.
                if re.search(r"deb|appimage|rpm", targets):
                    builds["direct-linux"].append(f"{rel(p)}: a Tauri bundle for Linux")
                for u in re.findall(r"https?://[^\"\s]+(?:appcast[^\"\s]*|\.xml|latest\.json)", text):
                    ids["feeds"].add(u)
            elif f == "tauri.linux.conf.json":
                text = read(p)
                builds["direct-linux"].append(f"{rel(p)}: a Tauri config for Linux")
                for u in re.findall(r"https?://[^\"\s]+(?:\.xml|latest\.json|\.json)", text):
                    ids["feeds"].add(u)
            elif f.endswith(".nsi"):
                builds["direct-windows"].append(f"{rel(p)}: an NSIS installer script")
            elif f in ("Package.appxmanifest", "AppxManifest.xml") or f.endswith(".wapproj"):
                builds["microsoft-store"].append(f"{rel(p)}: an MSIX package manifest")
            elif f == "package.json":
                text = read(p, 400_000)
                if '"electron-builder"' in text or '"build"' in text and '"appId"' in text:
                    if re.search(r'"(dmg|mac)"', text):
                        builds["direct-mac"].append(f"{rel(p)}: electron-builder, mac")
                    if re.search(r'"(nsis|win)"', text):
                        builds["direct-windows"].append(f"{rel(p)}: electron-builder, win")
                    if re.search(r'"(linux|deb|AppImage)"', text):
                        builds["direct-linux"].append(f"{rel(p)}: electron-builder, linux")
                    if re.search(r'"appx"', text):
                        builds["microsoft-store"].append(f"{rel(p)}: electron-builder, appx")
            elif f.lower() in ("winsparkle.dll", "winsparkle.h"):
                builds["direct-windows"].append(f"{rel(p)}: WinSparkle")
            elif re.search(r"(?i)msix|partner.?center|msstore", f) and f.endswith((".py", ".ps1", ".sh", ".yml", ".yaml", ".json")):
                builds["microsoft-store"].append(f"{rel(p)}: a Microsoft Store packaging file")
    for r in builds:
        builds[r] = sorted(set(builds[r]))[:4]
    return builds, {k: sorted(v) for k, v in ids.items()}


# ── the record ──────────────────────────────────────────────────────────────────────

ROUTE_WORDS = [
    ("microsoft-store", r"microsoft store|ms store"),
    ("google-play", r"google play|\bplay\b"),
    ("direct-linux", r"direct[^·`|]*linux|linux[^·`|]*(direct|package)|^\s*linux\b|\.deb\b|appimage"),
    ("direct-mac", r"direct[^·`|]*mac|mac[^·`|]*direct|^\s*macos\b|developer id|(?<!win)sparkle|\.dmg"),
    ("direct-windows", r"direct[^·`|]*windows|windows[^·`|]*(direct|installer)|^\s*windows\b|winsparkle|nsis|\.exe"),
    ("app-store", r"app store|\bmas\b|testflight"),
    ("site", r"\bsite\b|product page|web presence"),
]
NOT_LIVE = r"not created|no [\w ]*record|not submitted|not uploaded|draft|in review|waiting|pending|not started|never shipped|coming soon|planned|not yet"
LIVE = r"\blive\b|released|ready for sale|published|on sale"


def route_of(text):
    low = text.lower()
    for route, pat in ROUTE_WORDS:
        if re.search(pat, low):
            return route
    return None


def status_of(text):
    low = text.lower()
    if re.search(NOT_LIVE, low):
        return "not live"
    if re.search(LIVE, low):
        return "live"
    return "named"


def read_record(hub, slug):
    """What the hub says, per route: {route: {"status": live|not live|named, "where": …}}."""
    rec, urls, extra = {}, {r: set() for r in ROUTES}, {"store_id": None, "asc_app_id": None}
    if not hub or not slug:
        return rec, {k: [] for k in urls}, extra
    base = os.path.join(hub, slug)

    state = read(os.path.join(base, "README.md"))
    # the bullet itself, not a sentence elsewhere that mentions the routes line
    m = re.search(r"^- \*\*Routes[^\n]*\n?(.*?)(?=\n- \*\*|\n## |\Z)", state, re.S | re.M)
    if m:
        block = m.group(0)
        for entry in re.findall(r"`([^`]+)`", block) or re.split(r"\s+·\s+", block):
            if ":" not in entry:
                continue
            route = route_of(entry.split(":", 1)[0])
            if not route or route in rec:
                continue
            rec[route] = {"status": status_of(entry.split(":", 1)[1]), "where": "state file: " + entry.strip()[:90]}
            urls[route].update(re.findall(r"https?://[^\s)`*]+", entry))

    m = re.search(r"(?i)(?:product site|app page|\bsite|\bpage)[^.\n]{0,40}?live at (https?://[^\s)`*,]+)", state)
    if m and "site" not in rec:
        urls["site"].add(m.group(1))
        rec["site"] = {"status": "live", "where": "state file: " + m.group(0)[:90]}

    profile = read(os.path.join(base, "profile.md"))
    m = re.search(r"^- \*\*Distribution:\*\*(.*?)(?=\n- \*\*|\n\n|\Z)", profile, re.S | re.M)
    if m:
        for seg in re.split(r"\s+·\s+|;\s+", m.group(1)):
            if re.match(r"\s*not (on|in)\b", seg.lower()):
                continue
            parts = re.split(r"\s+and\s+(?=windows|macos|mac\b|linux)", seg, flags=re.I)
            for part in parts:
                route = route_of(part if part is seg else "direct " + part)
                if route and route not in rec:
                    st = status_of(part)
                    rec[route] = {"status": st, "where": "profile, Distribution: " + part.strip()[:90]}
                if route:
                    urls[route].update(re.findall(r"https?://[^\s)`*,]+", part))
            sid = re.search(r"\b(9[A-Z0-9]{11})\b", seg)
            if sid:
                extra["store_id"] = sid.group(1)

    page = read(os.path.join(base, "site", "page.md"))
    if page:
        m = re.search(r"^status:.*?live at ([\w.\-/]+)", page, re.M)
        if m:
            urls["site"].add("https://" + m.group(1).rstrip("."))
            rec.setdefault("site", {"status": "live", "where": "site/page.md: " + m.group(0)[:90]})
        else:
            rec.setdefault("site", {"status": "named", "where": "site/page.md exists"})

    try:
        prices = json.loads(read(os.path.join(hub, "prices.json")) or "{}")
        extra["asc_app_id"] = ((prices.get("apps") or {}).get(slug) or {}).get("asc_app_id")
    except ValueError:
        pass
    return rec, {k: sorted(v) for k, v in urls.items()}, extra


# ── what is live ────────────────────────────────────────────────────────────────────

def fetch(url, timeout=12):
    """(status, body) of an anonymous GET; status 0 when the request could not be made."""
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en-US"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read(200_000).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception:
        return 0, ""


def read_live(ids, urls, extra, get=fetch):
    """Per route: {"live": True|False|None, "what": …}. None means it could not be read."""
    live = {r: {"live": None, "what": "not read"} for r in ROUTES}

    # App Store — the public lookup, by app id and by every bundle id the code names
    queries = []
    if extra.get("asc_app_id"):
        queries.append("id=" + urllib.parse.quote(str(extra["asc_app_id"])))
    queries += ["bundleId=" + urllib.parse.quote(b) for b in ids["bundle"][:6]]
    seen, found, failed = False, [], False
    for q in queries:
        for entity in ("software", "macSoftware"):
            code, body = get(f"https://itunes.apple.com/lookup?{q}&entity={entity}&country=us")
            if code != 200:
                failed = True
                continue
            seen = True
            try:
                for r in json.loads(body).get("results", []):
                    found.append(f"{r.get('trackName')} {r.get('version')} ({r.get('kind')})")
            except ValueError:
                failed = True
    if found:
        live["app-store"] = {"live": True, "what": "; ".join(sorted(set(found))[:3])}
    elif seen and not failed:
        live["app-store"] = {"live": False, "what": "the public lookup returns no app for these ids"}
    elif not queries:
        live["app-store"] = {"live": None, "what": "no bundle id or app id to look up"}

    # Google Play — the listing page answers 200 or 404
    if ids["package"]:
        states = [get(f"https://play.google.com/store/apps/details?id={urllib.parse.quote(p)}&hl=en")[0]
                  for p in ids["package"][:4]]
        if 200 in states:
            live["google-play"] = {"live": True, "what": "the listing page opens"}
        elif all(s == 404 for s in states):
            live["google-play"] = {"live": False, "what": "the listing page answers 404"}
    else:
        live["google-play"] = {"live": None, "what": "no package name to look up"}

    # Microsoft Store — by the Store ID the profile records
    if extra.get("store_id"):
        code, body = get("https://storeedgefd.dsx.mp.microsoft.com/v9.0/products/"
                         f"{extra['store_id']}?market=US&locale=en-us&deviceFamily=Windows.Desktop")
        if code == 200 and extra["store_id"].lower() in body.lower():
            live["microsoft-store"] = {"live": True, "what": f"product {extra['store_id']} is in the catalogue"}
        elif code == 404:
            live["microsoft-store"] = {"live": False, "what": f"product {extra['store_id']} is not in the catalogue"}
    else:
        live["microsoft-store"] = {"live": None, "what": "no Store ID recorded"}

    # Direct downloads — the artefact or the update feed at its URL
    mac = [u for u in urls["direct-mac"] + ids["feeds"] if re.search(r"(?i)\.dmg|\.zip|appcast|\.xml", u)
           and not re.search(r"(?i)win|\.exe|linux|\.deb|appimage", u)]
    win = [u for u in urls["direct-windows"] + ids["feeds"] if re.search(r"(?i)\.exe|\.msi|win", u)]
    lin = [u for u in urls["direct-linux"] + ids["feeds"] if re.search(r"(?i)linux|\.deb|appimage", u)]
    for route, cands in (("direct-mac", mac), ("direct-windows", win), ("direct-linux", lin)):
        if not cands:
            live[route] = {"live": None, "what": "no download or feed URL recorded"}
            continue
        states = [(u, get(u)[0]) for u in sorted(set(cands))[:3]]
        ok = [u for u, s in states if s == 200]
        if ok:
            live[route] = {"live": True, "what": ok[0] + " opens"}
        elif all(s in (403, 404) for _, s in states):
            live[route] = {"live": False, "what": states[0][0] + f" answers {states[0][1]}"}

    # The site — the page at its URL
    if urls["site"]:
        u = urls["site"][0]
        code, _ = get(u)
        if code == 200:
            live["site"] = {"live": True, "what": u + " opens"}
        elif code == 404:
            live["site"] = {"live": False, "what": u + " answers 404"}
    else:
        live["site"] = {"live": None, "what": "no page URL recorded"}
    return live


# ── the four states ─────────────────────────────────────────────────────────────────

def classify(builds, live, rec):
    """One row per route: state, whether live was verified, and the reason in words."""
    rows = []
    for r in ROUTES:
        b = bool(builds[r]) or (r == "site" and r in rec)
        l = live[r]["live"]
        said = rec.get(r, {}).get("status")
        verified = l is not None
        if l is None:                       # could not be read: fall back on the record
            l = said == "live"
        if not b and not l and not said:
            state, why = "not relevant", "the code does not build for it, and nothing names it"
        elif not b and not l:
            state, why = "conflict", "the record names it, and the code does not build for it"
        elif not b and l:
            state, why = "conflict", "something is live, and the code does not build for it"
        elif b and l and said == "not live" and verified:
            state, why = "conflict", "it is live, and the record says it is not"
        elif b and not l and said == "live" and verified:
            state, why = "conflict", "the record says live, and nothing is"
        elif b and l:
            state, why = "update", "the code builds for it and it is live"
        else:
            state, why = "first", "the code builds for it and nothing is live"
        rows.append({
            "route": r, "title": TITLES[r], "state": state, "verified": verified, "why": why,
            "builds": builds[r], "live": live[r]["what"], "recorded": rec.get(r, {}).get("where", "—"),
        })
    return rows


def run(repo, slug=None, hub=None, offline=False, get=fetch):
    builds, ids = scan_code(repo)
    rec, urls, extra = read_record(hub, slug)
    if offline:
        live = {r: {"live": None, "what": "offline — not read"} for r in ROUTES}
    else:
        live = read_live(ids, urls, extra, get)
    return {"repo": os.path.abspath(repo), "slug": slug, "ids": ids, "routes": classify(builds, live, rec)}


def render(result):
    out = [f"{result['slug'] or os.path.basename(result['repo'])} — where each route stands", ""]
    width = max(len(r["title"]) for r in result["routes"])
    for r in result["routes"]:
        mark = "" if r["verified"] or r["state"] == "not relevant" else "  (unverified: live was not read)"
        out.append(f"  {r['title']:<{width}}  {r['state'].upper():<12} {r['why']}{mark}")
        if r["state"] != "not relevant":
            out.append(f"  {'':<{width}}    builds    {'; '.join(r['builds']) or '—'}")
            out.append(f"  {'':<{width}}    live      {r['live']}")
            out.append(f"  {'':<{width}}    recorded  {r['recorded']}")
    states = [r["state"] for r in result["routes"]]
    out.append("")
    if "conflict" in states:
        out.append("A route is in conflict: stop and ask the owner which source is right before running anything.")
    elif "first" in states and "update" in states:
        out.append("A mixed release: the launch steps for the first routes, the update steps for the rest, in one run.")
    elif "first" in states:
        out.append("A first release on every route the code builds for.")
    elif "update" in states:
        out.append("An update on every route.")
    else:
        out.append("No route found: point --repo at the app's repo.")
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Read where an app stands on each release route. Changes nothing.")
    ap.add_argument("--repo", default=".", help="the app's repo (default: here)")
    ap.add_argument("--slug", help="the app's folder name in the hub")
    ap.add_argument("--hub", default=os.environ.get("APP_HUB"), help="the hub (default: $APP_HUB)")
    ap.add_argument("--offline", action="store_true", help="make no network request; live is unknown")
    ap.add_argument("--json", action="store_true", help="print JSON")
    a = ap.parse_args(argv)
    if not os.path.isdir(a.repo):
        ap.error(f"not a directory: {a.repo}")
    result = run(a.repo, a.slug, a.hub, a.offline)
    print(json.dumps(result, indent=2, ensure_ascii=False) if a.json else render(result))
    return 2 if any(r["state"] == "conflict" for r in result["routes"]) else 0


if __name__ == "__main__":
    sys.exit(main())
