#!/usr/bin/env python3
"""Which system packages do the files packed into an AppImage come from, and under what licence?

    appimage_licenses.py <AppDir>                 a folder: an extracted AppImage, or what will be packed
    appimage_licenses.py <file.AppImage>          extracted first (--appimage-extract)
    appimage_licenses.py --ldd <binary>           before a first AppImage: the libraries the binary
                                                  loads, as a preview of what will be packed
        --own NAME        a file that is the app's own (its binary, its sidecars); repeatable
        --allow FILE      packages a person read and approved: one `package: why` per line
        --out DIR         write licenses.tsv and sources.tsv there
        --root DIR        the system to read (default /) — the one the AppImage was built in

It must run **inside the system the AppImage was built in**: the answer comes from that
system's dpkg database and from `/usr/share/doc/<package>/copyright`.

A deb leaves the system's libraries to the system. An AppImage packs them, and whoever
publishes it distributes them. So before a first AppImage goes out, and for every one
after, this lists each packed binary file, the package it came from with its exact
version, and what that package's copyright file declares — and **exits 1** when

    forbidden   a package whose copyright file declares the GPL or the AGPL and nothing freer
    unowned     a packed binary that no package of the system owns, and is not the app's own
    review      a package whose copyright file this could not settle — the GPL for some
                files and something freer for others, the GPL with an exception, or no
                licence it recognises — unless --allow names it

A copyright file covers a whole source package: its command-line tools and its tests as
well as the library that is packed. So most packages that mention the GPL come out as
*review*, not *forbidden*, and a first run on a real system sends dozens of packages to
a person. That is the work; the allow list is where its result is kept.

**It is not a legal review.** It reads what each package's copyright file declares, by
machine. A file that is wrong, or a licence this misreads, comes out wrong here too; the
list is what a person checks, not what replaces the check. `--allow` settles a *review*
verdict only: a *forbidden* one is answered by leaving the library out.

Standard library only. Reads; writes nothing outside --out.
"""
import argparse
import fnmatch
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile

# Stanzas of a machine-readable copyright file that cover the build, not what is packed.
BUILD_FILES = ["debian/*", "*.m4", "m4/*", "configure*", "Makefile*", "*/Makefile*", "build-aux/*",
               "ltmain.sh", "aclocal.m4", "config.*", "compile", "depcomp", "install-sh", "missing",
               "test/*", "tests/*", "test*/*", "*/tests/*", "doc/*", "docs/*", "*/doc/*", "examples/*",
               "po/*", "cmake/*", "*.cmake", "gtk-doc*", "INSTALL", "autogen.sh", "*.in", "ylwrap",
               "ar-lib", "mkinstalldirs", "py-compile", "tools/*", "contrib/*", "fuzz*/*", "meson*",
               "build/*", "*/build-aux/*", "*.sh", "win32/*", "os2/*", "msvc*/*", "packaging/*",
               "*.py", "*.pl", "*.1", "*.3", "man/*", "*/man/*", "*.html", "*.xml", "*.texi*", "test*",
               "*test*.c", "*test*.cpp", "*test*", "util/*", "utils/*", "scripts/*", "debian"]

PERMISSIVE_TEXT = [
    (r"permission is hereby granted, free of charge", "MIT-style"),
    (r"redistribution and use in source and binary forms", "BSD-style"),
    (r"permission to use, copy, modify", "ISC/HPND-style"),
    (r"apache license", "Apache"),
    (r"mozilla public license", "MPL"),
    (r"boost software license", "BSL"),
    (r"sil open font license", "OFL"),
    (r"public domain", "public-domain"),
    (r"this software is provided 'as-is', without any express or implied\s+warranty", "zlib-style"),
    (r"independent jpeg group", "IJG"),
    (r"freetype project license|\bFTL\b", "FTL"),
    (r"unicode,? inc", "Unicode"),
    (r"openssl license", "OpenSSL"),
    (r"artistic license", "Artistic"),
]


def is_elf(path):
    try:
        with open(path, "rb") as f:
            return f.read(4) == b"\x7fELF"
    except OSError:
        return False


# ── the system's package database ────────────────────────────────────────────────────

