#!/usr/bin/env python3
"""The memory of an SEO effort: readings, targets, actions — and the verdict on each target.

    seo_state.py record   --site www.example.com --period-end 2026-11-12 nonbranded_impressions=340 clicks=9 ...
    seo_state.py annotate --date 2026-11-10 --until 2026-11-24 --what "Google core update"
    seo_state.py propose  --site www.example.com
    seo_state.py set-target --site www.example.com --metric nonbranded_impressions --value 500 --by 2027-02-04
    seo_state.py action   --site www.example.com --metric nonbranded_impressions --what "rewrote 4 titles"
    seo_state.py review   [--site www.example.com]
    seo_state.py status

It holds numbers; it does not fetch them. Where they come from — Search Console, an
analytics property, a first-party counter, a prompt panel — is the reading's business
(the `web-seo` skill takes it). That keeps this file free of credentials and API clients,
and means a site with nothing but the Search Console UI can still be tracked.

The state directory is `--state`, else `state_dir` in the site's `.claude/seo-site.json`
(environment variables expanded), else `.seo` beside it. Everything in it is plain JSON
and JSON-lines, meant to be committed: a reading that is not committed is one cleanup
away from gone, and a review a month later has nothing to compare against.

Standard library only. Thresholds come from ../calibration.json.
"""
import argparse, datetime as dt, json, math, os, statistics, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CALIBRATION = os.path.join(os.path.dirname(HERE), "calibration.json")

# Metrics that are shares or rates (0–1) rather than counts: compared directly, never
# with the Poisson band.
RATES = {"indexed_share", "ai_citation_rate", "ai_mention_rate", "ctr"}
EXPOSURE = "nonbranded_impressions"


