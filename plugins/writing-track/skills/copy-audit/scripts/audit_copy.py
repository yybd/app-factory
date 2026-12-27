#!/usr/bin/env python3
"""audit_copy.py — find where an app's surfaces disagree, mechanically.

    python3 audit_copy.py <app-dir>...        # one or more <slug>/ directories
    python3 audit_copy.py --hub <hub-dir>     # every directory there with a profile.md
    python3 audit_copy.py --hub "$APP_HUB" --site "$SITE" --map   # with the website, and
                                                                  # where each app was found

An app directory is laid out as a hub keeps it: `profile.md`, `profile.<lang>.md`,
and `store/{apple,play,microsoft}/…`. For each app it reports:

  locales      which languages each store carries, and which a store is missing
  lang-count   every "N languages" claim, when the numbers differ between surfaces
  leak         placeholders, raw Markdown and carriage returns in plain-text store fields
  spelling     British spelling inside an en-US store field
  profile-pair versions, prices, dates and URLs the profile and its translation disagree on

With a site repo (`--site`, or `$SITE`), also the website against the hub — see
site_check.py: site-copy, site-fact, site-lang, and site-map with `--map`. Without one
the site check is skipped, and the report says so.

It reads; it changes nothing. Every line is a candidate: a store may lack a language on
purpose, and a translation may state a price differently and still agree. Only a reader
can say which. A clean report means none of these mechanical checks fired — not that the
surfaces agree on features, platforms or claims, which is most of the audit.

Standard library only.
"""
import argparse, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import site_check  # noqa: E402  (beside this file)

STORES = ("apple", "play", "microsoft")
TEXT_EXT = (".txt",)
# Store fields that are not prose and are not compared.
SKIP_FILES = {"keywords.txt", "copyright.txt", "primary_category.txt", "secondary_category.txt",
              "marketing_url.txt", "support_url.txt", "privacy_url.txt", "video.txt",
              "testing_notes.txt"}
SKIP_DIRS = {"review_information", "resolution-center", "drafts"}

# Case-sensitive on purpose: "todo" is Spanish and Portuguese for "all".
PLACEHOLDER = re.compile(r"\bTODO\b|\bTBD\b|\bFIXME\b|\bXXX\b|\{\{[^}]*\}\}|\[placeholder\]|"
                         r"\[[Ii]nsert[^\]]*\]|[Ll]orem ipsum")
# A bare capital N standing where a number belongs: "N languages", "up to N".
BARE_N = re.compile(r"(?:^|[\s(])N(?=\s+[a-zA-Z֐-׿])")
MARKDOWN = re.compile(r"\*\*[^*\n]+\*\*|^#{1,6} |`[^`\n]+`|\[[^\]\n]+\]\([^)\n]+\)", re.M)
BRITISH = re.compile(r"\b(licence[ds]?|recognis\w*|normalis\w*|organis\w*|customis\w*|"
                     r"optimis\w*|prioritis\w*|synchronis\w*|visualis\w*|personalis\w*|"
                     r"minimis\w*|maximis\w*|categoris\w*|summaris\w*|analys(?:e|es|ed|ing)|"
                     r"colour\w*|behaviour\w*|favourite\w*|centre[sd]?|cancelled|cancelling|"
                     r"travelled|labelled|modelled|catalogue[sd]?|dialogue box|grey)\b", re.I)
LANG_COUNT = re.compile(r"\b(\d{1,3})\s+(?:languages|langues|Sprachen|idiomas|lingue)\b|"
                        r"(\d{1,3})\s+שפות", re.I)
VERSION = re.compile(r"(?<![\w.])\d+\.\d+(?:\.\d{1,3})?(?![\w.])")
SEMVER = re.compile(r"(?<![\w.])\d+\.\d+\.\d+(?![\w.])")
# The profile's own pricing bullet (`- **Pricing:** …` / `- **מחיר:** …`), not every line
# that mentions a price: competitor research quotes dozens.
PRICING_LINE = re.compile(r"^\s*[-*]\s+\*\*(?:Pricing|Price|מחיר|תמחור)[^*]*\*\*.*$", re.I | re.M)
EU_DATE = re.compile(r"\b(\d{1,2})\.(\d{1,2})\.(20\d\d)\b")
PRICE = re.compile(r"(?:[$€£₪]\s?\d+(?:[.,]\d{2})?|\d+(?:[.,]\d{2})?\s?(?:USD|EUR|ILS|₪))")
DATE = re.compile(r"\b20\d\d-\d\d-\d\d\b")
URL = re.compile(r"https?://[^\s)>\]`'\"]+")

# Store directory names → one language code, so Apple's `he`, Play's `iw-IL` and
# Microsoft's `he` count as the same language.
ALIASES = {"iw": "he", "nb": "no", "zh-cn": "zh-hans", "zh-tw": "zh-hant", "zh-hk": "zh-hant"}


