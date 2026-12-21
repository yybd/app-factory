#!/usr/bin/env python3
"""
scan_android_strings.py — audit the in-app localization of an Android project.

Reads every `res/values*/` folder of the project's modules (strings, plurals and
string-arrays, in any XML file there) and reports, against the default `values/`:

  completeness   keys missing, extra, empty or untranslated (identical to the default)
                 in each locale; a translatable key a locale lacks falls back to the
                 default language on screen, without an error
  format         format arguments (%1$s, %d) that differ between a translation and its
                 source — the app crashes or shows the wrong value when it formats them
  plurals        a <plurals> without `other`, or without a category the language needs
  escaping       an apostrophe or a quote aapt will reject or swallow
  qualifiers     one language in two folders (values-iw and values-he, values-in and
                 values-id): two copies that drift apart
  locale config  the per-app language list (res/xml locales_config, Android 13+) and the
                 build's locale filter against the folders that exist
  code           R.string / @string keys used but never defined, keys defined but never
                 used, and literal UI text in Kotlin, Java and layout XML (candidates)
  wrapper        a Capacitor, Tauri or React Native project, whose interface text lives in
                 the web or JavaScript layer, not here

Every line is a candidate, not a verdict.

Usage: python3 scan_android_strings.py <project-root> [--json]
Stdlib only.
"""

import argparse
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

SKIP_DIRS = {".git", "build", ".gradle", "node_modules", ".idea", ".tauri", "Pods",
             "intermediates", "generated", ".cxx", "worktrees"}
TOOLS_NS = "http://schemas.android.com/tools"
ANDROID_NS = "http://schemas.android.com/apk/res/android"

# A locale qualifier: `en`, `en-rGB`, `b+sr+Latn`. Anything else (night, v21, land,
# sw600dp, hdpi) is not a language and is ignored.
LOCALE_Q = re.compile(r"^(?:([a-z]{2,3})(?:-r([A-Z]{2}))?|b\+[a-zA-Z0-9+]+)$")

# Old ISO codes Android has always used, and their new forms. One language in both
# folders is two copies.
OLD_CODES = {"iw": "he", "in": "id", "ji": "yi"}

# Plural categories each language needs (CLDR). Only languages whose rules are long
# settled are listed; for the rest, only `other` is checked. Android's ICU version can
# lag CLDR, so a missing category is a candidate, never an error.
PLURALS = {
    "one_other": "en de nl sv da nb no fi et el hu it es pt ca bg tr ka hy az kk ur hi bn "
                 "fa ta te ml kn mr gu sw af sq eu gl is",
    "other": "ja zh ko th vi id in ms lo my km",
    "one_two_other": "he iw",
    "one_few_many_other": "ru uk be pl cs sk lt",
    "zero_one_two_few_many_other": "ar cy",
    "one_few_other": "ro",
    "one_many_other": "fr",
}
PLURAL_NEEDS = {}
for cats, langs in PLURALS.items():
    for lang in langs.split():
        PLURAL_NEEDS[lang] = set(cats.split("_"))

FORMAT = re.compile(r"%(?:(\d+)\$)?[-#+ 0,(]*\d*(?:\.\d+)?([sSdfeExXoc%bBhHn])")
STRING_RAW = re.compile(r"<string\b([^>]*)>(.*?)</string>", re.S)
ITEM_RAW = re.compile(r"<item\b[^>]*>(.*?)</item>", re.S)
NAME_ATTR = re.compile(r'\bname\s*=\s*"([^"]+)"')

R_REF = re.compile(r"\bR\.(?:string|plurals|array)\.([A-Za-z0-9_]+)")
XML_REF = re.compile(r"@(?:string|plurals|array)/([A-Za-z0-9_.]+)")
HARDCODED_CODE = re.compile(
    r"""\b(?:Text|Button|Toast\.makeText|setText|setTitle|setMessage|setContentTitle|"""
    r"""setContentText|Snackbar\.make)\s*\([^"\n]{0,40}"([^"\n]*[A-Za-z\u0590-\u05FF\u0600-\u06FF][^"\n]*)\""""
    r"""|\b(?:contentDescription|label|title|text|placeholder)\s*=\s*"([^"\n]*[A-Za-z][^"\n]*)\""""
)
HARDCODED_XML = re.compile(
    r'android:(?:text|hint|contentDescription|title|label)\s*=\s*"(?![@?])([^"]*[A-Za-z][^"]*)"')


def walk(root):
    for dp, dns, fns in os.walk(root):
        dns[:] = sorted(d for d in dns if d not in SKIP_DIRS and not d.startswith("."))
        yield dp, fns