def load_json(path, default):
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load_lines(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def write_lines(path, rows):
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n")


def day(s):
    return dt.date.fromisoformat(s)


def state_dir(arg):
    if arg:
        d = arg
    else:
        desc = load_json(os.path.join(".claude", "seo-site.json"), {})
        d = os.path.expandvars(desc.get("state_dir", ".seo"))
        if "$" in d:
            sys.exit(f"state_dir names a variable that is not set: {d}. Pass --state.")
    os.makedirs(d, exist_ok=True)
    return d


class State:
    def __init__(self, d):
        self.dir = d
        self.cal = load_json(CALIBRATION, {})
        self.readings_path = os.path.join(d, "readings.jsonl")
        self.targets_path = os.path.join(d, "targets.json")
        self.actions_path = os.path.join(d, "actions.jsonl")
        self.notes_path = os.path.join(d, "annotations.jsonl")
        self.readings = load_lines(self.readings_path)
        self.targets = load_json(self.targets_path, {})
        self.actions = load_lines(self.actions_path)
        self.notes = load_lines(self.notes_path)

    def of(self, site):
        return sorted((r for r in self.readings if r["site"] == site),
                      key=lambda r: r["period_end"])

    def sites(self):
        return sorted({r["site"] for r in self.readings} | set(self.targets))

    def lag(self, metric):
        lags = self.cal.get("lags_days", {})
        return lags.get(metric, lags.get("default", 56))

    def overlapping_notes(self, period_end):
        """Annotations that fall inside the period ending on `period_end`."""
        end = day(period_end)
        start = end - dt.timedelta(days=self.cal.get("period_days", 28) - 1)
        out = []
        for n in self.notes:
            a = day(n["date"])
            b = day(n.get("until", n["date"]))
            if a <= end and b >= start:
                out.append(n)
        return out


def z(a, b):
    """How many standard deviations apart two counts are, as Poisson counts."""
    return 0.0 if a + b <= 0 else (a - b) / math.sqrt(a + b)


def indexed_share(metrics):
    if "indexed_share" in metrics:
        return metrics["indexed_share"]
    if metrics.get("indexable"):
        return metrics.get("indexed", 0) / metrics["indexable"]
    return None


def fmt(metric, v):
    if v is None:
        return "—"
    return f"{v:.0%}" if metric in RATES else f"{v:,.0f}" if float(v).is_integer() else f"{v:,.2f}"


# ---------------------------------------------------------------- commands

def cmd_record(st, a):
    metrics = {}
    for pair in a.metrics:
        if "=" not in pair:
            sys.exit(f"expected name=value, got: {pair}")
        k, v = pair.split("=", 1)
        if k == "blocker":
            metrics.setdefault("blockers", []).append(v)
        else:
            try:
                metrics[k] = float(v)
            except ValueError:
                sys.exit(f"{k} is not a number: {v} (free text goes in --note or blocker=...)")
    day(a.period_end)
    row = {"site": a.site, "period_end": a.period_end, "metrics": metrics}
    if a.note:
        row["note"] = a.note
    if a.source:
        row["source"] = a.source
    kept = [r for r in st.readings if not (r["site"] == a.site and r["period_end"] == a.period_end)]
    replaced = len(kept) != len(st.readings)
    write_lines(st.readings_path, sorted(kept + [row], key=lambda r: (r["site"], r["period_end"])))
    print(f"{'replaced' if replaced else 'recorded'} {a.site} · period ending {a.period_end} · {len(metrics)} metric(s)")
    for n in st.overlapping_notes(a.period_end):
        print(f"  note: this period overlaps “{n['what']}” ({n['date']}–{n.get('until', n['date'])})")


def cmd_annotate(st, a):
    row = {"date": a.date, "what": a.what}
    if a.until:
        row["until"] = a.until
    if a.site:
        row["site"] = a.site
    write_lines(st.notes_path, sorted(st.notes + [row], key=lambda r: r["date"]))
    print(f"annotated {a.date}: {a.what}")


def trailing_growth(st, rows, metric=EXPOSURE):
    """The site's own median period-to-period growth of the exposure metric, or None."""
    vals = [r["metrics"].get(metric) for r in rows]
    vals = [v for v in vals if v]
    need = st.cal.get("growth", {}).get("own_history_periods", 3)
    if len(vals) < need + 1:
        return None
    steps = [b / a - 1 for a, b in zip(vals, vals[1:]) if a > 0]
    return statistics.median(steps[-need:]) if len(steps) >= need else None


def exposure_metric(st, metrics):
    """(metric, why) — non-branded impressions, unless most impressions are on queries
    Search Console did not name, in which case the split cannot be measured."""
    total = metrics.get("impressions")
    if metrics.get(EXPOSURE) is None:
        return ("impressions", "the reading carries no brand split") if total is not None else (None, "")
    if total == 0:
        return "impressions", ""
    if total:
        named = (metrics.get(EXPOSURE, 0) + metrics.get("branded_impressions", 0)) / total
        floor = st.cal.get("brand_split", {}).get("min_named_share", 0.5)
        if named < floor:
            return "impressions", (f"only {named:.0%} of impressions are on queries Search Console names "
                                   f"(under {floor:.0%}), so non-branded impressions cannot be measured here; "
                                   "the target is on total impressions, with the branded figure beside it")
    return EXPOSURE, ""


def cmd_propose(st, a):
    rows = st.of(a.site)
    if not rows:
        sys.exit(f"no reading for {a.site} yet — record a baseline first.")
    last = rows[-1]
    m = last["metrics"]
    metric, why_metric = exposure_metric(st, m)
    if metric is None:
        sys.exit("the latest reading has neither nonbranded_impressions nor impressions.")
    base = m[metric]
    cal = st.cal
    stages, growth = cal.get("stages", {}), cal.get("growth", {})
    period = cal.get("period_days", 28)
    n = growth.get("target_periods", 3)
    by = day(last["period_end"]) + dt.timedelta(days=period * n)
    stage = ("pre-traction" if base < stages.get("pre_traction_below", 500)
             else "established" if base >= stages.get("established_from", 10000) else "emerging")

    print(f"{a.site} — baseline period ending {last['period_end']}")
    print(f"  {metric}: {base:,.0f}   stage: {stage}")
    if why_metric:
        print(f"  note: {why_metric}")
    share = indexed_share(m)
    if share is not None:
        gate = cal.get("gate", {}).get("indexed_share_min", 0.9)
        print(f"  index coverage: {share:.0%}" + ("" if share >= gate else
              f"   ← under {gate:.0%}: fix this first; an exposure target is untestable until it holds"))
    notes = st.overlapping_notes(last["period_end"])
    for note in notes:
        print(f"  PROVISIONAL baseline — the period overlaps “{note['what']}”. Take it again after {note.get('until', note['date'])}.")

    proposals = []
    ladder = [t for t in stages.get("threshold_ladder", [50, 100, 250, 500]) if t > base * 1.25 and t >= base + 10]
    if stage == "pre-traction" and ladder:
        value = ladder[0]
        basis = (f"threshold: the next step above a baseline of {base:,.0f}. No growth-rate target — "
                 "at this volume the noise is wider than any plausible growth. Pair it with input "
                 "targets (pages indexed, pages published or refreshed, inbound links placed).")
    else:
        own = trailing_growth(st, rows, metric)
        lo, hi = growth.get("clamp", [0.0, 0.3])
        g = min(max(own, lo), hi) if own is not None else growth.get("default", 0.15)
        value = round(base * (1 + g) ** n)
        src = f"the site's own trailing median ({own:+.0%}, clamped to {g:+.0%})" if own is not None \
            else f"the default {g:.0%} — a convention, to be replaced by the site's own history"
        basis = f"growth: {base:,.0f} × (1 + {g:.0%})^{n}, from {src}."
    proposals.append({"metric": metric, "value": value, "by": by.isoformat(), "basis": basis})
    if share is not None and share < 1:
        proposals.append({"metric": "indexed_share", "value": 1.0,
                          "by": (day(last["period_end"]) + dt.timedelta(days=period)).isoformat(),
                          "basis": "the gate: every page that deserves indexing, indexed."})

    print("\n  proposed — for the owner to approve or change, then `set-target`:")
    for p in proposals:
        print(f"    {p['metric']} → {fmt(p['metric'], p['value'])} by {p['by']}")
        print(f"      {p['basis']}")
    if a.json:
        print(json.dumps({"site": a.site, "stage": stage, "baseline": last, "provisional": bool(notes),
                          "proposals": proposals}, ensure_ascii=False, indent=2))


def cmd_set_target(st, a):
    rows = st.of(a.site)
    baseline = rows[-1]["metrics"].get(a.metric) if rows else None
    if a.metric == "indexed_share" and rows and baseline is None:
        baseline = indexed_share(rows[-1]["metrics"])
    today = (a.today or dt.date.today().isoformat())
    targets = st.targets.setdefault(a.site, [])
    old = next((t for t in targets if t["metric"] == a.metric and t.get("status") == "active"), None)
    new = {"metric": a.metric, "value": a.value, "by": a.by, "set_on": today,
           "baseline": baseline, "baseline_period_end": rows[-1]["period_end"] if rows else None,
           "basis": a.basis or "", "status": "active"}
    if old:
        old["status"] = "restated"
        old["restated_on"] = today
        new["restates"] = {"value": old["value"], "by": old["by"], "set_on": old["set_on"]}
        if not a.basis:
            sys.exit("restating a target needs --basis: the written reason is the record.")
        recent = [t for t in targets if t["metric"] == a.metric and t.get("restated_on")
                  and (day(today) - day(t["restated_on"])).days < 84 and t is not old]
        if recent:
            print("  warning: this metric's target was already restated within the last quarter.")
    targets.append(new)
    with open(st.targets_path, "w", encoding="utf-8") as f:
        json.dump(st.targets, f, ensure_ascii=False, indent=2, sort_keys=True)
        f.write("\n")
    print(f"{'restated' if old else 'set'}: {a.site} · {a.metric} → {fmt(a.metric, a.value)} by {a.by}")


def cmd_action(st, a):
    date = a.date or dt.date.today().isoformat()
    recheck = day(date) + dt.timedelta(days=st.lag(a.metric))
    row = {"date": date, "site": a.site, "metric": a.metric, "what": a.what,
           "recheck": recheck.isoformat()}
    write_lines(st.actions_path, sorted(st.actions + [row], key=lambda r: r["date"]))
    print(f"logged: {a.what}\n  judged no earlier than {recheck} ({st.lag(a.metric)} days — the lag of {a.metric})")


def verdict(st, site, target, rows, today):
    """One of: no reading · blocked · too early · met · on track · behind · below once · missed."""
    metric, goal = target["metric"], target["value"]
    if not rows:
        return "no reading", "record a reading first"
    last = rows[-1]
    m = last["metrics"]
    value = indexed_share(m) if metric == "indexed_share" else m.get(metric)
    if value is None:
        return "no reading", f"the latest reading does not carry {metric}"

    if metric != "indexed_share":
        blockers = list(m.get("blockers", []))
        share = indexed_share(m)
        gate = st.cal.get("gate", {}).get("indexed_share_min", 0.9)
        if share is not None and share < gate:
            blockers.append(f"index coverage {share:.0%} is under the {gate:.0%} gate")
        if blockers:
            return "blocked", "; ".join(blockers) + " — fix that first, the clock restarts"

    pending = [x for x in st.actions if x["site"] == site and x["metric"] == metric
               and day(x["recheck"]) > today]
    deadline = day(target["by"])
    noise = st.cal.get("noise", {})

    if value >= goal:
        return "met", f"{fmt(metric, value)} against {fmt(metric, goal)}"

    if today <= deadline:
        base, start = target.get("baseline"), day(target["set_on"])
        if pending:
            p = max(pending, key=lambda x: x["recheck"])
            return "too early", f"“{p['what']}” ({p['date']}) is judged no earlier than {p['recheck']}"
        if base and base > 0 and deadline > start and metric not in RATES:
            frac = min(max((day(last["period_end"]) - start).days / (deadline - start).days, 0), 1)
            expected = base * (goal / base) ** frac
            if z(expected, value) <= noise.get("flag_z", 2.0):
                return "on track", f"{fmt(metric, value)}; the pace line is at {expected:,.0f}"
            return "behind", f"{fmt(metric, value)} against a pace line of {expected:,.0f} — watch, the window is open until {deadline}"
        return "on track", f"{fmt(metric, value)} of {fmt(metric, goal)}; window open until {deadline}"

    if pending:
        p = max(pending, key=lambda x: x["recheck"])
        return "too early", f"past the date, but “{p['what']}” is judged no earlier than {p['recheck']}"
    if metric not in RATES and z(goal, value) <= noise.get("flag_z", 2.0):
        return "met", f"{fmt(metric, value)} is inside the noise band of {fmt(metric, goal)}"
    need = noise.get("missed_after_periods", 2)
    after = [r for r in rows if day(r["period_end"]) > deadline]
    below = [r for r in after if (r["metrics"].get(metric) or 0) < goal]
    if len(after) >= need and len(below) >= need:
        return "missed", f"{fmt(metric, value)} against {fmt(metric, goal)}, {need} periods past the date — diagnose, then ONE rung of the action ladder"
    return "below once", f"{fmt(metric, value)} against {fmt(metric, goal)} — confirm with the next period before calling it missed"


def cmd_review(st, a):
    today = day(a.today) if a.today else dt.date.today()
    noise = st.cal.get("noise", {})
    floor = noise.get("min_count_for_percent", 20)
    out = []
    for site in ([a.site] if a.site else st.sites()):
        rows = st.of(site)
        block = {"site": site, "targets": [], "changes": [], "due_actions": []}
        print(f"\n{site}")
        if rows:
            last = rows[-1]
            age = (today - day(last["period_end"])).days
            print(f"  latest reading: period ending {last['period_end']} ({age} days ago)")
            for n in st.overlapping_notes(last["period_end"]):
                print(f"  in this period: {n['what']} ({n['date']}–{n.get('until', n['date'])})")
        active = [t for t in st.targets.get(site, []) if t.get("status") == "active"]
        if not active:
            print("  no target set — `propose`, then the owner approves and `set-target`.")
        for t in active:
            state, why = verdict(st, site, t, rows, today)
            block["targets"].append({"metric": t["metric"], "state": state, "why": why})
            print(f"  [{state.upper()}] {t['metric']} → {fmt(t['metric'], t['value'])} by {t['by']}: {why}")
        if len(rows) >= 2:
            cur, prev = rows[-1]["metrics"], rows[-2]["metrics"]
            print(f"  against the period ending {rows[-2]['period_end']}:")
            for k in sorted(set(cur) & set(prev)):
                if k in ("blockers", "indexable") or not isinstance(cur[k], (int, float)):
                    continue
                x, y = cur[k], prev[k]
                if k in RATES:
                    line, flag = f"{y:.0%} → {x:.0%}", ""
                else:
                    zz = z(x, y)
                    flag = (" ← REGRESSION" if zz <= -noise.get("regression_z", 3.0) else
                            " ← flag" if abs(zz) >= noise.get("flag_z", 2.0) else "")
                    pct = "" if min(x, y) < floor or y == 0 else f" ({x / y - 1:+.0%})"
                    line = f"{y:,.0f} → {x:,.0f}{pct}  z={zz:+.1f}"
                    if min(x, y) < floor:
                        line += "  (under %d events: raw numbers only)" % floor
                    block["changes"].append({"metric": k, "previous": y, "current": x, "z": round(zz, 2)})
                print(f"    {k}: {line}{flag}")
        for x in st.actions:
            if x["site"] == site and day(x["recheck"]) <= today and not x.get("judged"):
                block["due_actions"].append(x)
                print(f"  due for judgment since {x['recheck']}: “{x['what']}” ({x['metric']}, done {x['date']})")
        out.append(block)
    if a.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))


