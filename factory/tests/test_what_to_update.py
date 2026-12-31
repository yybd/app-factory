"""Branch pipeline for what_to_update.py: each kind of change, against a throwaway repo.

    python3 factory/tests/test_what_to_update.py

The properties worth pinning: a change is named by its kind, a place is reported behind
until it is updated and not after, and an old name in a dated record is not a leftover.
"""
import json, os, shutil, subprocess, sys, tempfile

FACTORY = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = "---\nname: {n}\ndescription: >-\n  {d}\n---\n\n# {n}\n\n{b}\n"


def main():
    base = os.path.realpath(tempfile.mkdtemp(prefix="factory-updates-test-"))
    fails = 0
    env = {k: v for k, v in os.environ.items()
           if k not in ("APP_HUB", "SITE", "REPO_GUARDS") and not k.startswith("GIT_")}

    def check(ok, label, out=""):
        nonlocal fails
        print(("✓ " if ok else "✗ ") + label)
        if not ok:
            fails += 1
            print("    " + out.replace("\n", "\n    "))

    def put(path, text):
        p = os.path.join(base, path)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w", encoding="utf-8").write(text)

    def git(*a):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false",
                        "-c", "tag.gpgsign=false", "-c", "core.hooksPath=/dev/null", *a],
                       cwd=base, env=env, check=True, capture_output=True)

    def run(*a, **extra):
        p = subprocess.run([sys.executable, os.path.join(base, "factory", "what_to_update.py"), *a],
                           cwd=base, env={**env, **extra}, capture_output=True, text=True)
        return p.returncode, p.stdout + p.stderr

    def reset():
        git("reset", "-q", "--hard", "v1.0.0")
        git("clean", "-qfdx")

    def skill(name, d="Does one thing.", b="Body."):
        put(f"plugins/a-track/skills/{name}/SKILL.md", SKILL.format(n=name, d=d, b=b))

    try:
        for f in ("what_to_update.py", "update_map.json"):
            os.makedirs(os.path.join(base, "factory"), exist_ok=True)
            shutil.copy(os.path.join(FACTORY, f), os.path.join(base, "factory", f))
        put("factory/README.md", "| `what_to_update.py` |\n")
        put("plugins/a-track/.claude-plugin/plugin.json", "{}")
        skill("old-one")
        skill("steady")
        put("CHANGELOG.md", "# Changelog\n\n## Unreleased\n\n## 1.0.0\n\n- old-one shipped\n")
        for x in ("", ".he"):
            put(f"SKILLS{x}.md", "`old-one` · `steady`\n")
            put(f"UPGRADING{x}.md", "# Upgrading\n")
        put("docs/decisions/1.md", "we chose old-one\n")
        put("docs/guide.md", "run old-one-more\n")
        git("init", "-q"); git("add", "-A"); git("commit", "-qm", "one"); git("tag", "v1.0.0")

        rc, out = run("--check")
        check(rc == 0 and "nothing since v1.0.0" in out, "no change: nothing to update", out)

        skill("steady", b="Another body.")
        rc, out = run("--check")
        check(rc == 1 and "steady: not named under Unreleased" in out, "a changed skill needs a changelog line", out)
        check("description changed" not in out, "a changed body is not a changed description", out)
        put("CHANGELOG.md", "# Changelog\n\n## Unreleased\n\n- `steady` does more\n\n## 1.0.0\n")
        rc, out = run("--check")
        check(rc == 0, "…and passes once the line is there", out)
        reset()

        skill("steady", d="Does another thing.")
        rc, out = run()
        check(rc == 0 and "description changed: steady" in out, "a changed description is its own kind", out)
        reset()

        put("plugins/a-track/skills/steady/LESSONS.md", "a story")
        rc, out = run("--check")
        check(rc == 0 and "nothing since" in out, "a lesson reaches nothing", out)
        reset()

        skill("new-one")
        rc, out = run("--check")
        check("SKILLS.md: does not list new-one" in out and "SKILLS.he.md: does not list new-one" in out,
              "an added skill is missing from both indexes", out)
        rc, out = run("--staged")
        check("new-one" not in out, "an unstaged skill is not part of the commit", out)
        git("add", "-A")
        rc, out = run("--staged")
        check(rc == 0 and "does not list new-one" in out, "a staged one is, and the commit still goes through", out)
        reset()

        git("mv", "plugins/a-track/skills/old-one", "plugins/a-track/skills/renamed")
        put("docs/use.md", "run `old-one` first\n")
        git("add", "-A")
        rc, out = run("--check")
        check("removed or renamed: old-one" in out and "added: renamed" in out, "a rename is a removal and an addition", out)
        check("docs/use.md: still says old-one" in out, "the old name is found where it is still used", out)
        check("decisions" not in out and "guide.md" not in out, "…not in a dated record, nor inside a longer name", out)
        check("UPGRADING.he.md: nothing about old-one" in out, "an upgrade note is asked for in both languages", out)
        reset()

        put("SKILLS.md", "`old-one` · `steady` ·\n")
        rc, out = run("--check")
        check(rc == 0 and "SKILLS.he.md did not change with SKILLS.md" in out,
              "one language of a pair changed alone: named, and nothing is held up", out)
        reset()

        put("factory/extra.py", "")
        rc, out = run("--check")
        check(rc == 1 and "factory/extra.py: no row for it" in out, "a new script needs its row", out)
        reset()

        def commit(msg):
            git("add", "-A"); git("commit", "-qm", msg)
            return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=base, capture_output=True, text=True).stdout.strip()
        put("CHANGELOG.md", "# Changelog\n\n## Unreleased\n\n- `steady`\n")
        skill("steady", b="Unread.")
        h = commit("a change nobody read")
        rc, out = run("--check")
        check(rc == 1 and f"{h} has no Skill-review line" in out, "a committed change with no second reader is behind", out)
        put("plugins/a-track/skills/steady/LESSONS.md", "why")
        commit(f"read it\n\nSkill-review: passed {h}")
        rc, out = run("--check")
        check(rc == 0 and "no Skill-review" not in out, "…until a later commit names it", out)
        skill("steady", b="Read.")
        commit("another\n\nSkill-review: passed\nCo-Authored-By: x <x@example.com>")
        rc, out = run("--check")
        check(rc == 0, "a commit that carries the line itself passes", out)
        reset()

        hub = os.path.join(base, "..", os.path.basename(base) + "-hub")
        os.makedirs(os.path.join(hub, "scripts"))
        open(os.path.join(hub, "scripts", "skills-map.py"), "w").write("print('✗ steady: read again'); raise SystemExit(1)")
        skill("steady", b="Another body.")
        rc, out = run(APP_HUB=hub)
        shutil.rmtree(hub)
        check("✗ steady: read again" in out, "a hub's own map is asked, and its answer shown", out)
        reset()

        spec = json.load(open(os.path.join(base, "factory", "update_map.json")))
        spec["kinds"][0]["places"].append("nowhere")
        put("factory/update_map.json", json.dumps(spec))
        rc, out = run()
        check(rc != 0 and "nowhere" in out, "a place the map does not define stops the run", out)
    finally:
        shutil.rmtree(base, ignore_errors=True)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
