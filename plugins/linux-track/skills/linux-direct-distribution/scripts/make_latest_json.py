#!/usr/bin/env python3
"""Write the file Tauri's updater reads for Linux — one feed, for AppImages only.

    make_latest_json.py --version 1.4.0 \\
        --base-url https://<host>/<app>/releases/linux/1.4.0 \\
        --x86_64 release/linux/1.4.0/App-1.4.0-amd64.AppImage \\
        --aarch64 release/linux/1.4.0/App-1.4.0-arm64.AppImage \\
        [--notes-file <the release notes, source language>] [--out release/linux/latest.json]

Each AppImage must have its signature beside it (`<file>.sig`, from `tauri signer sign`
or from a build with `createUpdaterArtifacts`). The **content** of that file goes into
the feed: Tauri's documentation is explicit that a path or a URL does not work.

The URL of each AppImage is `<base-url>/<file name>` — the versioned file, never a
stable "latest" link, so the signature always describes the bytes behind the URL.

NOT TESTED against an installed app: the shape follows Tauri's documentation (read
2026-12-28). The key `linux-aarch64` follows its `OS-ARCH` rule; the documentation
shows `linux-x86_64` only.

Standard library only. Writes one file; uploads nothing.
"""
import argparse
import datetime
import json
import os
import sys


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--version", required=True)
    ap.add_argument("--base-url", required=True)
    ap.add_argument("--x86_64")
    ap.add_argument("--aarch64")
    ap.add_argument("--notes-file")
    ap.add_argument("--out", default="latest.json")
    a = ap.parse_args()

    if not a.base_url.startswith("https://"):
        sys.exit("--base-url must be https: the updater enforces TLS in a release build")
    if not (a.x86_64 or a.aarch64):
        sys.exit("name at least one AppImage: --x86_64 and/or --aarch64")

    platforms = {}
    for arch, path in (("x86_64", a.x86_64), ("aarch64", a.aarch64)):
        if not path:
            continue
        if not os.path.isfile(path):
            sys.exit(f"{path} is not here")
        sig = path + ".sig"
        if not os.path.isfile(sig):
            sys.exit(f"{sig} is not here — sign the AppImage first (tauri signer sign)")
        signature = open(sig, encoding="utf-8").read().strip()
        if not signature or "\n" in signature:
            sys.exit(f"{sig} does not look like a signature")
        platforms[f"linux-{arch}"] = {
            "signature": signature,
            "url": a.base_url.rstrip("/") + "/" + os.path.basename(path),
        }

    notes = ""
    if a.notes_file:
        notes = open(a.notes_file, encoding="utf-8").read().strip()
    feed = {
        "version": a.version,
        "notes": notes,
        "pub_date": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "platforms": platforms,
    }
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(feed, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"wrote {a.out}: {a.version}, {', '.join(platforms)}"
          + ("" if notes else " — no notes: the update window shows the version alone"))
    print("Upload it LAST, after every AppImage it names is up and read back.")


if __name__ == "__main__":
    main()
