"""Branch pipeline for the publish gate (web-seo's audit.py --gate) and seo_state.py due.

    python3 factory/tests/test_seo_gate.py

What is pinned:
  - the gate fails on a finding that keeps a page from being found, and names it;
  - a finding recorded as known does not fail it, and a NEW one beside it still does;
  - a fault that is not about being found (a dead link) never fails it;
  - a 404 page's noindex passes, any other page's noindex does not;
  - `due` reports both clocks and never fails.
Everything runs in a throwaway tree; nothing outside it is read or written.
"""
import json, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
SKILLS = os.path.join(REPO, "plugins", "web-track", "skills")
AUDIT = os.path.join(SKILLS, "web-seo", "scripts", "audit.py")
STATE = os.path.join(SKILLS, "seo-measure", "scripts", "seo_state.py")

PAGE = """<!doctype html><html lang="en"><head><title>{title}</title>
{desc}<link rel="canonical" href="https://example.test{path}">{extra}</head>
<body><h1>{title}</h1><a href="/">home</a> <a href="/b/">b</a> <a href="/c/">c</a>{body}</body></html>"""
DESC = '<meta name="description" content="A description long enough for the audit to accept as one.">\n'


def page(root, path, title, desc=True, extra="", body=""):
    d = os.path.join(root, path.strip("/"))
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "404.html" if path == "/404" else "index.html"), "w") as f:
        f.write(PAGE.format(title=title, desc=DESC if desc else "", path=path, extra=extra, body=body))


def gate(root, *more):
    r = subprocess.run([sys.executable, AUDIT, "--root", root, "--gate", os.path.join(root, "gate.json"), *more],
                       capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def main():
    base = os.path.realpath(tempfile.mkdtemp(prefix="factory-gate-test-"))
    fails = 0

    def check(ok, label, out=""):
        nonlocal fails
        print(("  ✓ " if ok else "  ✗ ") + label)
        if not ok:
            fails += 1
            print("      " + out.strip().replace("\n", "\n      ")[-600:])

    try:
        site = os.path.join(base, "site")
        page(site, "/", "Home page of the test site")
        page(site, "/b/", "Second page of the test site", desc=False)
        os.makedirs(site, exist_ok=True)
        with open(os.path.join(site, "404.html"), "w") as f:
            f.write('<!doctype html><html lang="en"><head><title>Not found</title>'
                    '<meta name="robots" content="noindex"></head><body><h1>Not found</h1></body></html>')
        def sitemap(*paths):
            with open(os.path.join(site, "sitemap.xml"), "w") as f:
                f.write('<?xml version="1.0"?><urlset>' + "".join(
                    f"<url><loc>https://example.test{p}</loc></url>" for p in paths) + "</urlset>")
        sitemap("/", "/b/")
        with open(os.path.join(site, "robots.txt"), "w") as f:
            f.write("User-agent: *\nAllow: /\nSitemap: https://example.test/sitemap.xml\n")

        rc, out = gate(site)
        check(rc == 1 and "description  https://example.test/b/" in out, "a missing description stops the gate, by name", out)
        check("404.html" not in out, "a 404 page's noindex is not a finding", out)

        rc, out = gate(site, "--gate-write")
        known = json.load(open(os.path.join(site, "gate.json")))["known"]
        check(rc == 0 and any("/b/" in k for k in known), "--gate-write records it as known", out)
        rc, out = gate(site)
        check(rc == 0 and "0 new" in out and "1 known" in out, "a known finding lets the publish through", out)

        page(site, "/c/", "Third page of the test site", body='<a href="/nowhere/">dead</a>')
        sitemap("/", "/b/", "/c/")
        rc, out = gate(site)
        check(rc == 0, "a dead link is not the gate's business", out)

        page(site, "/c/", "Third page of the test site", extra='<meta name="robots" content="noindex">')
        rc, out = gate(site)
        check(rc == 1 and "noindex" in out, "a noindex on an ordinary page stops the gate", out)

        page(site, "/c/", "Third page of the test site")
        page(site, "/b/", "Second page of the test site")
        rc, out = gate(site)
        check(rc == 0 and "fixed" in out, "a known finding that is fixed is named for removal", out)

        st = os.path.join(base, "state")
        os.makedirs(st)
        r = subprocess.run([sys.executable, STATE, "--state", st, "due"], capture_output=True, text=True)
        check(r.returncode == 0 and "none recorded" in r.stdout and "never run" in r.stdout, "due on an empty record says so, and passes", r.stdout + r.stderr)
        with open(os.path.join(st, "readings.jsonl"), "w") as f:
            f.write(json.dumps({"site": "example.test", "period_end": "2026-01-01", "metrics": {"impressions": 1}}) + "\n")
        with open(os.path.join(st, "health.json"), "w") as f:
            json.dump({"example.test": {"checked": "2026-01-30", "sitemap_urls": 3}}, f)
        r = subprocess.run([sys.executable, STATE, "--state", st, "due", "--today", "2026-02-10"], capture_output=True, text=True)
        check(r.returncode == 0 and "DUE since 2026-02-01" in r.stdout and "DUE since 2026-02-06" in r.stdout, "due names both clocks when both are past", r.stdout + r.stderr)
        r = subprocess.run([sys.executable, STATE, "--state", st, "due", "--today", "2026-01-31"], capture_output=True, text=True)
        check("next due 2026-02-01" in r.stdout and "next due 2026-02-06" in r.stdout, "and says when each is next due before that", r.stdout + r.stderr)
    finally:
        shutil.rmtree(base, ignore_errors=True)

    print(f"\n{'✓ all passed' if not fails else f'✗ {fails} failed'}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