def cmd_status(st, a):
    today = day(a.today) if a.today else dt.date.today()
    period = st.cal.get("period_days", 28)
    lag = st.cal.get("reading_lag_days", 3)
    print(f"state: {st.dir}")
    if not st.sites():
        print("  empty — the first run is a baseline.")
    for site in st.sites():
        rows = st.of(site)
        if not rows:
            print(f"  {site}: a target and no reading")
            continue
        nxt = day(rows[-1]["period_end"]) + dt.timedelta(days=period + lag)
        when = "DUE" if nxt <= today else f"next from {nxt}"
        active = sum(1 for t in st.targets.get(site, []) if t.get("status") == "active")
        print(f"  {site}: {len(rows)} reading(s), last period ended {rows[-1]['period_end']}; "
              f"{active} active target(s); reading {when}")
    briefs = os.path.join(st.dir, "briefs")
    if os.path.isdir(briefs):
        for name in sorted(os.listdir(briefs)):
            if not name.endswith(".md"):
                continue
            status = review = ""
            with open(os.path.join(briefs, name), encoding="utf-8") as f:
                for line in f:
                    s = line.strip().lstrip("- ")
                    if s.startswith("Status:") and not status:
                        status = s.split(":", 1)[1].split("<!--")[0].strip()
                    if s.startswith("Review date:") and not review:
                        review = s.split(":", 1)[1].split("<!--")[0].strip()
            print(f"  brief {name}: {status or 'no status'}" + (f"; review {review}" if review else ""))