def lang_of(locale):
    """A language, not a listing: es-ES, es-MX and es are one language. Stores split
    regions differently (Apple has en-GB and es-MX, Microsoft a bare `es`), so comparing
    regions reports the stores' shapes rather than a missing language."""
    l = locale.lower().replace("_", "-")
    if l in ALIASES:
        return ALIASES[l]
    if l.startswith("zh-"):
        return "zh-hant" if l in ("zh-hant", "zh-tw", "zh-hk") else "zh-hans"
    base = l.split("-")[0]
    return ALIASES.get(base, base)


def first_date(text):
    m = DATE.search("\n".join(text.splitlines()[:20]))
    return m.group(0) if m else None


def pricing(text):
    out = set()
    for line in PRICING_LINE.findall(text):
        out |= {re.sub(r"\s", "", x).replace(",", ".") for x in PRICE.findall(line)}
    return out


def urlhost(u):
    return re.sub(r"^https?://", "", u).split("/")[0].split("?")[0].lower()


def read(path):
    try:
        with open(path, encoding="utf-8", newline="") as f:
            return f.read()
    except (OSError, UnicodeDecodeError):
        return ""


def store_locale_dirs(app, store):
    """{locale: dir} for a store's listing locales."""
    base = os.path.join(app, "store", store)
    cand = os.path.join(base, "metadata") if store in ("apple", "play") else base
    out = {}
    if not os.path.isdir(cand):
        return out
    for name in sorted(os.listdir(cand)):
        p = os.path.join(cand, name)
        if os.path.isdir(p) and name not in SKIP_DIRS and re.match(r"^[a-zA-Z]{2,3}([-_][A-Za-z]{2,4})?$", name):
            out[name] = p
    return out


def store_text_files(app):
    """Every prose .txt under store/, with its store and locale where known."""
    root = os.path.join(app, "store")
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        rel = os.path.relpath(dirpath, root).split(os.sep)
        store = rel[0] if rel and rel[0] in STORES else None
        for fn in filenames:
            if not fn.endswith(TEXT_EXT) or fn in SKIP_FILES:
                continue
            path = os.path.join(dirpath, fn)
            locale = None
            for part in reversed(rel + [os.path.splitext(fn)[0]]):
                if re.match(r"^[a-z]{2,3}([-_][A-Za-z]{2,4})?$", part, re.I) and part not in STORES:
                    locale = part
                    break
            yield store, locale, path


GLOSS_LANG = re.compile(r"^##\s+.*\(`([A-Za-z]{2,3}(?:[-_][A-Za-z]{2,4})?)`\)\s*$")


def glossary_terms(app):
    """{lang: [(source term, term)]} from <app>/glossary.md — translate-copy's file."""
    out, lang = {}, None
    for line in read(os.path.join(app, "glossary.md")).splitlines():
        m = GLOSS_LANG.match(line)
        if m:
            lang = lang_of(m.group(1))
            continue
        if line.startswith("## "):
            lang = None
        if not lang or not line.startswith("|"):
            continue
        cells = [c.strip().strip("`") for c in line.strip().strip("|").split("|")]
        if len(cells) < 2 or cells[0].lower() == "source term" or set(cells[0]) <= set("-: "):
            continue
        src, term = cells[0], cells[1]
        if src and term and "<" not in src and "<" not in term and term != "…":
            out.setdefault(lang, []).append((src, term))
    return out


def has_term(text, term):
    """Whole-word for Latin terms; plain containment otherwise (a prefix letter in Hebrew)."""
    if re.fullmatch(r"[\x00-\x7F]+", term):
        return re.search(r"(?<![A-Za-z])" + re.escape(term) + r"(?![A-Za-z])", text, re.I) is not None
    return term in text


def strings_blob(path):
    """Every string file under the app's catalog path, as one text."""
    if os.path.isfile(path):
        return read(path)
    parts = []
    for dirpath, dirnames, filenames in os.walk(path):
        dirnames[:] = [d for d in dirnames if d not in ("node_modules", "build", ".git", "Pods", "DerivedData")]
        for fn in filenames:
            if fn.endswith((".xcstrings", ".strings", ".stringsdict", ".xml", ".json", ".js", ".mjs",
                            ".ts", ".tsx", ".html", ".resw", ".arb")):
                parts.append(read(os.path.join(dirpath, fn)))
    return "\n".join(parts)


