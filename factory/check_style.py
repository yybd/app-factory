#!/usr/bin/env python3
"""Does a style rule, changed in one place, reach every skill that writes?

    python3 factory/check_style.py

`writing-style` is the one home of how customer-facing text is written. A change there
reaches a writer only if the writer opens it on each run. Three things break that
without anything looking wrong, and each is checked:

    listed     every skill is in style_readers.json, as one that writes text a customer
               reads or one that does not. A new skill stops here until someone says.
    reads      a skill that writes has a step, outside its Prerequisites, that tells it to
               read or run `writing-style`. A mention is not a step.
    copied     no other skill holds a passage of the rules. A copy goes on saying what
               the rule said on the day it was copied.

It does not judge whether the text that comes out follows the rules, and a text already
written is not rewritten because a rule changed.
"""
import argparse, glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
STYLE = "writing-style"
# Long enough that two skills never meet by chance, short enough to catch one sentence.
RUN = 14


def step(text):
    """The paragraph that sends the skill to writing-style, or ''."""
    body = re.sub(r"^## Prerequisites\n.*?(?=^## |\Z)", "", text.split("\n---", 1)[-1], flags=re.S | re.M)
    for part in re.split(r"\n\s*\n|\n(?=#|[-*] |\d+\. |\|)", body):
        if STYLE in part and re.search(r"\b(read|run|runs|pass|edit|parts? [abc])\b", part, re.I):
            return part
    return ""


def words(text):
    # Every skill words its Prerequisites and Report alike; that is the shape, not a rule.
    text = re.sub(r"^## (Prerequisites|Report)\b.*?(?=^## |\Z)", " ", text, flags=re.S | re.M)
    return re.findall(r"[^\W_]+", re.sub(r"`[^`]*`", " ", text).lower())


def main():
    argparse.ArgumentParser(description=__doc__.splitlines()[0]).parse_args()
    lists = json.load(open(os.path.join(HERE, "style_readers.json"), encoding="utf-8"))
    writes, other = set(lists["writes"]), set(lists["does_not_write"])
    home = {os.path.basename(p): p for p in glob.glob(os.path.join(REPO, "plugins", "*", "skills", "*"))
            if os.path.isfile(os.path.join(p, "SKILL.md"))}
    bad = [f"{n}: in both lists of style_readers.json" for n in sorted(writes & other)]
    bad += [f"{n}: in style_readers.json, and there is no such skill" for n in sorted((writes | other) - set(home))]
    bad += [f"{n}: in neither list of style_readers.json. Does it write text a customer reads?"
            for n in sorted(set(home) - writes - other - {STYLE})]
    for n in sorted(writes & set(home)):
        if not step(open(os.path.join(home[n], "SKILL.md"), encoding="utf-8").read()):
            bad.append(f"{n}: writes text, and no step tells it to read or run {STYLE}")

    def texts(folder):
        for f in sorted(glob.glob(os.path.join(folder, "**", "*.md"), recursive=True)):
            yield f, words(open(f, encoding="utf-8").read())
    if STYLE not in home:
        bad.append(f"{STYLE}: the skill is missing")
    else:
        rules = {tuple(w[i:i + RUN]) for _f, w in texts(home[STYLE]) for i in range(len(w) - RUN + 1)}
        for n in sorted(set(home) - {STYLE}):
            for f, w in texts(home[n]):
                hit = next((w[i:i + RUN] for i in range(len(w) - RUN + 1) if tuple(w[i:i + RUN]) in rules), None)
                if hit:
                    bad.append(f"{os.path.relpath(f, REPO)}: holds a passage of {STYLE} (“{' '.join(hit)}”). Point to it instead")
    for b in bad:
        print("✗", b)
    if not bad:
        print(f"✓ {len(writes)} skills write text, each reads {STYLE} on every run, and none keeps a copy of its rules.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
