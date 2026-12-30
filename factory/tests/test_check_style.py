"""Branch pipeline for check_style.py, against a throwaway copy of the skills' shape.

    python3 factory/tests/test_check_style.py
"""
import json, os, shutil, subprocess, sys, tempfile

FACTORY = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RULE = "A heading names what the block holds and never tells the visitor what they should do next on the page."
BOILER = "\n## Prerequisites\n\nNone beyond the standard library, and the hub is optional: with one the file is kept beside the app.\n"


def main():
    base = os.path.realpath(tempfile.mkdtemp(prefix="factory-style-test-"))
    fails = 0

    def check(ok, label, out=""):
        nonlocal fails
        print(("✓ " if ok else "✗ ") + label)
        if not ok:
            fails += 1
            print("    " + out)

    def skill(name, body):
        p = os.path.join(base, "plugins", "t", "skills", name)
        os.makedirs(p, exist_ok=True)
        open(os.path.join(p, "SKILL.md"), "w", encoding="utf-8").write(f"---\nname: {name}\n---\n{BOILER}\n## Steps\n\n{body}\n")

    def run(writes=("writer",), other=("builder",)):
        json.dump({"writes": list(writes), "does_not_write": list(other)},
                  open(os.path.join(base, "factory", "style_readers.json"), "w"))
        p = subprocess.run([sys.executable, os.path.join(base, "factory", "check_style.py")], capture_output=True, text=True)
        return p.returncode, p.stdout + p.stderr

    try:
        os.makedirs(os.path.join(base, "factory"))
        shutil.copy(os.path.join(FACTORY, "check_style.py"), os.path.join(base, "factory"))
        skill("writing-style", RULE)
        skill("writer", "Before writing, read the `writing-style` skill.")
        skill("builder", "Builds.")
        rc, out = run()
        check(rc == 0, "a writer that reads the style skill passes, shared boilerplate and all", out)
        rc, out = run(other=())
        check(rc == 1 and "builder: in neither list" in out, "a new skill stops until someone says whether it writes", out)
        rc, out = run(other=("builder", "gone"))
        check(rc == 1 and "gone: in style_readers.json" in out, "a removed skill does not stay listed", out)
        skill("writer", "How a sentence sounds belongs to `writing-style`.")
        rc, out = run()
        check(rc == 1 and "writer: writes text" in out, "a mention is not a step", out)
        skill("writer", f"Before writing, read `writing-style`.\n\n{RULE}")
        rc, out = run()
        check(rc == 1 and "holds a passage" in out, "a copied rule is found", out)
    finally:
        shutil.rmtree(base, ignore_errors=True)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