def audit_terms(app, strings, add, relp):
    """The glossary against the app's own strings, and against each listing.

    The app's words lead: a term the glossary holds must be the one the app shows, and a
    listing that talks about the same thing in another word is the store drifting from
    the app. Both are candidates — an inflected form or a sentence that never needed the
    term reads as a miss here.
    """
    terms = glossary_terms(app)
    if not terms:
        return
    if strings:
        blob = strings_blob(strings)
        if not blob.strip():
            add("term", f"no string files found under {strings} — the app's strings were not compared")
        else:
            seen = set()
            for lang, rows in sorted(terms.items()):
                for src, term in rows:
                    if src not in seen and not has_term(blob, src):
                        add("term", f"glossary source term not in the app's strings: '{src}'")
                    seen.add(src)
                    if not has_term(blob, term):
                        add("term", f"glossary `{lang}` term not in the app's strings: '{term}' (for '{src}')")
    # each listing file against the same file in the source language
    by_key = {}
    for store, locale, path in store_text_files(app):
        if store and locale:
            rel = os.path.relpath(path, os.path.join(app, "store", store))
            key = (store, re.sub(r"(^|[/\\.])" + re.escape(locale) + r"(?=[/\\.]|$)", r"\1*", rel))
            by_key.setdefault(key, {})[lang_of(locale)] = path
    for key, files in sorted(by_key.items()):
        src_path = files.get("en")
        if not src_path:
            continue
        src_text = read(src_path)
        for lang, rows in sorted(terms.items()):
            path = files.get(lang)
            if not path or lang == "en":
                continue
            text = read(path)
            for src, term in rows:
                if has_term(src_text, src) and not has_term(text, term):
                    add("term", f"{relp(path)}: no '{term}' where the source says '{src}' "
                                f"(glossary `{lang}`)")


def group(findings):
    """One line per repeated finding: the same placeholder in twelve release notes is one
    fact, reported once with its count and the first files."""
    out, seen = [], {}
    for kind, msg in findings:
        if kind in ("leak", "spelling") and ": " in msg:
            path, body = msg.split(": ", 1)
            key = (kind, body)
            if key in seen:
                if path not in seen[key]:
                    seen[key].append(path)
                continue
            seen[key] = [path]
            out.append((kind, key))
        else:
            out.append((kind, msg))
    res = []
    for kind, m in out:
        if isinstance(m, tuple):
            paths = seen[m]
            where = paths[0] if len(paths) == 1 else f"{len(paths)} files ({', '.join(paths[:2])} …)"
            res.append((kind, f"{m[1]} — {where}"))
        else:
            res.append((kind, m))
    return res


