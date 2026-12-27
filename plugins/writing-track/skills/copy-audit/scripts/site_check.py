"""site_check.py — the website's copy against the hub. Used by audit_copy.py.

A site repo copies its words from the hub once, when the app is added, and nothing
compares them afterwards. This module finds each app's strings on the site and reports
where they drifted:

  site-map   where on the site an app was found, and the evidence for each place
  site-copy  a site string that no longer matches its sentence in the hub, both shown
             side by side. The sentence is the one in the app's `site/page.md` (card
             sentence, hero claim, meta description; other languages in
             `site/page.<lang>.md`). Only an app with no `site/page.md` yet is compared
             with its profile's "Derived copy" instead
  site-fact  a fact on the site that disagrees with the hub: a language count, a price
             (against prices.json), an old name, a withdrawn app still shown
  site-lang  a site string whose languages disagree: a key one language lacks, a number
             that differs, a different count of sentences

**Nothing is guessed.** An app is tied to a place on the site only by evidence: its
marketing URL resolved through the hub's domain map (`2-marketing/README.md`, then the site's
own README), a path in `prices.json`'s `site_paths`, a catalog card whose link resolves to
one of those places or whose key is named after the slug, a page folder named after the
slug, or a suite page's `<prefix>_url` pointing at the app's page. `site-map` prints the
evidence, so a wrong tie can be seen and corrected at its source.

It reads; it changes nothing. Standard library only.
"""
import glob, html, json, os, re

LANG_COUNT = re.compile(r"\b(\d{1,3})\s+(?:languages|langues|Sprachen|idiomas|lingue)\b|"
                        r"(\d{1,3})\s+שפות", re.I)
PRICE = re.compile(r"[$€£₪]\s?(\d+(?:[.,]\d{2})?)|(\d+(?:[.,]\d{2})?)\s?(?:₪|USD|ILS)")
WITHDRAWN = re.compile(r"REMOVED FROM SALE|WITHDRAWN|NOT BEING DEVELOPED|DISCONTINUED", re.I)
SAYS_WITHDRAWN = re.compile(r"remov|withdraw|no longer|direct download only|covered by|"
                            r"discontinu|replaced by|superseded|הוסר|נמשך|הופסק|כבר לא", re.I)
OLD_NAME = re.compile(r"\((?:was|formerly)\s+([^()]{2,40}?)(?:\s+until[^)]*)?\)", re.I)
SENT_END = re.compile(r"(?<=[.!?])\s+(?=\S)|(?<=[。！？])")
FULLWIDTH = str.maketrans("０１２３４５６７８９", "0123456789")


CJK_LANG = re.compile(r"^(ja|zh|ko)", re.I)
LAYOUT_KEY = re.compile(r"width|height|size|_px$|_w$|_h$|zoom|offset", re.I)


def numbers(text):
    """The numbers a sentence states, written one way: 109,938 and 109.938 and 109 938
    are one number; 6,25 and 6.25 are one number."""
    t = re.sub(r"https?://\S+", "", text).translate(FULLWIDTH)
    out = []
    # Latin letters only around the digits: in Japanese "直近1日" the 1 is still a number.
    for m in re.finditer(r"(?<![A-Za-z0-9.,])\d{1,3}(?:[ ,.\u202f\u00a0]\d{3})+(?![\d])|"
                         r"(?<![A-Za-z0-9.,])\d+(?:[.,]\d+)?(?![A-Za-z0-9])", t):
        n = m.group(0)
        if re.match(r"^\d{1,3}(?:[ ,.\u202f\u00a0]\d{3})+$", n):
            n = re.sub(r"[ ,.\u202f\u00a0]", "", n)
        else:
            n = n.replace(",", ".")
        out.append(n)
    return sorted(out)
WORD = re.compile(r"[A-Za-z֐-׿À-ɏ0-9]+(?:['’][A-Za-z]+)?")
STOP = set("""a an the and or but of to in on for with at by from as is are was were be it its this
that these those you your our we they their there if then than so not no all each every into
over more most can will has have had do does on את של על עם זה זו הוא היא גם או כל לא אם כי אל""".split())

