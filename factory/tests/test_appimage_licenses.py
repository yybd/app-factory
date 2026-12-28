"""Branch pipeline for linux-local-build's appimage_licenses.py.

    python3 factory/tests/test_appimage_licenses.py

The property worth pinning: a GPL library fails, an LGPL one whose packaging is GPL does
not, a binary nobody owns fails, and a file a person approved stops failing — while a
GPL one cannot be approved away. Everything runs against a throwaway fake system: a
dpkg database and copyright files written here, and a folder of fake ELF files.
"""
import importlib.util, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
SCRIPT = os.path.join(REPO, "plugins", "linux-track", "skills", "linux-local-build", "scripts", "appimage_licenses.py")

spec = importlib.util.spec_from_file_location("appimage_licenses", SCRIPT)
al = importlib.util.module_from_spec(spec)
spec.loader.exec_module(al)

DEP5_LGPL = """Format: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/
Upstream-Name: webkit

Files: *
Copyright: someone
License: LGPL-2+

Files: Source/ThirdParty/x/*
Copyright: someone else
License: BSD-2-clause

Files: debian/*
Copyright: the packager
License: GPL-2+

Files: m4/*
Copyright: FSF
License: GPL-3+ with Autoconf exception
"""
DEP5_DUAL = """Format: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/

Files: *
Copyright: someone
License: LGPL-2.1+ or GPL-2+
"""
DEP5_GPL = """Format: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/

Files: *
Copyright: someone
License: GPL-2+
"""
DEP5_MIXED = """Format: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/

Files: *
Copyright: someone
License: GPL-2+

Files: libblkid/*
Copyright: someone
License: LGPL-2.1+
"""
FREE_X11 = """Copyright 1988 someone

Permission to use, copy, modify, distribute, and sell this software and its
documentation for any purpose is hereby granted without fee.
"""
FREE_GPL = """This package was debianized by someone.

JBIG-KIT is free software; you can redistribute it and/or modify it under the terms
of the GNU General Public License as published by the Free Software Foundation.
On Debian systems the full text is in /usr/share/common-licenses/GPL-2.
"""
FREE_MIT = """Copyright (c) someone

Permission is hereby granted, free of charge, to any person obtaining a copy of this
software, to deal in the Software without restriction.
"""
FREE_RUNTIME = """GCC is free software under the GNU General Public License, version 3.
The runtime library carries the GCC Runtime Library Exception.
"""
FREE_NOTHING = "Upstream authors: someone.\n"

PACKAGES = {  # package: (library file, copyright text)
    "libwebkit2gtk-4.1-0": ("libwebkit2gtk-4.1.so.0.12.8", DEP5_LGPL),
    "libdual1": ("libdual.so.1", DEP5_DUAL),
    "libstrict1": ("libstrict.so.1", DEP5_GPL),
    "libjbig0": ("libjbig.so.0", FREE_GPL),
    "libblkid1": ("libblkid.so.1", DEP5_MIXED),
    "libxau6": ("libXau.so.6", FREE_X11),
    "libmit1": ("libmit.so.1", FREE_MIT),
    "libgcc-s1": ("libgcc_s.so.1", FREE_RUNTIME),
    "libquiet1": ("libquiet.so.1", FREE_NOTHING),
}


def write(path, text, mode="w"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, mode) as f:
        f.write(text)


