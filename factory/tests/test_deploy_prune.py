"""Branch pipeline for deploy.py's cache pruning.

    python3 factory/tests/test_deploy_prune.py

The property worth pinning: a cached version that ANY installed entry points at is kept.
A track enabled per project has one entry per project, at whatever version each was last
updated to; reading only the first entry deleted the copy a deploy had just installed.
Everything runs against a throwaway cache and a throwaway installed_plugins.json.
"""
import json, os, shutil, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
FACTORY = os.path.dirname(HERE)
sys.path.insert(0, FACTORY)


def main():
    try:
        import deploy
    except Exception as e:                      # deploy imports RepoGuards' tools
        print(f"· skipped — deploy.py could not be imported here ({str(e)[:80]})")
        return 0

    base = os.path.realpath(tempfile.mkdtemp(prefix="factory-prune-test-"))
    fails = 0

    def check(ok, label):
        nonlocal fails
        print(("  ✓ " if ok else "  ✗ ") + label)
        fails += 0 if ok else 1

    try:
        cache = os.path.join(base, "cache")
        mk = deploy.MARKETPLACE
        for track, vers in (("writing-track", ("0.1.0", "0.2.0", "0.3.0")), ("apple-track", ("0.2.0", "0.3.0"))):
            for v in vers:
                d = os.path.join(cache, mk, track, v)
                os.makedirs(d)
                open(os.path.join(d, "f"), "w").write("x")
        other = os.path.join(cache, "someone-else", "their-track", "0.1.0")
        os.makedirs(other)
        installed = os.path.join(base, "installed_plugins.json")
        path = lambda t, v: os.path.join(cache, mk, t, v)
        json.dump({"plugins": {
            f"writing-track@{mk}": [                      # an older project entry comes first
                {"scope": "project", "installPath": path("writing-track", "0.2.0")},
                {"scope": "project", "installPath": path("writing-track", "0.3.0")}],
            f"apple-track@{mk}": [{"scope": "user", "installPath": path("apple-track", "0.3.0")}],
        }}, open(installed, "w"))
        deploy.CACHE, deploy.INSTALLED = cache, installed

        (n, _), err = deploy.prune_cache(check=True)
        check(err is None and n == 2, "a dry run counts the two dead versions")
        check(os.path.isdir(path("writing-track", "0.1.0")), "a dry run deletes nothing")

        (n, _), err = deploy.prune_cache(check=False)
        left = sorted(os.listdir(os.path.join(cache, mk, "writing-track")))
        check(left == ["0.2.0", "0.3.0"], f"both versions an entry points at are kept ({left})")
        check(sorted(os.listdir(os.path.join(cache, mk, "apple-track"))) == ["0.3.0"], "a dead version is removed")
        check(os.path.isdir(other), "another marketplace's cache is not touched")
    finally:
        shutil.rmtree(base, ignore_errors=True)

    print(f"\n{'✓ all passed' if not fails else f'✗ {fails} failed'}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