# A page file's label → the slot it fills.
PAGE_SLOTS = [("card", re.compile(r"card|כרטיס", re.I)),
              ("tagline", re.compile(r"hero|כותרת ראשית", re.I))]
PAGE_META = ("short", re.compile(r"^description|^תיאור", re.I))

# A Derived-copy label → the slot it fills. English and Hebrew labels both. Read only for
# an app that has no site/page.md yet.
SLOTS = [("card", re.compile(r"catalog|card|כרטיס", re.I)),
         ("play", re.compile(r"google play|play short", re.I)),
         ("short", re.compile(r"short description|תיאור קצר|meta", re.I)),
         ("oneliner", re.compile(r"one-liner|שורה אחת", re.I)),
         ("tagline", re.compile(r"tagline|hero|כותרת ראשית", re.I))]


# ── reading ────────────────────────────────────────────────────────────────

def read(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except (OSError, UnicodeDecodeError):
        return ""


def strip_tags(s):
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s))).strip()


def norm(s):
    s = strip_tags(s).lower()
    s = s.replace("’", "'").replace("“", '"').replace("”", '"').replace("—", "-").replace("–", "-")
    return re.sub(r"[\s\"'.,:;!?()\-]+", " ", s).strip()


def words(s):
    return {w.lower() for w in WORD.findall(strip_tags(s)) if w.lower() not in STOP and len(w) > 1}


def similarity(a, b):
    wa, wb = words(a), words(b)
    if not wa or not wb:
        return 0.0
    return len(wa & wb) / len(wa | wb)


def flat_json(path):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return {}
    out = {}

    def walk(o, p):
        if isinstance(o, dict):
            for k, v in o.items():
                walk(v, f"{p}.{k}" if p else k)
        elif isinstance(o, list):
            for i, v in enumerate(o):
                walk(v, f"{p}[{i}]")
        elif isinstance(o, str):
            out[p] = o
    walk(data, "")
    return out


def html_segments(path):
    """Visible prose of a hand-written page: headings, paragraphs, list items, the meta
    description. Keyed by element and position, for the report."""
    h = read(path)
    h = re.sub(r"<(script|style)\b.*?</\1>", " ", h, flags=re.S | re.I)
    out = {}
    m = re.search(r'<meta\s+name="description"\s+content="([^"]*)"', h, re.I)
    if m:
        out["meta.description"] = html.unescape(m.group(1))
    for i, m in enumerate(re.finditer(r"<(h1|h2|h3|p|li)\b[^>]*>(.*?)</\1>", h, re.S | re.I)):
        t = strip_tags(m.group(2))
        if len(t) > 3:
            out[f"<{m.group(1).lower()}>#{i}"] = t
    return out


# ── the hub side ───────────────────────────────────────────────────────────

def labelled_bullets(text):
    """[(label, text)] for each `- **Label:** text` bullet. A bullet may run on over
    indented lines; they are joined."""
    bullets = []
    for line in text.splitlines():
        b = re.match(r"^\s*[-*]\s+\*\*(.+?)\*\*\s*(.*)$", line)
        if b:
            bullets.append([b.group(1), b.group(2)])
        elif bullets and bullets[-1] is not None and line.startswith((" ", "\t")) and line.strip():
            bullets[-1][1] += " " + line.strip()
        elif not line.strip() and bullets:
            bullets.append(None)
    out = []
    for item in bullets:
        if item is None:
            continue
        label, text = item
        label = label.rstrip(":").strip()
        text = re.sub(r"\s*\*\([^*]*\)\*\s*$", "", text)          # a trailing *(note)*
        text = re.sub(r"\s*\(\d+\s*(?:chars?|תווים)\)\s*$", "", text)  # (155 chars)
        text = text.strip().strip("`").strip()
        if text:
            out.append((label, text))
    return out


def derived_copy(profile_text):
    """{slot: text} from the profile's Derived copy section (English or Hebrew heading)."""
    m = re.search(r"^## (?:Derived copy|טקסטים נגזרים)[^\n]*\n(.*?)(?=^## |\Z)", profile_text, re.S | re.M)
    if not m:
        return {}
    out = {}
    for label, text in labelled_bullets(m.group(1)):
        for slot, rx in SLOTS:
            if rx.search(label) and slot not in out:
                out[slot] = (label, text)
                break
    return out


