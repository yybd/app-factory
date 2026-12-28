"""Branch pipeline for release-app's read_routes.py.

    python3 factory/tests/test_release_app_routes.py

The property worth pinning is the one the skill exists for: an app that is live on one
route and new on another comes out as *update* beside *first*, in one reading — and a
record that disagrees with what is live comes out as *conflict*, never as either.
Everything runs against throwaway directories and a fake network.
"""
import importlib.util, json, os, shutil, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
SCRIPT = os.path.join(REPO, "plugins", "shared-track", "skills", "release-app", "scripts", "read_routes.py")

spec = importlib.util.spec_from_file_location("read_routes", SCRIPT)
rr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rr)

PBX = """
SDKROOT = iphoneos;
SDKROOT = macosx;
PRODUCT_BUNDLE_IDENTIFIER = com.example.Notes;
PRODUCT_BUNDLE_IDENTIFIER = "com.example.Notes-direct";
/* Sparkle */
"""
PLIST = "<plist><dict><key>SUFeedURL</key><string>https://dl.example.com/notes/appcast.xml</string></dict></plist>"
GRADLE = 'plugins { id("com.android.application") }\nandroid { defaultConfig { applicationId = "com.example.notes" } }\n'


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def network(live_app_store=False, live_play=False, live_dmg=True, live_deb=False, down=False):
    def get(url, timeout=12):
        if down:
            return 0, ""
        if "itunes.apple.com/lookup" in url:
            results = [{"trackName": "Notes", "version": "1.0", "kind": "software"}] if live_app_store else []
            return 200, json.dumps({"resultCount": len(results), "results": results})
        if "play.google.com" in url:
            return (200, "<html>") if live_play else (404, "")
        if url.endswith(".deb"):
            return (200, "deb") if live_deb else (404, "")
        if "appcast.xml" in url or url.endswith(".dmg"):
            return (200, "<rss/>") if live_dmg else (404, "")
        if "example.com/notes" in url:
            return 200, "<html>"
        return 404, ""
    return get