def cmd_due(st, a):
    """One line per clock: how old the last reading and the last live check are.

    Nothing here runs by itself, so this is how every other skill says a reading is
    due. It never fails: a due reading is a reminder, not an error.
    """
    today = day(a.today) if a.today else dt.date.today()
    period = st.cal.get("period_days", 28)
    lag = st.cal.get("reading_lag_days", 3)
    ends = sorted({r["period_end"] for r in st.readings})
    if not ends:
        print("reading: none recorded — the first run is a setup run (seo-measure)")
    else:
        last = day(ends[-1])
        nxt = last + dt.timedelta(days=period + lag)
        state = f"DUE since {nxt}" if today >= nxt else f"next due {nxt}"
        print(f"reading: last period ended {last} ({(today - last).days} days ago) — {state} (seo-measure)")
    health = load_json(os.path.join(st.dir, "health.json"), {})
    checked = sorted(v["checked"] for v in health.values() if isinstance(v, dict) and v.get("checked"))
    if not checked:
        print("live check: never run with --state (web-seo, live_check.py)")
    else:
        last = day(checked[0])                     # the property checked longest ago
        nxt = last + dt.timedelta(days=7)
        state = f"DUE since {nxt}" if today >= nxt else f"next due {nxt}"
        print(f"live check: last run {last} ({(today - last).days} days ago) — {state} (web-seo)")


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--state", help="the state directory (default: state_dir in .claude/seo-site.json, else .seo)")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("record", help="store one period's numbers for one site")
    s.add_argument("--site", required=True)
    s.add_argument("--period-end", required=True, help="last day of the 28-day period, YYYY-MM-DD")
    s.add_argument("--note")
    s.add_argument("--source", help="where the numbers came from, e.g. a snapshot file")
    s.add_argument("metrics", nargs="+", help="name=value …; blocker=\"text\" records a red leading indicator")

    s = sub.add_parser("annotate", help="record something outside the site that moves the numbers")
    s.add_argument("--date", required=True)
    s.add_argument("--until")
    s.add_argument("--site")
    s.add_argument("--what", required=True)

    s = sub.add_parser("propose", help="read the baseline, name the stage, propose targets")
    s.add_argument("--site", required=True)
    s.add_argument("--json", action="store_true")

    s = sub.add_parser("set-target", help="record a target the owner approved (restating needs --basis)")
    s.add_argument("--site", required=True)
    s.add_argument("--metric", required=True)
    s.add_argument("--value", required=True, type=float)
    s.add_argument("--by", required=True)
    s.add_argument("--basis")
    s.add_argument("--today")

    s = sub.add_parser("action", help="log one change, with the date it can first be judged")
    s.add_argument("--site", required=True)
    s.add_argument("--metric", required=True)
    s.add_argument("--what", required=True)
    s.add_argument("--date")

    s = sub.add_parser("review", help="the verdict on every active target, and what moved")
    s.add_argument("--site")
    s.add_argument("--today")
    s.add_argument("--json", action="store_true")

    s = sub.add_parser("due", help="how old the last reading and live check are, and when each is next due")
    s.add_argument("--today")

    s = sub.add_parser("status", help="what exists and what is due")
    s.add_argument("--today")

    a = p.parse_args()
    st = State(state_dir(a.state))
    {"record": cmd_record, "annotate": cmd_annotate, "propose": cmd_propose,
     "set-target": cmd_set_target, "action": cmd_action, "review": cmd_review,
     "status": cmd_status, "due": cmd_due}[a.cmd](st, a)


if __name__ == "__main__":
    main()
