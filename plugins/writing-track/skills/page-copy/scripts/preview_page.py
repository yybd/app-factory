#!/usr/bin/env python3
"""Render a page file (page.md) as one plain HTML page, for the owner to read.

    python3 preview_page.py <page.md> [--out <dir>] [--open]

It is a proof, not the site: every slot is shown in its place on the page with its name
and its word count beside it, so the owner approves words and position together. The
Brief and Meta sections are shown as tables at the end. Standard library only.

Facts in braces ({price}, {min-os}) are filled from the front matter's `facts:`. A price
written as `prices.json → a.b.c` is looked up in $APP_HUB/prices.json when that exists;
otherwise the key is shown. Media paths are resolved beside the page file, then one and
two folders up (a hub keeps `site/page.md` and `media/` side by side under the app).
"""
import html, json, os, re, sys, webbrowser

LIMITS = {  # words; mirrors the table in SKILL.md
    "eyebrow": 8, "hero headline": 8, "subhead": 25, "primary action": 5,
    "secondary action": 5, "action": 5, "caption": 12, "limit": 25, "shows": 30,
    "feature heading": 8, "card sentence": 20,
}
CHAR_LIMITS = {"title": 60, "description": 155}
RTL = {"he", "ar", "fa", "ur"}


def front_matter(text):
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        return {}, {}, text
    meta, facts, in_facts = {}, {}, False
    for line in m.group(1).splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if re.match(r"facts:\s*$", line):
            in_facts = True
            continue
        kv = re.match(r"(\s*)([\w-]+):\s*(.*)$", line)
        if not kv:
            continue
        value = re.sub(r"\s+#.*$", "", kv.group(3)).strip()
        if in_facts and kv.group(1):
            facts[kv.group(2)] = value
        else:
            in_facts = False
            meta[kv.group(2)] = value
    return meta, facts, text[m.end():]


def price(value):
    m = re.match(r"prices\.json\s*(?:→|->)\s*([\w.\-]+)((?:\[\"[^\"\]]+\"\])*)", value)
    hub = os.environ.get("APP_HUB", "")
    if not m or not hub:
        return value
    try:
        node = json.load(open(os.path.join(hub, "prices.json")))
        for part in m.group(1).split(".") + re.findall(r'\["([^"\]]+)"\]', m.group(2)):
            node = node[part]
        return "$" + str(node) if re.fullmatch(r"[\d.]+", str(node)) else str(node)
    except (OSError, KeyError, TypeError, ValueError):
        return value


def media(path, base, out_dir):
    for up in ("", "..", os.path.join("..", "..")):
        p = os.path.normpath(os.path.join(base, up, path))
        if os.path.exists(p):
            return os.path.relpath(p, out_dir)  # relative: works from a file and from a local server
    return None