def rel(root, p):
    return os.path.relpath(p, root)


def locale_of(folder):
    """`values-he` → 'he'; `values-en-rGB` → 'en-GB'; `values` → ''; `values-night` → None."""
    if folder == "values":
        return ""
    quals = folder.split("-")[1:]
    lang = None
    i = 0
    while i < len(quals):
        q = quals[i]
        if q.startswith("b+"):
            return q[2:].replace("+", "-")
        if re.fullmatch(r"[a-z]{2,3}", q) and lang is None and q not in ("ldrtl", "ldltr", "car"):
            lang = q
            if i + 1 < len(quals) and re.fullmatch(r"r[A-Z]{2}", quals[i + 1]):
                lang += "-" + quals[i + 1][1:]
                i += 1
        i += 1
    if lang is None:
        return None
    # Any other qualifier beside the language (values-he-night) makes it a variant, not
    # the locale's main folder.
    others = [q for q in quals if q != lang.split("-")[0] and not re.fullmatch(r"r[A-Z]{2}", q)]
    return lang if not others else None


def text_of(el):
    """The visible text of a <string>, inline tags (xliff:g, b, i) included."""
    return "".join(el.itertext()).strip()


def parse_values(path):
    """{key: entry} for strings, plurals and arrays in one values XML file."""
    out = {}
    try:
        with open(path, encoding="utf-8") as f:
            raw = f.read()
        tree = ET.fromstring(raw)
    except (OSError, ET.ParseError, UnicodeDecodeError) as e:
        return out, f"cannot parse ({e.__class__.__name__}: {str(e)[:80]})"
    if tree.tag != "resources":
        return out, None
    raws = {}
    for m in STRING_RAW.finditer(raw):
        n = NAME_ATTR.search(m.group(1))
        if n:
            raws[n.group(1)] = (m.group(1), m.group(2))
    for el in tree:
        name = el.get("name")
        if not name:
            continue
        translatable = el.get("translatable", "true") != "false"
        ignore = el.get(f"{{{TOOLS_NS}}}ignore", "")
        if "MissingTranslation" in ignore:
            translatable = False
        if el.tag == "string":
            attrs, inner = raws.get(name, ("", ""))
            out[name] = {"kind": "string", "text": text_of(el), "raw": inner,
                         "translatable": translatable, "file": path}
        elif el.tag == "plurals":
            items = {it.get("quantity"): text_of(it) for it in el if it.tag == "item"}
            out[name] = {"kind": "plurals", "items": items, "translatable": translatable, "file": path}
        elif el.tag in ("string-array", "array"):
            items = [text_of(it) for it in el if it.tag == "item"]
            out[name] = {"kind": "array", "items": items, "translatable": translatable, "file": path}
    return out, None


def formats(text):
    """The format arguments a string takes, by position: ['1s', '2d'] or ['s', 'd']."""
    args = []
    pos = 0
    for m in FORMAT.finditer(text or ""):
        conv = m.group(2)
        if conv in "%n":
            continue
        if m.group(1):
            args.append(f"{m.group(1)}{conv.lower()}")
        else:
            pos += 1
            args.append(f"{pos}{conv.lower()}")
    return sorted(set(args))


def escaping(raw):
    """Problems aapt has with a raw <string> body."""
    body = re.sub(r"<!\[CDATA\[.*?\]\]>", "", raw, flags=re.S)
    body = re.sub(r"<[^>]+>", "", body)
    s = body.strip()
    if s.startswith('"') and s.endswith('"') and len(s) >= 2:
        return None
    if re.search(r"(?<!\\)'", body):
        return "an apostrophe not escaped as \\' — aapt rejects it"
    if re.search(r'(?<!\\)"', body):
        return 'a double quote not escaped as \\" — aapt drops it from the text'
    if s.startswith(("@", "?")) and not s.startswith(("@string/", "@android:", "?attr/", "?android:")):
        return f"starts with {s[0]} — read as a resource reference; escape it as \\{s[0]}"
    return None


def looks_untranslated(text):
    t = (text or "").strip()
    if len(t) < 4 or not re.search(r"[A-Za-z]{3}", t):
        return False
    if re.fullmatch(r"[\w.+-]+(?:\.[\w-]+)+", t) or "://" in t:
        return False   # package names, URLs, schemes
    if not re.search(r"\s", t):
        return False   # one word: a name, a brand, a unit — kept the same on purpose as often as not
    return True


def is_plumbing(e):
    """A package name, URL or scheme: an identifier kept in strings.xml, not text."""
    return e["kind"] == "string" and bool(
        re.fullmatch(r"[\w.+-]+(?:\.[\w-]+)+|[a-z][\w+.-]*://\S*", e["text"] or ""))