def page_copy(page_text):
    """{slot: text} from a page file (`site/page.md`): the card sentence and the hero
    claim wherever they stand, and the description of its `## Meta` section."""
    out = {}
    for label, text in labelled_bullets(page_text):
        for slot, rx in PAGE_SLOTS:
            if rx.search(label) and slot not in out:
                out[slot] = (label, text)
                break
    m = re.search(r"^## (?:Meta|מטא)[^\n]*\n(.*?)(?=^## |\Z)", page_text, re.S | re.M)
    for label, text in labelled_bullets(m.group(1)) if m else []:
        if PAGE_META[1].search(label) and PAGE_META[0] not in out:
            out[PAGE_META[0]] = (label, text)
    return out


def hub_copy(app, profile, profile_he):
    """{lang: (file, {slot: (label, text)})} — the hub's sentences the site is held to.
    From `site/page.md` and each `site/page.<lang>.md`. An app that has no `site/page.md`
    yet has not been moved to it: its profile's Derived copy is read instead."""
    page = read(os.path.join(app, "site", "page.md"))
    if not page:
        return {"en": ("profile.md", derived_copy(profile)),
                "he": ("profile.he.md", derived_copy(profile_he))}
    out = {"en": ("site/page.md", page_copy(page))}
    for f in sorted(glob.glob(os.path.join(app, "site", "page.*.md"))):
        lang = os.path.basename(f)[len("page."):-len(".md")]
        out[lang] = (f"site/page.{lang}.md", page_copy(read(f)))
    return out


def profile_facts(app):
    src = read(os.path.join(app, "profile.md"))
    he = read(os.path.join(app, "profile.he.md"))
    urls = []
    for line in src.splitlines():
        if re.search(r"marketing url", line, re.I):
            urls += re.findall(r"https?://[^\s)>`'\"\]]+", line)
    head = "\n".join(src.splitlines()[:15])
    langs = {int(a or b) for a, b in LANG_COUNT.findall(src + "\n" + he)}
    old = {n.strip(" *_`'\"") for n in OLD_NAME.findall(src)}
    old = {n for n in old if not re.search(r"\d{4}|\bthe\b|\ba\b", n) and len(n.split()) <= 5}
    return {
        "urls": [u.rstrip(".,;") for u in urls],
        "withdrawn": bool(WITHDRAWN.search(head)),
        "langs": langs,
        "old_names": old,
        "copy": hub_copy(app, src, he),
    }


def domain_map(hub, site):
    """{host: folder relative to the site}, from the hub's 2-marketing/README.md, then the
    site's own README deployment table."""
    out = {}

    def add(host, cell):
        host = host.strip().strip("`").lower()
        host = re.sub(r"^https?://", "", host).split("/")[0]
        if not re.match(r"^[a-z0-9.-]+\.[a-z]{2,}$", host):
            return
        m = re.search(r"`?(sites/[\w.-]+)`?", cell)
        folder = m.group(1) if m else ("" if re.search(r"repo root|\(repo root\)", cell, re.I) else None)
        if folder is not None:
            for h in (host, host[4:] if host.startswith("www.") else "www." + host):
                out.setdefault(h, folder)

    for line in read(os.path.join(hub, "2-marketing", "README.md")).splitlines() if hub else []:
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 2:
            add(cells[0], cells[1])
    for line in read(os.path.join(site, "README.md")).splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 3:
            add(cells[2], cells[1])
    return out


def resolve(url, dmap, site):
    """A URL → the site path it is served from, or None. `https://suite.example.test/notes`
    → `sites/suite/notes`; `/apps/clock` → `apps/clock`."""
    m = re.match(r"^(?:https?://([^/]+))?(/[^?#]*)?", url.strip())
    if not m:
        return None
    host, path = (m.group(1) or "").lower(), (m.group(2) or "/")
    if host:
        if host not in dmap:
            return None
        base = dmap[host]
    else:
        base = ""
    parts = [p for p in path.split("/") if p and p not in ("he", "en", "index.html")]
    rel = "/".join([base] + parts if base else parts)
    for cand in (rel, rel + ".html", rel.rstrip("/")):
        if cand and os.path.exists(os.path.join(site, cand)):
            return cand
    if not parts and base:
        return base
    return None


