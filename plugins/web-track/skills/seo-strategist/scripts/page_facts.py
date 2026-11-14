#!/usr/bin/env python3
"""What a page actually contains — ours beside the ones that outrank it.

    page_facts.py https://www.example.com/tool https://competitor.example/tool https://other.example/guide
    page_facts.py --json <url> …

For each URL, read from the served HTML (no JavaScript is run — which is also what an AI
crawler sees): the title, the h1, the ~200 characters that follow it, the headings, how
many words, whether it carries a table, code, a video or a visible price, its dates, its
structured-data types, and how many links leave it.

It is the mechanical half of a competitor read. It answers "what is on their page that
is not on ours" with facts; whether that difference matters is judgment, and the method
is in ../references/competitors.md. The first URL is treated as ours and the rest are
compared with it.

GET requests only. Standard library only.
"""
import argparse, html, json, re, sys, urllib.error, urllib.parse, urllib.request

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Safari/605.1.15"


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,*/*;q=0.8"})
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            return r.status, r.read(4_000_000).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception as e:
        return 0, str(e)


def text_of(fragment):
    fragment = re.sub(r"(?is)<(script|style|noscript|svg|template)\b.*?</\1>", " ", fragment)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"(?s)<[^>]+>", " ", fragment))).strip()


def facts(url):
    status, page = fetch(url)
    if status != 200:
        return {"url": url, "error": f"answered {status or page}"}
    body = re.search(r"(?is)<body\b.*", page)
    body = body.group(0) if body else page
    main = re.search(r"(?is)<(main|article)\b.*?</\1>", body)
    content = main.group(0) if main else body
    words = text_of(content).split()
    title = re.search(r"(?is)<title[^>]*>(.*?)</title>", page)
    h1 = re.search(r"(?is)<h1\b[^>]*>(.*?)</h1>", body)
    after = text_of(body[h1.end():h1.end() + 6000])[:200] if h1 else ""
    desc = re.search(r'(?is)<meta[^>]+name=["\']description["\'][^>]*content=["\']([^"\']*)', page)
    types, dates = [], {}
    for m in re.finditer(r'(?is)<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', page):
        try:
            data = json.loads(m.group(1))
        except ValueError:
            continue
        stack = data if isinstance(data, list) else [data]
        while stack:
            x = stack.pop()
            if isinstance(x, dict):
                stack.extend(x.get("@graph", []) if isinstance(x.get("@graph"), list) else [])
                t = x.get("@type")
                types += t if isinstance(t, list) else [t] if t else []
                for k in ("datePublished", "dateModified"):
                    if x.get(k):
                        dates[k] = str(x[k])[:10]
    visible_dates = re.findall(r'(?i)<time[^>]+datetime=["\'](\d{4}-\d{2}-\d{2})', body)
    host = urllib.parse.urlparse(url).netloc
    links = re.findall(r'(?i)<a\b[^>]+href=["\'](https?://[^"\']+)', content)
    return {
        "url": url,
        "title": text_of(title.group(1)) if title else "",
        "description": html.unescape(desc.group(1)) if desc else "",
        "h1": text_of(h1.group(1)) if h1 else "",
        "after_h1": after,
        "words": len(words),
        "h2": [text_of(x) for x in re.findall(r"(?is)<h2\b[^>]*>(.*?)</h2>", content)][:30],
        "h3_count": len(re.findall(r"(?i)<h3\b", content)),
        "question_headings": sum(1 for x in re.findall(r"(?is)<h[23]\b[^>]*>(.*?)</h[23]>", content) if "?" in x),
        "has": {
            "table": bool(re.search(r"(?i)<table\b", content)),
            "code": bool(re.search(r"(?i)<pre\b|<code\b", content)),
            "video": bool(re.search(r"(?i)<video\b|youtube\.com/embed|youtube-nocookie\.com/embed|player\.vimeo", content)),
            "images": len(re.findall(r"(?i)<img\b", content)),
            "price": bool(re.search(r"[$€£₪]\s?\d|\d\s?(USD|EUR|ILS)\b|\bfree\b", text_of(content), re.I)),
        },
        "structured_data": sorted(set(types)),
        "dates": {**dates, "visible": sorted(set(visible_dates))[-2:]},
        "links_out": sum(1 for l in links if urllib.parse.urlparse(l).netloc != host),
        "links_in_site": len(re.findall(r'(?i)<a\b[^>]+href=["\'](?!https?://|mailto:|#)', content))
                         + sum(1 for l in links if urllib.parse.urlparse(l).netloc == host),
    }


def show(f, ours):
    print(f"\n{f['url']}")
    if "error" in f:
        print(f"  {f['error']}")
        return
    print(f"  title        {f['title']}")
    print(f"  h1           {f['h1']}")
    print(f"  after h1     {f['after_h1']}")
    print(f"  words        {f['words']:,}   headings: {len(f['h2'])} h2, {f['h3_count']} h3, {f['question_headings']} as questions")
    has = f["has"]
    print("  carries      " + ", ".join(k for k in ("table", "code", "video", "price") if has[k]) +
          f"{', ' if any(has[k] for k in ('table', 'code', 'video', 'price')) else ''}{has['images']} image(s)")
    print(f"  data types   {', '.join(f['structured_data']) or '—'}")
    d = f["dates"]
    print(f"  dates        published {d.get('datePublished', '—')} · modified {d.get('dateModified', '—')} · visible {', '.join(d['visible']) or '—'}")
    print(f"  links        {f['links_out']} out, {f['links_in_site']} within the site")
    if ours and "error" not in ours and f is not ours:
        mine = {h.lower() for h in ours["h2"]}
        extra = [h for h in f["h2"] if h and h.lower() not in mine]
        if extra:
            print("  sections it has that ours does not name:")
            for h in extra[:12]:
                print(f"    · {h}")
        gaps = [k for k in ("table", "code", "video", "price") if has[k] and not ours["has"][k]]
        if gaps:
            print(f"  it carries, ours does not: {', '.join(gaps)}")


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("urls", nargs="+", help="our page first, then the pages to compare with it")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    out = [facts(u) for u in a.urls]
    if a.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return
    for f in out:
        show(f, out[0])


if __name__ == "__main__":
    main()