def main():
    base = os.path.realpath(tempfile.mkdtemp(prefix="factory-appimage-test-"))
    fails = 0

    def check(ok, label, detail=""):
        nonlocal fails
        print(("  ✓ " if ok else "  ✗ ") + label + (f" — {detail}" if detail and not ok else ""))
        fails += 0 if ok else 1

    try:
        root, appdir = os.path.join(base, "root"), os.path.join(base, "AppDir")
        status = ""
        for pkg, (lib, text) in PACKAGES.items():
            write(os.path.join(root, "var/lib/dpkg/info", pkg + ":arm64.list"),
                  f"/usr/lib/aarch64-linux-gnu/{lib}\n/usr/share/doc/{pkg}/copyright\n")
            write(os.path.join(root, "usr/share/doc", pkg, "copyright"), text)
            status += f"Package: {pkg}\nStatus: install ok installed\nSource: src-{pkg} (9.9-1)\nVersion: 1.0-1\n\n"
            write(os.path.join(appdir, "usr/lib", lib), b"\x7fELF fake", "wb")
        write(os.path.join(root, "var/lib/dpkg/status"), status)
        # packed under a longer version than the package lists, as linuxdeploy may do
        os.rename(os.path.join(appdir, "usr/lib/libmit.so.1"), os.path.join(appdir, "usr/lib/libmit.so.1.4.2"))
        write(os.path.join(appdir, "usr/bin/notes"), b"\x7fELF the app", "wb")
        write(os.path.join(appdir, "usr/lib/libmystery.so.3"), b"\x7fELF ?", "wb")
        write(os.path.join(appdir, "usr/share/icons/notes.png"), b"PNG", "wb")

        files, other = al.packed_files(appdir)
        check(len(files) == 11 and other == 1, "ELF files are judged, data files only counted", f"{len(files)}, {other}")

        rows, seen = al.judge(files, root, {"notes"}, {})
        v = {os.path.basename(r[0]): r[4] for r in rows}
        check(v["libwebkit2gtk-4.1.so.0.12.8"] == "ok", "LGPL code with GPL packaging and build files → ok", v["libwebkit2gtk-4.1.so.0.12.8"])
        check(v["libdual.so.1"] == "ok", "`LGPL or GPL` is as free as its freest part → ok", v["libdual.so.1"])
        check(v["libstrict.so.1"] == "forbidden", "a machine-readable GPL → forbidden", v["libstrict.so.1"])
        check(v["libjbig.so.0"] == "forbidden", "a free-form file that names only the GPL → forbidden", v["libjbig.so.0"])
        check(v["libblkid.so.1"] == "review", "the GPL for some files and the LGPL for others goes to a person", v["libblkid.so.1"])
        check(v["libXau.so.6"] == "ok", "an X11 licence wrapped across lines is recognised", v["libXau.so.6"])
        check(v["libmit.so.1.4.2"] == "ok", "a library found by its name with the version stripped", v["libmit.so.1.4.2"])
        check(v["libgcc_s.so.1"] == "review", "the GPL with an exception goes to a person", v["libgcc_s.so.1"])
        check(v["libquiet.so.1"] == "review", "a file with no licence recognised goes to a person", v["libquiet.so.1"])
        check(v["libmystery.so.3"] == "unowned", "a binary no package owns → unowned", v["libmystery.so.3"])
        check(v["notes"] == "own", "the app's own binary is named, not judged", v["notes"])
        check(seen["libjbig0"]["source"] == "src-libjbig0" and seen["libjbig0"]["source_version"] == "9.9-1",
              "the source package and its exact version are recorded")

        allow = {"libgcc-s1": "runtime exception read", "libquiet1": "read: MIT", "libjbig0": "please"}
        rows, _ = al.judge(files, root, {"notes"}, allow)
        v = {os.path.basename(r[0]): r[4] for r in rows}
        check(v["libgcc_s.so.1"] == "ok" and v["libquiet.so.1"] == "ok", "a package a person approved stops failing")
        check(v["libjbig.so.0"] == "forbidden", "the allow list cannot approve a GPL library")

        out = os.path.join(base, "out")
        allow_file = os.path.join(base, "allow"); write(allow_file, "libgcc-s1: read\nlibquiet1: read  # MIT\nlibblkid1: the library is LGPL\n")
        r = subprocess.run([sys.executable, SCRIPT, appdir, "--root", root, "--own", "notes", "--allow", allow_file, "--out", out],
                           capture_output=True, text=True)
        check(r.returncode == 1 and "FAILED" in r.stdout and "Not a legal review" in r.stdout,
              "the run exits 1, and says it is not a legal review", r.stdout[-300:] + r.stderr[-300:])
        check(os.path.isfile(os.path.join(out, "licenses.tsv")) and "src-libwebkit2gtk-4.1-0\t9.9-1" in
              open(os.path.join(out, "sources.tsv")).read(), "it writes the two lists")
        for lib in ("libstrict.so.1", "libjbig.so.0", "libmystery.so.3"):
            os.remove(os.path.join(appdir, "usr/lib", lib))
        r = subprocess.run([sys.executable, SCRIPT, appdir, "--root", root, "--own", "notes", "--allow", allow_file],
                           capture_output=True, text=True)
        check(r.returncode == 0 and "Passed" in r.stdout, "with the three left out, it passes", r.stdout[-300:])
    finally:
        shutil.rmtree(base, ignore_errors=True)

    print(f"\n{'✓ all passed' if not fails else f'✗ {fails} failed'}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