def inline(s, facts):
    s = re.sub(r"\{([\w-]+)\}", lambda m: facts.get(m.group(1), m.group(0)), s)
    s = html.escape(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", s)


def count(label, value):
    words = len([w for w in re.sub(r"`[^`]*`\s*[—-]?", "", value).split() if re.search(r"\w", w)])
    key = label.lower()
    if key in CHAR_LIMITS:
        n, cap, unit = len(value), CHAR_LIMITS[key], "chars"
    elif key in LIMITS:
        n, cap, unit = words, LIMITS[key], "words"
    else:
        return f"{words} words", False
    return f"{n}/{cap} {unit}", n > cap


def tag(label, value):
    note, over = count(label, value)
    cls = "slot over" if over else "slot"
    return f'<span class="{cls}">{html.escape(label)} · {note}</span>'


def render(path, out_dir):
    text = open(path, encoding="utf-8").read()
    meta, facts, body = front_matter(text)
    facts = {k: price(v) if k.startswith("price") else v for k, v in facts.items()}
    base = os.path.dirname(os.path.abspath(path))
    lang = meta.get("lang", "en")
    out, tables, section, para = [], [], "", []

    def flush():
        if para:
            joined = " ".join(para)
            if not joined.startswith("<"):
                target = tables if section in ("Brief", "Meta") else out
                target.append(f"<p>{tag('text', joined)}{inline(joined, facts)}</p>")
            para.clear()

    for line in body.splitlines():
        if m := re.match(r"# (.+)", line):
            out.append(f'<p class="app">{html.escape(m.group(1))}</p>')
        elif m := re.match(r"## (.+)", line):
            flush()
            section = m.group(1).strip()
            target = tables if section in ("Brief", "Meta") else out
            target.append(f'<h2 class="sec">{html.escape(section)}</h2>')
        elif m := re.match(r"### (.+)", line):
            flush()
            kind = "feature heading" if section == "Features" else "heading"
            out.append(f"<h3>{tag(kind, m.group(1))}{inline(m.group(1), facts)}</h3>")
        elif m := re.match(r"- \*\*(.+?):\*\*\s*(.*)", line):
            flush()
            label, value = m.group(1), m.group(2)
            if section in ("Brief", "Meta"):
                note = "" if section == "Brief" else tag(label, value)
                tables.append(f"<p class='row'><b>{html.escape(label)}</b> {note}{inline(value, facts)}</p>")
            elif label.lower() == "shows":
                f = re.match(r"`([^`]+)`\s*[—-]?\s*(.*)", value)
                src = media(f.group(1), base, out_dir) if f else None
                alt = f.group(2) if f else value
                img = f'<img src="{src}" alt="">' if src else f'<p class="missing">no file: {html.escape(f.group(1) if f else value)}</p>'
                out.append(f"<figure>{img}<figcaption>{tag('shows', alt)}{inline(alt, facts)}</figcaption></figure>")
            elif label.lower() == "hero headline":
                out.append(f"<h1>{tag(label, value)}{inline(value, facts)}</h1>")
            elif "action" in label.lower():
                out.append(f"<p>{tag(label, value)}<span class='btn'>{inline(value, facts)}</span></p>")
            else:
                out.append(f"<p class='row'>{tag(label, value)}{inline(value, facts)}</p>")
        elif m := re.match(r"(?:- |\d+\. )(.+)", line):
            flush()
            out.append(f"<p class='li'>{tag('item', m.group(1))}{inline(m.group(1), facts)}</p>")
        elif line.strip():
            para.append(line.strip())
        else:
            flush()
    flush()
    direction = "rtl" if lang.split("-")[0] in RTL else "ltr"
    css = """body{font:17px/1.6 -apple-system,system-ui,sans-serif;max-width:760px;margin:40px auto;padding:0 20px;color:#1d1d1f}
h1{font-size:2.3rem;line-height:1.15;margin:.2em 0}h3{font-size:1.3rem;margin:1.6em 0 .2em}
.sec{font:600 .75rem ui-monospace,monospace;text-transform:uppercase;letter-spacing:.12em;color:#888;border-top:1px solid #ddd;padding-top:14px;margin-top:44px}
.slot{display:block;font:.68rem ui-monospace,monospace;color:#999;letter-spacing:.02em}.slot.over{color:#c00;font-weight:700}
.btn{display:inline-block;background:#1d1d1f;color:#fff;border-radius:10px;padding:8px 16px}
figure{margin:14px 0}img{max-width:min(100%,420px);border:1px solid #ddd;border-radius:12px;display:block}
figcaption,.li,.row{color:#444}.missing{color:#c00}.app{font-weight:600;color:#888;margin:0}
.review{background:#fff4d6;padding:10px 14px;border-radius:8px;font-size:.9rem}"""
    note = f"Proof of {os.path.basename(path)} · {meta.get('date', '')} · every slot is labelled with its name and length; red is over its limit."
    return (f'<!DOCTYPE html><html lang="{lang}" dir="{direction}"><meta charset="utf-8">'
            f"<title>Proof — {html.escape(os.path.basename(path))}</title><style>{css}</style>"
            f'<p class="review" dir="ltr">{html.escape(note)}</p>' + "\n".join(out + tables) + "</html>")


def main(argv):
    if not argv or argv[0].startswith("-"):
        sys.exit(__doc__)
    src = argv[0]
    out_dir = argv[argv.index("--out") + 1] if "--out" in argv else os.path.dirname(os.path.abspath(src))
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, os.path.splitext(os.path.basename(src))[0] + ".proof.html")
    open(dest, "w", encoding="utf-8").write(render(src, out_dir))
    print(dest)
    if "--open" in argv:
        webbrowser.open("file://" + dest)


if __name__ == "__main__":
    main(sys.argv[1:])