# ── the site side ──────────────────────────────────────────────────────────

def catalog_cards(site):
    """[(key, href, title)] for each card in apps/index.html."""
    h = read(os.path.join(site, "apps", "index.html"))
    out = []
    for m in re.finditer(r'data-i18n="(app\.([a-z0-9]+)\.desc)"', h):
        seg = h[max(0, m.start() - 1500):m.start()]
        a = re.findall(r'<h3[^>]*>\s*<a href="([^"]+)"[^>]*>(.*?)</a>', seg, re.S)
        t = re.findall(r"<h3[^>]*>(.*?)</h3>", seg, re.S)
        href, title = (a[-1][0], a[-1][1]) if a else ("", t[-1] if t else "")
        out.append((m.group(1), m.group(2), href, strip_tags(title)))
    return out


def page_strings(site, rel):
    """{lang: {key: text}} for a page: its i18n/*.json, or its HTML (and he/ HTML)."""
    p = os.path.join(site, rel)
    out = {}
    if os.path.isdir(p):
        for f in sorted(glob.glob(os.path.join(p, "i18n", "*.json"))):
            lang = os.path.basename(f)[:-5]
            if not lang.startswith("_"):
                out[lang] = flat_json(f)
        if not out:
            for lang, f in (("en", os.path.join(p, "index.html")), ("he", os.path.join(p, "he", "index.html"))):
                if os.path.isfile(f):
                    out[lang] = html_segments(f)
    elif os.path.isfile(p) and p.endswith(".html"):
        out["en"] = html_segments(p)
    return out


def suite_cards(site, pages):
    """Cards on a suite home that point at one of the app's pages:
    {(folder, prefix): evidence}. `notes_url: {{__root}}notes/` → prefix `notes`."""
    out = {}
    for f in glob.glob(os.path.join(site, "sites", "*", "i18n", "en.json")):
        folder = os.path.relpath(os.path.dirname(os.path.dirname(f)), site)
        for k, v in flat_json(f).items():
            if not k.endswith("_url"):
                continue
            target = re.sub(r"^\{\{__root\}\}", "", v).strip("/")
            rel = f"{folder}/{target}" if target else None
            if rel and rel in pages:
                out[(folder, k[:-4])] = f"{k} → {rel}/"
    return out


# ── the audit ──────────────────────────────────────────────────────────────

def places_for(app, slug, facts, site, dmap, prices, cards_all=None):
    """Every place on the site tied to this app: {rel_or_key: evidence}."""
    pages, cards = {}, {}
    for u in facts["urls"]:
        r = resolve(u, dmap, site)
        if r is not None:
            pages[r] = f"marketing URL {u}"
    for sp in (prices.get(slug, {}) or {}).get("site_paths", []) if prices else []:
        sp = sp.strip("/")
        if os.path.exists(os.path.join(site, sp)):
            pages.setdefault(sp, "prices.json site_paths")
    for cand in [f"apps/{slug}"] + [os.path.relpath(p, site) for p in glob.glob(os.path.join(site, "sites", "*", slug))]:
        if os.path.isdir(os.path.join(site, cand)):
            pages.setdefault(cand, "page folder named after the slug")
    for key, short, href, title in (cards_all if cards_all is not None else catalog_cards(site)):
        why = None
        r = resolve(href, dmap, site) if href else None
        if r is not None and r in pages:
            why = f"card links to {href}"
        elif href and any(href.rstrip("/") == u.rstrip("/") for u in facts["urls"]):
            why = f"card links to the marketing URL {href}"
        elif short == slug.replace("-", "").lower():
            why = f"card key named after the slug"
        if why:
            cards[key] = (why, title)
    suites = suite_cards(site, pages)
    return pages, cards, suites