def file_index(root):
    """{basename: {package, …}} for every file a package of the system installed."""
    idx = {}
    for lst in glob.glob(os.path.join(root, "var/lib/dpkg/info/*.list")):
        pkg = os.path.basename(lst)[:-5].split(":")[0]
        try:
            with open(lst, encoding="utf-8", errors="replace") as f:
                for line in f:
                    b = os.path.basename(line.rstrip("\n"))
                    if b:
                        idx.setdefault(b, set()).add(pkg)
        except OSError:
            pass
    return idx


def packages(root):
    """{package: {"version", "source", "source_version"}} from dpkg's status file."""
    out = {}
    try:
        text = open(os.path.join(root, "var/lib/dpkg/status"), encoding="utf-8", errors="replace").read()
    except OSError:
        return out
    for para in text.split("\n\n"):
        f = dict(re.findall(r"^(Package|Version|Source|Status): (.*)$", para, re.M))
        if "Package" not in f or "installed" not in f.get("Status", "installed"):
            continue
        src, sver = f["Package"], f.get("Version", "?")
        m = re.match(r"(\S+)(?: \(([^)]+)\))?", f.get("Source", ""))
        if m:
            src, sver = m.group(1), m.group(2) or sver
        out[f["Package"]] = {"version": f.get("Version", "?"), "source": src, "source_version": sver}
    return out


# ── reading one copyright file ───────────────────────────────────────────────────────

def token_verdict(tok):
    """forbidden | exception | ok for one licence name of a machine-readable file."""
    t = tok.strip().lower()
    if re.match(r"l(esser|ibrary)?[ -]?gpl|lgpl", t):
        return "ok"
    if re.match(r"(a?gpl|gnu[ -]gpl|gnu general|gnu affero)", t):
        return "exception" if re.search(r"exception|with\b", t) else "forbidden"
    return "ok"


def expr_verdict(expr):
    """A licence expression: `A or B` is as free as its freest part, `A and B` as its strictest."""
    rank = {"ok": 0, "exception": 1, "forbidden": 2}
    worst = "ok"
    for part in re.split(r"\s+and\s+|,\s*(?:and\s+)?|;\s*", expr, flags=re.I):
        alts = [token_verdict(a) for a in re.split(r"\s+or\s+|\s*\|\s*", part, flags=re.I) if a.strip()]
        if not alts:
            continue
        best = min(alts, key=lambda v: rank[v])
        if rank[best] > rank[worst]:
            worst = best
    return worst


def build_only(patterns):
    return bool(patterns) and all(any(fnmatch.fnmatch(p, b) for b in BUILD_FILES) for p in patterns)


def read_copyright(text):
    """(verdict, licences, note). verdict: ok | review | forbidden."""
    if not text.strip():
        return "review", "", "no copyright file"
    head = text[:600].lower()
    if "copyright-format" in head or re.search(r"^format:", head, re.M):
        seen, verdicts, skipped = [], [], 0
        for para in re.split(r"\n\s*\n", text):
            m = re.search(r"^Files:\s*(.*?)(?=^\S[^\n:]*:|\Z)", para, re.M | re.S)
            lic = re.search(r"^License:\s*(.*)$", para, re.M)
            if not m or not lic or not lic.group(1).strip():
                continue
            if build_only(m.group(1).split()):
                skipped += 1
                continue
            name = lic.group(1).strip()
            if name not in seen:
                seen.append(name)
            verdicts.append((expr_verdict(name), name))
        if seen:
            bad = [n for v, n in verdicts if v == "forbidden"]
            exc = [n for v, n in verdicts if v == "exception"]
            note = f"{skipped} build-only stanzas left out" if skipped else ""
            if bad and len(bad) == len(verdicts):
                return "forbidden", " · ".join(seen), "every part declares " + ", ".join(sorted(set(bad)))
            if bad:
                # One copyright file covers a whole source package: its tools and tests as
                # well as the library. Which licence the packed file is under, only a
                # person reading the file can say.
                return "review", " · ".join(seen), ("declares " + ", ".join(sorted(set(bad)))
                                                    + " for some files and something freer for others — read which the library is built from")
            if exc:
                return "review", " · ".join(seen), "GPL with an exception: " + ", ".join(sorted(set(exc)))
            return "ok", " · ".join(seen), note
    low = re.sub(r"\s+", " ", text.lower())
    found = [name for pat, name in PERMISSIVE_TEXT if re.search(pat, low)]
    lgpl = bool(re.search(r"lesser general public|library general public|\blgpl", low))
    agpl = bool(re.search(r"affero general public|\bagpl", low))
    # the GPL by name, not as part of "Lesser/Library General Public License"
    gpl = bool(re.search(r"(?<!lesser )(?<!library )gnu general public licen[sc]e|common-licenses/gpl|\bgpl[- ]?(v?[23])", low))
    exception = bool(re.search(r"exception", low))
    if lgpl:
        found.insert(0, "LGPL")
    if agpl:
        return "forbidden", " · ".join(["AGPL"] + found), "names the Affero GPL (free-form file)"
    if gpl and not lgpl and not exception and not found:
        return "forbidden", "GPL", "names the GPL and nothing else (free-form file)"
    if gpl:
        why = "names the GPL beside " + (", ".join(found) or "an exception")
        return "review", " · ".join(["GPL?"] + found), why + " (free-form file) — read which part is which"
    if found:
        return "ok", " · ".join(found), "free-form file"
    return "review", "", "free-form file, no licence recognised"