def find_modules(root):
    """Every `res` folder holding a `values/` — one per module and source set."""
    out = []
    for dp, fns in walk(root):
        if os.path.basename(dp) == "res" and os.path.isdir(os.path.join(dp, "values")):
            out.append(dp)
    return out


def wrapper_kind(root):
    """Capacitor, Tauri or React Native, judged from the project and the folders above it:
    an Android project inside one sits at `android/`, `Capacitor/android/` or
    `src-tauri/gen/android/`."""
    cap = ("capacitor.config.json", "capacitor.config.ts", "capacitor.config.js")
    p = os.path.abspath(root)
    for _ in range(5):
        if os.path.basename(p) == "src-tauri" or os.path.isdir(os.path.join(p, "src-tauri")):
            return "Tauri"
        if any(os.path.exists(os.path.join(p, f)) for f in cap):
            return "Capacitor"
        pkg = os.path.join(p, "package.json")
        if os.path.exists(pkg):
            try:
                with open(pkg, encoding="utf-8") as f:
                    t = f.read()
                if '"react-native"' in t:
                    return "React Native"
                if '"@capacitor/core"' in t:
                    return "Capacitor"
            except OSError:
                pass
        parent = os.path.dirname(p)
        if parent == p:
            break
        p = parent
    return None


def audit_res(root, res):
    findings = []
    add = lambda kind, msg: findings.append((kind, msg))
    locales = {}     # locale → {key: entry}
    folders = {}     # locale → [folder]
    for d in sorted(os.listdir(res)):
        full = os.path.join(res, d)
        if not (d == "values" or d.startswith("values-")) or not os.path.isdir(full):
            continue
        loc = locale_of(d)
        if loc is None:
            continue
        folders.setdefault(loc, []).append(d)
        for fn in sorted(os.listdir(full)):
            if not fn.endswith(".xml"):
                continue
            entries, err = parse_values(os.path.join(full, fn))
            if err:
                add("parse", f"{rel(root, os.path.join(full, fn))}: {err}")
            locales.setdefault(loc, {}).update(entries)

    base = locales.get("", {})
    tag = rel(root, res)

    # One language in two folders.
    langs = {l.split("-")[0] for l in locales if l}
    for old, new in OLD_CODES.items():
        if old in langs and new in langs:
            add("qualifiers", f"{tag}: values-{old} and values-{new} are the same language in two "
                              f"folders — they will drift; keep values-{old}, the code every Android "
                              f"version resolves, and fold values-{new} into it")

    for loc in sorted(l for l in locales if l):
        entries = locales[loc]
        folder = f"{tag}/values-{folders[loc][0][7:]}"
        need = [k for k, e in base.items() if e["translatable"] and not is_plumbing(e)]
        missing = [k for k in need if k not in entries]
        extra = [k for k in entries if k not in base]
        if missing:
            add("missing", f"{folder}: {len(missing)} key(s) the default has: {', '.join(missing[:12])}"
                           + (" …" if len(missing) > 12 else ""))
        if extra:
            add("extra", f"{folder}: {len(extra)} key(s) the default lacks (never shown): "
                         f"{', '.join(extra[:12])}" + (" …" if len(extra) > 12 else ""))
        same, empty = [], []
        for k, e in sorted(entries.items()):
            b = base.get(k)
            if e["kind"] == "string":
                if not e["text"]:
                    empty.append(k)
                if e.get("raw") is not None:
                    prob = escaping(e["raw"])
                    if prob:
                        add("escaping", f"{folder} {k}: {prob}")
                if b and b["kind"] == "string":
                    if b["translatable"] and e["text"] == b["text"] and looks_untranslated(e["text"]):
                        same.append(k)
                    fa, fb = formats(e["text"]), formats(b["text"])
                    if fa != fb:
                        add("format", f"{folder} {k}: takes {', '.join(fa) or 'no arguments'}; the "
                                      f"default takes {', '.join(fb) or 'no arguments'}")
            elif e["kind"] == "plurals":
                lang = loc.split("-")[0]
                have = {q for q, t in e["items"].items() if t}
                if "other" not in have:
                    add("plurals", f"{folder} {k}: no `other` item — the fallback every count needs")
                needs = PLURAL_NEEDS.get(lang)
                if needs and needs - have - {"other"}:
                    add("plurals", f"{folder} {k}: {lang} has the categories "
                                   f"{', '.join(sorted(needs))}; missing {', '.join(sorted(needs - have - {'other'}))}")
                if b and b["kind"] == "plurals":
                    fb = formats(b["items"].get("other", ""))
                    for q, t in e["items"].items():
                        fa = formats(t)
                        if fb and fa and fa != fb:
                            add("format", f"{folder} {k}[{q}]: takes {', '.join(fa)}; the default's "
                                          f"`other` takes {', '.join(fb)}")
            elif e["kind"] == "array" and b and b["kind"] == "array" and len(e["items"]) != len(b["items"]):
                add("missing", f"{folder} {k}: {len(e['items'])} item(s); the default has {len(b['items'])} "
                               f"— an index that exists in one language is out of range in the other")
        if same:
            add("untranslated", f"{folder}: {len(same)} value(s) identical to the default: "
                                f"{', '.join(same[:12])}" + (" …" if len(same) > 12 else ""))
        if empty:
            add("empty", f"{folder}: {len(empty)} empty value(s): {', '.join(empty[:12])}")

    # The default's own problems.
    for k, e in sorted(base.items()):
        if e["kind"] == "string" and e.get("raw") is not None:
            prob = escaping(e["raw"])
            if prob:
                add("escaping", f"{tag}/values {k}: {prob}")
        if e["kind"] == "plurals" and "other" not in e["items"]:
            add("plurals", f"{tag}/values {k}: no `other` item")
    if len(locales) > 1:
        plumbing = [k for k, e in base.items() if e["translatable"] and is_plumbing(e)]
        if plumbing:
            add("translatable", f"{tag}/values: {', '.join(plumbing)} hold(s) an identifier, not text — "
                                f"mark translatable=\"false\" so no locale is asked to translate it")
    return locales, findings