def hebrew_share(text):
    letters = re.findall(r"[A-Za-z֐-׿]", text)
    return sum(1 for c in letters if "֐" <= c <= "׿") / len(letters) if letters else 0.0


def compare(label, profile_text, site_text):
    """None when the site says what the hub's sentence says (or a trimmed piece of it), or
    when the two are not in the same language — an untranslated line says nothing about
    the site."""
    if (hebrew_share(profile_text) > 0.5) != (hebrew_share(site_text) > 0.5):
        return None
    a, b = norm(profile_text), norm(site_text)
    if not a or not b or a == b or b in a:
        return None
    s = round(similarity(profile_text, site_text), 2)
    # The same words, trimmed or reordered to fit a heading, are the same sentence.
    if s >= 0.85 and words(site_text) <= words(profile_text):
        return None
    return s


def load_prices(hub):
    try:
        with open(os.path.join(hub, "prices.json"), encoding="utf-8") as f:
            return json.load(f).get("apps", {})
    except (OSError, ValueError, TypeError):
        return {}


def build_index(apps, site, hub):
    """Every app's places, and who else shares each place. A shared page (a suite site,
    one product site several apps share) is judged against all its owners, not one."""
    prices = load_prices(hub)
    dmap = domain_map(hub, site)
    cards_all = catalog_cards(site)
    idx = {"apps": {}, "owners": {}, "prices": prices}
    for app in apps:
        slug = os.path.basename(os.path.normpath(app))
        facts = profile_facts(app)
        pages, cards, suites = places_for(app, slug, facts, site, dmap, prices, cards_all)
        idx["apps"][slug] = {"facts": facts, "pages": pages, "cards": cards, "suites": suites}
        for place in list(pages) + list(cards) + [f"{f}:{p}" for f, p in suites]:
            idx["owners"].setdefault(place, set()).add(slug)
    return idx


def price_values(entry):
    """The prices in one prices.json entry — not its ids."""
    out = set()
    for v in (entry or {}).values():
        v = str(v)
        if re.match(r"^\d{1,4}(\.\d{1,2})?$", v):
            out.add(v)
            if v.endswith((".00", ".0")):
                out.add(v.split(".")[0])
    return out


SLOT_KEYS = {
    "short": re.compile(r"meta.?desc|og.?desc|^description$|meta\.description", re.I),
    "tagline": re.compile(r"hero|tagline|claim|<h1>|^h1|subtitle", re.I),
    "oneliner": re.compile(r"hero|tagline|claim|<h1>|^h1|subtitle", re.I),
}