def copyright_of(root, pkg):
    for p in (os.path.join(root, "usr/share/doc", pkg, "copyright"),):
        try:
            return open(p, encoding="utf-8", errors="replace").read()
        except OSError:
            pass
    return ""


# ── what is packed ───────────────────────────────────────────────────────────────────

def packed_files(target):
    """Every ELF file under the folder, relative; and the count of everything else."""
    elf, other = [], 0
    for root, _dirs, files in os.walk(target):
        for f in files:
            p = os.path.join(root, f)
            if os.path.islink(p):
                continue
            if is_elf(p):
                elf.append(os.path.relpath(p, target))
            else:
                other += 1
    return sorted(elf), other


def ldd_files(binary):
    out = subprocess.run(["ldd", binary], capture_output=True, text=True).stdout
    paths = sorted({os.path.realpath(m) for m in re.findall(r"=> (/\S+)", out)})
    return paths


def needed_by(paths):
    """{library name: [files that load it]} from each file's NEEDED entries."""
    users = {}
    if not shutil.which("objdump"):
        return users
    for p in paths:
        out = subprocess.run(["objdump", "-p", p], capture_output=True, text=True).stdout
        for lib in re.findall(r"NEEDED\s+(\S+)", out):
            users.setdefault(lib, []).append(os.path.basename(p))
    return users


def soname_candidates(name):
    """libfoo.so.1.2.3 → libfoo.so.1.2.3, libfoo.so.1.2, libfoo.so.1, libfoo.so"""
    out = [name]
    while re.search(r"\.so\.[\d.]+$", out[-1]) or re.search(r"\.\d+$", out[-1]):
        nxt = re.sub(r"\.\d+$", "", out[-1])
        if nxt == out[-1]:
            break
        out.append(nxt)
    return out


def judge(files, root, own, allow, full_paths=None):
    """rows: (file, package, version, licences, verdict, note); and the packages seen."""
    idx, pk = file_index(root), packages(root)
    rows, seen, cache = [], {}, {}
    for i, rel in enumerate(files):
        base = os.path.basename(rel)
        if base in own:
            rows.append((rel, "(the app)", "", "", "own", ""))
            continue
        owners = set()
        for cand in soname_candidates(base):
            owners = idx.get(cand, set())
            if owners:
                break
        if not owners:
            rows.append((rel, "", "", "", "unowned", "no package of this system installs a file of this name"))
            continue
        for pkg in sorted(owners):
            if pkg not in cache:
                cache[pkg] = read_copyright(copyright_of(root, pkg))
            verdict, lic, note = cache[pkg]
            if verdict == "review" and pkg in allow:
                verdict, note = "ok", "approved in the list: " + allow[pkg]
            info = pk.get(pkg, {"version": "?", "source": pkg, "source_version": "?"})
            seen[pkg] = info
            rows.append((rel, pkg, info["version"], lic, verdict, note))
    return rows, seen