def locale_config(root, res, locales):
    findings = []
    shipped = {l for l in locales if l}
    xml_dir = os.path.join(res, "xml")
    declared = None
    src = None
    if os.path.isdir(xml_dir):
        for fn in sorted(os.listdir(xml_dir)):
            p = os.path.join(xml_dir, fn)
            try:
                tree = ET.parse(p).getroot()
            except (ET.ParseError, OSError):
                continue
            if tree.tag == "locale-config":
                declared = {el.get(f"{{{ANDROID_NS}}}name") for el in tree if el.tag == "locale"}
                src = rel(root, p)
    manifest = os.path.join(os.path.dirname(res), "AndroidManifest.xml")
    has_attr = False
    if os.path.exists(manifest):
        with open(manifest, encoding="utf-8", errors="ignore") as f:
            has_attr = "localeConfig" in f.read()
    if shipped and declared is None:
        findings.append(("locale-config", f"{rel(root, res)}: {len(shipped)} translated folder(s) ship, and no "
                         f"res/xml locale-config lists them — Android 13+ shows no per-app language "
                         f"setting for this app"))
    elif declared is not None:
        norm = lambda l: OLD_CODES.get(l.split("-")[0], l.split("-")[0])
        have = {norm(l) for l in shipped}
        listed = {norm(l) for l in declared if l}
        if not has_attr:
            findings.append(("locale-config", f"{src}: exists, but the manifest has no "
                             f"android:localeConfig pointing at it"))
        for l in sorted(have - listed):
            findings.append(("locale-config", f"{src}: lacks {l}, which ships in values-{l}"))
        # The default folder's language is listed too; anything else listed must exist.
        extra = listed - have
        if len(extra) > 1:
            findings.append(("locale-config", f"{src}: lists {', '.join(sorted(extra))}, and only one "
                             f"of them can be the default folder's language"))
    return findings


def gradle_filter(root, module_dir, locales):
    out = []
    for fn in ("build.gradle", "build.gradle.kts"):
        p = os.path.join(module_dir, fn)
        if not os.path.exists(p):
            continue
        with open(p, encoding="utf-8", errors="ignore") as f:
            g = f.read()
        m = re.search(r"(?:resourceConfigurations|localeFilters)\s*(?:\+=|\.addAll\(|=)?\s*"
                      r"(?:listOf|setOf)?\(?\s*\[?([^\]\)\n]+)", g)
        if not m:
            continue
        kept = set(re.findall(r"""["']([a-zA-Z+-]+)["']""", m.group(1)))
        if not kept:
            continue
        norm = lambda l: OLD_CODES.get(l.split("-")[0], l.split("-")[0])
        kept_n = {norm(l) for l in kept}
        dropped = sorted({norm(l) for l in locales if l} - kept_n)
        if dropped:
            out.append(("locale-config", f"{rel(root, p)}: the build keeps only "
                        f"{', '.join(sorted(kept))}; values-{', values-'.join(dropped)} never reach the APK"))
    return out