def audit_app(app, strings=None):
    findings = []
    name = os.path.basename(os.path.normpath(app))
    add = lambda kind, msg: findings.append((kind, msg))
    relp = lambda p: os.path.relpath(p, app)

    # locales
    langs = {}
    for store in STORES:
        dirs = store_locale_dirs(app, store)
        if dirs:
            langs[store] = {lang_of(l) for l in dirs}
    if len(langs) > 1:
        every = set().union(*langs.values())
        for store, have in langs.items():
            missing = sorted(every - have)
            if missing:
                add("locales", f"store/{store} has {len(have)} languages; missing {', '.join(missing)}")

    # lang-count claims, across the profile and every store field
    claims = {}
    sources = [os.path.join(app, f) for f in sorted(os.listdir(app)) if re.match(r"profile(\.[\w-]+)?\.md$", f)]
    texts = list(store_text_files(app))
    for p in sources + [t[2] for t in texts]:
        for m in LANG_COUNT.finditer(read(p)):
            n = int(m.group(1) or m.group(2))
            claims.setdefault(n, []).append(relp(p))
    if len(claims) > 1:
        for n in sorted(claims):
            where = sorted(set(claims[n]))
            add("lang-count", f"\"{n} languages\" in {len(where)} file(s): {', '.join(where[:4])}"
                              + (" …" if len(where) > 4 else ""))

    # leaks and spelling
    for store, locale, p in texts:
        s = read(p)
        if not s:
            continue
        if "\r" in s:
            add("leak", f"{relp(p)}: carriage return (\\r)")
        for m in PLACEHOLDER.finditer(s):
            add("leak", f"{relp(p)}: placeholder {m.group(0)!r}")
        if locale is None or not re.match(r"^(zh|ja|ko)", locale, re.I):
            for m in BARE_N.finditer(s):
                ctx = s[max(0, m.start() - 20):m.end() + 20].replace("\n", " ").strip()
                add("leak", f"{relp(p)}: a bare N where a number belongs — …{ctx}…")
        # IAP files carry `#` comment lines and config notes beside the display text.
        for m in ([] if "/iap/" in p.replace(os.sep, "/") else MARKDOWN.finditer(s)):
            add("leak", f"{relp(p)}: raw Markdown {m.group(0)[:40]!r} in a plain-text field")
        if locale and locale.lower() in ("en-us", "en"):
            words = sorted({m.group(0).lower() for m in BRITISH.finditer(s)})
            if words:
                add("spelling", f"{relp(p)}: British spelling in en-US: {', '.join(words)}")

    # profile pair — only what a stale translation gets wrong and a faithful one never
    # does. Comparing every number reports research notes and decimals a translation
    # rightly leaves out, and a report of 72 such lines is a report nobody reads.
    prof = os.path.join(app, "profile.md")
    if os.path.isfile(prof):
        iso = lambda t: EU_DATE.sub(lambda m: f"{m.group(3)}-{int(m.group(2)):02d}-{int(m.group(1)):02d}", t)
        src = iso(read(prof))
        for f in sorted(os.listdir(app)):
            m = re.match(r"profile\.([\w-]+)\.md$", f)
            if not m:
                continue
            tr = iso(read(os.path.join(app, f)))
            # 1. The header's date: the first date in the first lines of each file.
            da, db = first_date(src), first_date(tr)
            if da and db and da != db:
                add("profile-pair", f"profile.md last updated {da}, {f} {db}")
            # 2. Three-part versions, both ways.
            va, vb = set(SEMVER.findall(src)), set(SEMVER.findall(tr))
            if va - vb:
                add("profile-pair", f"version in profile.md, not in {f}: {', '.join(sorted(va - vb))}")
            if vb - va:
                add("profile-pair", f"version in {f}, not in profile.md: {', '.join(sorted(vb - va))}")
            # 3. Prices on the pricing lines.
            pa, pb = pricing(src), pricing(tr)
            if pa != pb and (pa or pb):
                add("profile-pair", f"pricing lines differ — profile.md: {', '.join(sorted(pa)) or 'none'}; "
                                    f"{f}: {', '.join(sorted(pb)) or 'none'}")
            # 4. A host the translation links to that the source no longer does: an old domain.
            ha = {urlhost(u) for u in URL.findall(src)}
            hb = {urlhost(u) for u in URL.findall(tr)}
            if hb - ha:
                add("profile-pair", f"host in {f}, not in profile.md: {', '.join(sorted(hb - ha))}")
    audit_terms(app, strings, add, relp)
    return name, group(findings)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("apps", nargs="*", help="app directories (each holding profile.md and/or store/)")
    ap.add_argument("--hub", help="audit every directory in this hub that holds a profile.md")
    ap.add_argument("--only", help="comma-separated kinds to report (locales,lang-count,leak,spelling,"
                                   "profile-pair,term,site-copy,site-fact,site-lang,site-map)")
    ap.add_argument("--strings", help="the app's string catalog, or the folder that holds it, in the app's "
                                      "repo: compare the glossary's terms with what the app shows (one app only)")
    ap.add_argument("--site", help="the website repo to compare (default: $SITE)")
    ap.add_argument("--no-site", action="store_true", help="skip the website check")
    ap.add_argument("--map", action="store_true", help="print where on the site each app was found, and why")
    a = ap.parse_args()
    site = None if a.no_site else (a.site or os.environ.get("SITE") or None)
    if site and not os.path.isdir(site):
        print(f"✗ --site is not a directory: {site}")
        return 2

    apps = list(a.apps)
    if a.hub:
        for d in sorted(os.listdir(a.hub)):
            p = os.path.join(a.hub, d)
            if os.path.isfile(os.path.join(p, "profile.md")):
                apps.append(p)
    if not apps:
        ap.print_usage()
        return 2
    only = set(a.only.split(",")) if a.only else None
    hub = a.hub or os.environ.get("APP_HUB") or os.path.dirname(os.path.abspath(apps[0]))

    total = 0
    clean = []
    folders = set()
    apps = [x for x in apps if os.path.isdir(x) or print(f"✗ not a directory: {x}")]
    idx = site_check.build_index(apps, site, hub) if site else None
    for app in apps:
        name, f = audit_app(app, a.strings if len(apps) == 1 else None)
        if site:
            sf, fo = site_check.audit_site(app, site, idx, show_map=a.map)
            f = f + sf
            folders |= fo
        if only:
            f = [x for x in f if x[0] in only]
        if not f:
            clean.append(name)
            continue
        total += len(f)
        print(f"\n── {name} ── {len(f)} candidate(s)")
        for kind, msg in f:
            print(f"  {kind:<12} {msg}")
    if site:
        lang = []
        for folder in sorted(folders):
            lang += site_check.audit_languages(site, folder)
        if only:
            lang = [x for x in lang if x[0] in only]
        if lang:
            total += len(lang)
            print(f"\n── the site's languages ── {len(lang)} candidate(s)")
            for kind, msg in lang:
                print(f"  {kind:<12} {msg}")
    else:
        print("\nThe website was not checked: $SITE is not set (pass --site <repo>).")
    print(f"\n{total} candidate(s) across {len(apps)} app(s); no mechanical finding in {len(clean)}.")
    print("Each line is a candidate, not a verdict. Features, platforms and claims are not checked "
          "here: read the surfaces side by side.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
