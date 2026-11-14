#!/usr/bin/env python3
"""Which of the facts this skill rests on are overdue for a re-check?

    volatile.py due                      # the overdue ones, most overdue first
    volatile.py list                     # all of them, with their dates
    volatile.py checked <id> [<id> …]    # stamp today's date after re-checking

A skill about search is written against a moving target: an engine changes its index, a
rich result is retired, a CDN flips a default. `references/volatile.json` lists the facts
most likely to have moved, each with where to check it and what in the skill it changes.
This script only keeps the dates — the re-check itself is reading the source named in
`check`, which is the skill's work, not a script's.

**Where the stamp goes.** In a checkout of the skill's own repository the stamp is
written into `references/volatile.json`, to be committed with whatever the re-check
changed. An installed copy is a cache that the next update overwrites, so a site that
only *uses* the skill passes `--stamps <file>` (kept in its own state directory): the
dates live there, and what the re-check found goes in `knowledge-updates.md` beside it.

Standard library only.
"""
import argparse, datetime as dt, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(os.path.dirname(HERE), "references", "volatile.json")


def load(stamps_path):
    with open(SOURCE, encoding="utf-8") as f:
        data = json.load(f)
    stamps = {}
    if stamps_path and os.path.exists(stamps_path):
        with open(stamps_path, encoding="utf-8") as f:
            stamps = json.load(f)
    for item in data["items"]:
        if stamps.get(item["id"], "") > item["last_checked"]:
            item["last_checked"] = stamps[item["id"]]
    return data, stamps


def overdue(item, today):
    last = dt.date.fromisoformat(item["last_checked"])
    return (today - last).days - item["interval_days"]


def show(item, today, verbose):
    late = overdue(item, today)
    when = f"{late} day(s) overdue" if late >= 0 else f"due in {-late} day(s)"
    print(f"\n{item['id']} — last checked {item['last_checked']}, every {item['interval_days']} days: {when}")
    if verbose:
        print(f"  fact:    {item['fact']}")
        print(f"  check:   {item['check']}")
        print(f"  changes: {item['changes']}")
        print(f"  lives in {item['lives_in']}")


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--stamps", help="a JSON file of {id: date} outside the skill, for an installed copy")
    p.add_argument("--today", help="YYYY-MM-DD, for testing")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("due", help="the items past their interval")
    sub.add_parser("list", help="every item")
    c = sub.add_parser("checked", help="stamp items as re-checked today")
    c.add_argument("ids", nargs="+")
    a = p.parse_args()

    today = dt.date.fromisoformat(a.today) if a.today else dt.date.today()
    data, stamps = load(a.stamps)
    items = data["items"]

    if a.cmd == "checked":
        known = {i["id"] for i in items}
        unknown = [i for i in a.ids if i not in known]
        if unknown:
            sys.exit(f"no such item: {', '.join(unknown)}. Known: {', '.join(sorted(known))}")
        if a.stamps:
            stamps.update({i: today.isoformat() for i in a.ids})
            os.makedirs(os.path.dirname(os.path.abspath(a.stamps)), exist_ok=True)
            with open(a.stamps, "w", encoding="utf-8") as f:
                json.dump(stamps, f, indent=2, sort_keys=True)
                f.write("\n")
            where = a.stamps
        else:
            with open(SOURCE, encoding="utf-8") as f:
                raw = json.load(f)
            for item in raw["items"]:
                if item["id"] in a.ids:
                    item["last_checked"] = today.isoformat()
            with open(SOURCE, "w", encoding="utf-8") as f:
                json.dump(raw, f, ensure_ascii=False, indent=2)
                f.write("\n")
            where = SOURCE
        print(f"stamped {len(a.ids)} item(s) as checked on {today} in {where}")
        return

    chosen = items if a.cmd == "list" else [i for i in items if overdue(i, today) >= 0]
    chosen.sort(key=lambda i: -overdue(i, today))
    if not chosen:
        nxt = min(items, key=lambda i: -overdue(i, today))
        print(f"nothing is due. Next: {nxt['id']}, in {-overdue(nxt, today)} day(s).")
        return
    print(f"{len(chosen)} of {len(items)} item(s)" + (" overdue" if a.cmd == "due" else ""))
    for item in chosen:
        show(item, today, verbose=True)


if __name__ == "__main__":
    main()