def read_allow(path):
    out = {}
    if not path:
        return out
    for line in open(path, encoding="utf-8"):
        line = line.split("#", 1)[0].strip()
        if not line:
            continue
        pkg, _, why = line.partition(":")
        out[pkg.strip()] = why.strip() or "no reason given"
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("target", nargs="?")
    ap.add_argument("--ldd", metavar="BINARY")
    ap.add_argument("--own", action="append", default=[])
    ap.add_argument("--allow")
    ap.add_argument("--out")
    ap.add_argument("--root", default="/")
    a = ap.parse_args()
    if bool(a.target) == bool(a.ldd):
        ap.error("give a folder, an AppImage, or --ldd <binary>")

    tmp, other = None, 0
    if a.ldd:
        paths = ldd_files(a.ldd)
        files, base_dir = paths, "/"
        what = f"the {len(paths)} libraries {a.ldd} loads (a preview: an AppImage packs more)"
    else:
        target = a.target
        if os.path.isfile(target):
            tmp = tempfile.mkdtemp(prefix="appimage-")
            ai = os.path.abspath(target)
            os.chmod(ai, os.stat(ai).st_mode | 0o111)
            r = subprocess.run([ai, "--appimage-extract"], cwd=tmp, capture_output=True, text=True)
            target = os.path.join(tmp, "squashfs-root")
            if r.returncode != 0 or not os.path.isdir(target):
                print("could not extract the AppImage (--appimage-extract):\n" + r.stderr[-400:], file=sys.stderr)
                return 2
        files, other = packed_files(target)
        base_dir = target
        what = f"{len(files)} binary files in {a.target}"

    rows, seen = judge(files, a.root, set(a.own), read_allow(a.allow))
    counts = {}
    for r in rows:
        counts[r[4]] = counts.get(r[4], 0) + 1
    print(f"Read: {what}; {len(seen)} packages of this system.")
    if other:
        print(f"      {other} other files (data, icons, schemas) are packed too and are NOT judged here.")
    print("      " + " · ".join(f"{k}: {v}" for k, v in sorted(counts.items())))

    users = needed_by([f if os.path.isabs(f) else os.path.join(base_dir, f) for f in files])
    bad = {}
    for rel, pkg, ver, lic, verdict, note in rows:
        if verdict in ("forbidden", "unowned", "review"):
            bad.setdefault((verdict, pkg or rel, ver, lic, note), []).append(rel)
    for (verdict, pkg, ver, lic, note), fs in sorted(bad.items()):
        print(f"\n  {verdict.upper():9} {pkg} {ver}  [{lic}]\n            {note}")
        for f in fs[:6]:
            by = users.get(os.path.basename(f), [])
            print(f"            {f}" + (f"   ← loaded by {', '.join(sorted(set(by))[:5])}" if by else ""))

    if a.out:
        os.makedirs(a.out, exist_ok=True)
        with open(os.path.join(a.out, "licenses.tsv"), "w", encoding="utf-8") as f:
            f.write("file\tpackage\tversion\tlicences\tverdict\tnote\n")
            for r in rows:
                f.write("\t".join(r) + "\n")
        by_src = {}
        for pkg, info in seen.items():
            by_src.setdefault((info["source"], info["source_version"]), []).append(pkg)
        with open(os.path.join(a.out, "sources.tsv"), "w", encoding="utf-8") as f:
            f.write("source package\tsource version\tbinary packages packed\n")
            for (src, ver), pkgs in sorted(by_src.items()):
                f.write(f"{src}\t{ver}\t{' '.join(sorted(pkgs))}\n")
        print(f"\nWrote: {a.out}/licenses.tsv (every file) · {a.out}/sources.tsv "
              f"({len(by_src)} source packages at their exact versions)")
    if tmp:
        shutil.rmtree(tmp, ignore_errors=True)

    failed = [k for k in ("forbidden", "unowned", "review") if counts.get(k)]
    if failed:
        print("\nFAILED: " + ", ".join(f"{counts[k]} {k}" for k in failed) +
              ". Not a legal review — a list for a person to check.")
        return 1
    print("\nPassed: nothing under the GPL or the AGPL, every binary accounted for. "
          "Not a legal review — a list for a person to check.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