def audit_site(app, site, idx, show_map=False):
    findings = []
    add = lambda kind, msg: findings.append((kind, msg))
    slug = os.path.basename(os.path.normpath(app))
    me = idx["apps"][slug]
    facts, pages, cards, suites = me["facts"], me["pages"], me["cards"], me["suites"]
    if not (pages or cards or suites):
        return findings, set()
    owners = idx["owners"]
    shared_with = lambda place: sorted(owners.get(place, set()) - {slug})
    if show_map:
        for p, why in sorted(pages.items()):
            also = shared_with(p)
            add("site-map", f"{p or '(site root)'} — {why}" + (f" (shared with {', '.join(also)})" if also else ""))
        for k, (why, _) in sorted(cards.items()):
            also = shared_with(k)
            add("site-map", f"content/en.json {k} — {why}" + (f" (shared with {', '.join(also)})" if also else ""))
        for (folder, pre), why in sorted(suites.items()):
            add("site-map", f"{folder}/i18n/*.json {pre}_* — {why}")

    copy = facts["copy"]
    def prof_for(lang, slot):
        return copy.get(lang, ("", {}))[1].get(slot)
    src_of = lambda lang: copy.get(lang, ("", {}))[0]
    # The second line of a finding names the side: the page file, or the profile.
    side = lambda lang: "page:   " if src_of(lang).startswith("site/") else "profile:"
    texts = []  # (place, where, lang, text)

    # 1. Cards: the catalog (English) and suite homes (every language), against the
    #    hub's card sentence. A card shared by several apps is checked
    #    against none of their sentences: it describes the family, not one of them.
    content = flat_json(os.path.join(site, "content", "en.json"))
    for key, (why, title) in sorted(cards.items()):
        if key not in content:
            continue
        texts.append((key, f"content/en.json {key}", "en", content[key]))
        prof = prof_for("en", "card")
        if prof and not shared_with(key):
            s = compare("card", prof[1], content[key])
            if s is not None:
                add("site-copy", f"content/en.json {key} ≠ {src_of('en')} \"{prof[0]}\" (overlap {s})\n"
                                 f"      site:    {strip_tags(content[key])}\n      {side('en')} {prof[1]}")
    for (folder, pre), why in sorted(suites.items()):
        place = f"{folder}:{pre}"
        for f in sorted(glob.glob(os.path.join(site, folder, "i18n", "*.json"))):
            lang = os.path.basename(f)[:-5]
            if lang.startswith("_"):
                continue
            for k, v in sorted(flat_json(f).items()):
                if not k.startswith(pre + "_") or k.endswith(("_url", "_letter", "_icon", "_img")):
                    continue
                where = f"{folder}/i18n/{lang}.json {k}"
                texts.append((place, where, lang, v))
                prof = prof_for(lang, "card")
                if prof and re.search(r"_(card|desc|text|blurb)$", k):
                    s = compare("card", prof[1], v)
                    if s is not None:
                        add("site-copy", f"{where} ≠ {src_of(lang)} \"{prof[0]}\" (overlap {s})\n"
                                         f"      site:    {strip_tags(v)}\n      {side(lang)} {prof[1]}")

    # 2. Pages: the meta description against the page file's description, the hero
    #    against its hero claim (for an app with no page file yet: the profile's short
    #    description, and its tagline or one-liner). Only those keys: comparing the rest
    #    of a page to these few sentences reports noise.
    for rel in sorted(pages):
        for lang, strings in page_strings(site, rel).items():
            src = src_of(lang)
            for k, v in strings.items():
                texts.append((rel, f"{rel} [{lang}] {k}", lang, v))
            if shared_with(rel):
                continue   # its facts are checked below; its sentences belong to no one app
            reported = set()
            for slot in ("short", "tagline", "oneliner"):
                prof = prof_for(lang, slot)
                cands = {k: v for k, v in strings.items() if SLOT_KEYS[slot].search(k)}
                if not prof or not cands:
                    continue
                if any(compare(slot, prof[1], v) is None for v in cands.values()):
                    continue
                k, v = max(cands.items(), key=lambda kv: similarity(prof[1], kv[1]))
                sim = similarity(prof[1], v)
                if sim >= 0.3 and k not in reported:
                    reported.add(k)
                    add("site-copy", f"{rel} [{lang}] {k} ≠ {src} \"{prof[0]}\" (overlap {round(sim, 2)})\n"
                                     f"      site:    {strip_tags(v)[:400]}\n      {side(lang)} {prof[1]}")

    # 3. Facts.
    seen = {}
    prices = idx["prices"]
    for place, where, lang, v in texts:
        sharers = owners.get(place, {slug}) | {slug}
        if slug != min(sharers):
            continue   # a shared place's facts are reported once, under its first owner
        t = strip_tags(v)
        base = re.sub(r" \[\w+(?:-\w+)?\]| ?/i18n/[\w-]+\.json", "", where)
        for a, b in LANG_COUNT.findall(t):
            n = int(a or b)
            if facts["langs"] and n not in facts["langs"]:
                seen.setdefault(("lang", base, n), []).append(lang)
        allowed = set().union(*(price_values(prices.get(o)) for o in sharers)) if prices else set()
        if any(o in prices for o in sharers):
            for m in PRICE.finditer(t):
                p = (m.group(1) or m.group(2)).replace(",", ".")
                if p not in allowed:
                    seen.setdefault(("price", base, m.group(0).strip()), []).append(lang)
        for old in facts["old_names"]:
            if re.search(r"(?<![\w])" + re.escape(old) + r"(?![\w])", t):
                seen.setdefault(("old", base, old), []).append(lang)
    for (kind, base, val), langs in seen.items():
        langs = ", ".join(sorted(set(langs)))
        if kind == "lang":
            add("site-fact", f"{base} [{langs}]: \"{val} languages\"; the profile says "
                             f"{', '.join(map(str, sorted(facts['langs'])))}")
        elif kind == "price":
            add("site-fact", f"{base} [{langs}]: price {val} is in no prices.json entry for this page "
                             f"— price-sync fixes it")
        else:
            add("site-fact", f"{base} [{langs}]: still uses the old name \"{val}\"")

    if facts["withdrawn"]:
        live = lambda place: [o for o in owners.get(place, set()) - {slug}
                              if not idx["apps"].get(o, {}).get("facts", {}).get("withdrawn")]
        for key in sorted(cards):
            if live(key):
                continue
            if key in content and not SAYS_WITHDRAWN.search(content[key]):
                add("site-fact", f"content/en.json {key}: the profile says this app is withdrawn; "
                                 f"the catalog card does not say so")
        for (folder, pre) in sorted(suites):
            add("site-fact", f"{folder}/i18n/*.json {pre}_*: the profile says this app is withdrawn; "
                             f"the suite card is still there")
        for rel in sorted(pages):
            if live(rel):
                continue
            strings = page_strings(site, rel).get("en", {})
            if strings and not any(SAYS_WITHDRAWN.search(strip_tags(v)) for v in strings.values()):
                add("site-fact", f"{rel}: the profile says this app is withdrawn; the page never says so")

    folders = {os.path.join(rel, "i18n") for rel in pages if os.path.isdir(os.path.join(site, rel, "i18n"))}
    folders |= {os.path.join(folder, "i18n") for folder, _ in suites}
    return findings, folders