def main():
    base = os.path.realpath(tempfile.mkdtemp(prefix="factory-routes-test-"))
    fails = 0

    def check(ok, label, detail=""):
        nonlocal fails
        print(("  ✓ " if ok else "  ✗ ") + label + (f" — {detail}" if detail and not ok else ""))
        fails += 0 if ok else 1

    def states(result):
        return {r["route"]: r["state"] for r in result["routes"]}

    try:
        repo, hub = os.path.join(base, "notes"), os.path.join(base, "hub")
        write(os.path.join(repo, "Notes.xcodeproj", "project.pbxproj"), PBX)
        write(os.path.join(repo, "Notes", "Info.plist"), PLIST)
        write(os.path.join(repo, "node_modules", "x", "android", "build.gradle"), GRADLE)   # must be skipped
        write(os.path.join(hub, "notes", "README.md"),
              "# Notes — hub\n\n**Stage:** live. **Routes line corrected:** see below\n\n- **Routes:**\n  `App Store: not created` ·\n"
              "  `direct macOS: live at https://dl.example.com/notes/Notes.dmg`\n- **Monetisation:** free\n")
        write(os.path.join(hub, "notes", "profile.md"),
              "- **Distribution:** direct download for macOS (Developer ID, Sparkle) · App Store, planned\n")

        # 1. the mixed app: live directly, first in the store
        s = states(rr.run(repo, "notes", hub, get=network()))
        check(s["direct-mac"] == "update", "live directly → update", s["direct-mac"])
        check(s["app-store"] == "first", "built for the store, nothing live → first", s["app-store"])
        check(s["google-play"] == "not relevant", "a build.gradle under node_modules is not an Android app", s["google-play"])
        check(s["direct-windows"] == "not relevant" and s["microsoft-store"] == "not relevant"
              and s["direct-linux"] == "not relevant",
              "routes the code does not build are not relevant")

        # 2. the record is stale: the store went live and the state file still says not created
        s = states(rr.run(repo, "notes", hub, get=network(live_app_store=True)))
        check(s["app-store"] == "conflict", "live, and the record says not created → conflict", s["app-store"])

        # 3. the record says live and nothing answers
        s = states(rr.run(repo, "notes", hub, get=network(live_dmg=False)))
        check(s["direct-mac"] == "conflict", "recorded live, the URL answers 404 → conflict", s["direct-mac"])

        # 4. no network: nothing is guessed live; the record decides, and the row says unverified
        r = rr.run(repo, "notes", hub, offline=True)
        s = states(r)
        check(s["direct-mac"] == "update" and s["app-store"] == "first", "offline falls back on the record", str(s))
        check(all(not x["verified"] for x in r["routes"]), "offline rows are marked unverified")
        r = rr.run(repo, "notes", hub, get=network(down=True))
        check(states(r)["app-store"] == "first" and not r["routes"][0]["verified"],
              "a failed request is unknown, not 'not live'")

        # 5. a platform added to an app that ships: Android appears as first beside the updates
        write(os.path.join(repo, "android", "app", "build.gradle"), GRADLE)
        s = states(rr.run(repo, "notes", hub, get=network(live_app_store=False)))
        check(s["google-play"] == "first" and s["direct-mac"] == "update", "a new platform is first beside an update", str(s))

        # 6. recorded and not built: the profile names a route the repo has no code for
        write(os.path.join(hub, "notes", "profile.md"),
              "- **Distribution:** direct download for macOS · Microsoft Store\n")
        s = states(rr.run(repo, "notes", hub, get=network()))
        check(s["microsoft-store"] == "conflict", "named in the profile, no code for it → conflict", s["microsoft-store"])

        # 7. no hub at all: the code and the stores still give an answer
        s = states(rr.run(repo, None, None, get=network(live_app_store=True)))
        check(s["app-store"] == "update", "without a hub, live + builds → update", s["app-store"])

        # 8. Linux is a route only when the code names it: "all" alone is not a Linux app
        tauri = os.path.join(repo, "desktop", "src-tauri")
        write(os.path.join(tauri, "tauri.conf.json"), json.dumps({"bundle": {"targets": "all"}}))
        s = states(rr.run(repo, None, None, get=network()))
        check(s["direct-linux"] == "not relevant", 'a Tauri app with targets "all" gets no Linux route', s["direct-linux"])
        write(os.path.join(tauri, "tauri.linux.conf.json"), json.dumps({"bundle": {"targets": ["deb"]}}))
        s = states(rr.run(repo, None, None, get=network()))
        check(s["direct-linux"] == "first", "a Linux config, nothing live → first", s["direct-linux"])
        write(os.path.join(hub, "notes", "README.md"),
              "# Notes — hub\n\n- **Routes:**\n  `direct macOS: live at https://dl.example.com/notes/Notes.dmg` ·\n"
              "  `direct Linux: live at https://dl.example.com/notes/linux/1.0/Notes-1.0-amd64.deb`\n- **Monetisation:** free\n")
        s = states(rr.run(repo, "notes", hub, get=network(live_deb=True)))
        check(s["direct-linux"] == "update" and s["direct-mac"] == "update", "a deb that answers → update, beside the Mac's", str(s))
        s = states(rr.run(repo, "notes", hub, get=network(live_deb=False)))
        check(s["direct-linux"] == "conflict", "recorded live, the deb answers 404 → conflict", s["direct-linux"])

        # 9. it writes nothing
        before = sorted(os.listdir(os.path.join(hub, "notes")))
        import contextlib, io
        with contextlib.redirect_stdout(io.StringIO()):
            rr.main(["--repo", repo, "--slug", "notes", "--hub", hub, "--offline", "--json"])
        check(sorted(os.listdir(os.path.join(hub, "notes"))) == before, "the hub is left as it was")
    finally:
        shutil.rmtree(base, ignore_errors=True)

    print(f"\n{'✓ all passed' if not fails else f'✗ {fails} failed'}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