def code_refs(root, module_dir, base, wrapper=None):
    findings = []
    used = set()
    hard = []
    for dp, fns in walk(module_dir):
        for fn in fns:
            p = os.path.join(dp, fn)
            if fn.endswith((".kt", ".java")):
                kind = "code"
            elif fn.endswith(".xml") and ("/res/layout" in p or "/res/menu" in p or "/res/xml" in p
                                          or fn == "AndroidManifest.xml" or "/res/navigation" in p):
                kind = "xml"
            else:
                continue
            try:
                with open(p, encoding="utf-8", errors="ignore") as f:
                    text = f.read()
            except OSError:
                continue
            used |= set(R_REF.findall(text)) | {k.replace(".", "_") for k in XML_REF.findall(text)}
            if "/values" in p:
                continue
            for n, line in enumerate(text.splitlines(), 1):
                if line.strip().startswith(("//", "*", "import ", "package ", "Log.", "<!--")):
                    continue
                rx = HARDCODED_CODE if kind == "code" else HARDCODED_XML
                for m in rx.finditer(line):
                    s = next(g for g in m.groups() if g)
                    if len(s.strip()) >= 2 and not re.fullmatch(r"[\w.]+(\.\w+)+|#?[0-9A-Fa-f]{3,8}", s):
                        hard.append(f"{rel(root, p)}:{n} \"{s[:60]}\"")
    defined = set(base)
    undefined = sorted(k for k in used - defined if not k.startswith("abc_") and not k.startswith("material_"))
    if undefined:
        findings.append(("code", f"used but not defined in values/: {', '.join(undefined[:15])}"
                                 + (" …" if len(undefined) > 15 else "")))
    keep = {"app_name", "title_activity_main", "package_name", "custom_url_scheme"}
    unused = sorted(k for k in defined - used - keep)
    # In a wrapper, libraries read keys the app's own code never names (expo_*, Capacitor's).
    if unused and used and not wrapper:
        findings.append(("unused", f"{len(unused)} key(s) defined and never referenced (check for keys "
                                   f"built at run time before deleting): {', '.join(unused[:15])}"
                                   + (" …" if len(unused) > 15 else "")))
    for h in hard[:40]:
        findings.append(("hardcoded", h))
    if len(hard) > 40:
        findings.append(("hardcoded", f"… and {len(hard) - 40} more"))
    return findings


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("root", help="the Android project (or the repo that holds it)")
    ap.add_argument("--json", action="store_true", help="print the findings as JSON")
    a = ap.parse_args()
    root = os.path.abspath(a.root)
    if not os.path.isdir(root):
        print(f"✗ not a directory: {a.root}")
        return 2

    resdirs = find_modules(root)
    if not resdirs:
        print(f"✗ no res/values folder under {a.root} — not an Android project, or its "
              f"resources are generated at build time")
        return 2

    report = []
    wrapper = wrapper_kind(root)
    summary = []
    for res in resdirs:
        locales, findings = audit_res(root, res)
        module_dir = os.path.dirname(os.path.dirname(os.path.dirname(res)))  # app/src/main/res → app
        main_dir = os.path.dirname(res)
        findings += locale_config(root, res, locales)
        findings += gradle_filter(root, module_dir, locales)
        findings += code_refs(root, main_dir, locales.get("", {}), wrapper)
        n = len(locales.get("", {}))
        langs = ["default"] + sorted(l for l in locales if l)
        summary.append((rel(root, res), n, langs))
        report.append({"res": rel(root, res), "keys": n, "locales": langs,
                       "findings": [{"kind": k, "message": m} for k, m in findings]})

    if a.json:
        print(json.dumps({"wrapper": wrapper, "modules": report}, ensure_ascii=False, indent=2))
        return 0

    if wrapper:
        layer = "JavaScript" if wrapper == "React Native" else "web"
        print(f"Note: this is a {wrapper} project. Its interface text lives in the {layer} layer, "
              f"not in strings.xml —")
        if wrapper == "Capacitor":
            print("      that layer is capacitor-localization's (capacitor-track). Below is the native "
                  "layer only:")
        else:
            print("      audit that layer's own i18n files. Below is the native layer only:")
        print("      the launcher label, notification and permission text, the per-app language list.")
    total = 0
    for (res, n, langs), mod in zip(summary, report):
        f = mod["findings"]
        total += len(f)
        print(f"\n── {res} ── {n} key(s) in values/ · {', '.join(langs)} · {len(f)} candidate(s)")
        for item in f:
            print(f"  {item['kind']:<14} {item['message']}")
    print(f"\n{total} candidate(s) in {len(report)} resource folder(s). Each line is a candidate, "
          f"not a verdict.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