def audit_languages(site, folder, only_prefixes=None):
    """Within one i18n folder: English against every other language, key by key."""
    findings = []
    en = flat_json(os.path.join(site, folder, "en.json"))
    if not en:
        return findings
    for f in sorted(glob.glob(os.path.join(site, folder, "*.json"))):
        lang = os.path.basename(f)[:-5]
        if lang in ("en",) or lang.startswith("_"):
            continue
        other = flat_json(f)
        missing = [k for k, v in en.items() if strip_tags(v) and not strip_tags(other.get(k, ""))
                   and not k.endswith(("_url", "_href", "_img", "_src", "_alt_src"))]
        extra = [k for k, v in other.items() if strip_tags(v) and k not in en]
        if missing:
            findings.append(("site-lang", f"{folder}/{lang}.json lacks {len(missing)} key(s) English has: "
                                          f"{', '.join(missing[:6])}" + (" …" if len(missing) > 6 else "")))
        if extra:
            findings.append(("site-lang", f"{folder}/{lang}.json has {len(extra)} key(s) English lacks: "
                                          f"{', '.join(extra[:6])}" + (" …" if len(extra) > 6 else "")))
        for k, v in en.items():
            o = other.get(k)
            if not o or k.endswith(("_url", "_href")) or LAYOUT_KEY.search(k):
                continue
            a, b = strip_tags(v), strip_tags(o)
            na, nb = numbers(a), numbers(b)
            # Japanese, Chinese and Korean write a counter as a digit where English writes
            # "a day" or "weekly": their numbers are not compared.
            if na != nb and not CJK_LANG.match(lang):
                findings.append(("site-lang", f"{folder} {k}: numbers differ — en {', '.join(na) or 'none'}; "
                                              f"{lang} {', '.join(nb) or 'none'}"))
            # Sentence counts only between English and Hebrew: languages that join or split
            # sentences differently (Japanese, Arabic) report their grammar, not a lost claim.
            if lang != "he":
                continue
            sa = len([x for x in SENT_END.split(a) if x.strip()])
            sb = len([x for x in SENT_END.split(b) if x.strip()])
            if max(sa, sb) >= 2 and sa != sb:
                findings.append(("site-lang", f"{folder} {k}: en has {sa} sentence(s), {lang} {sb} — "
                                              f"a claim may be missing on one side"))
    return findings
