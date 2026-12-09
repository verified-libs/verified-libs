#!/usr/bin/env python3
"""The stress tests' unit summaries (schema stress-unit-summary/1): records/campaign/<campaign>/<unit>/<board>.json,
one per library unit and board, made by the tools from a campaign's records when the records themselves are not in the
release (the reviewer, 2026-12-09: "the runs' records are not in this release"). Read here for the pages, never written.

A summary names its test ("ISR (main and an interrupt)" or "two interrupts (MPSC/SPMC)"), its board by name, and per
mode the runs, the valid runs (the test's own rule, valid_run_rule) and per library record name the library's counts
over the valid runs: runs, runs_with_errors, errors, starved (and did_not_finish in the ISR test), documented_mode, and
the row it is a configuration of ("configuration", a row of libs.json by name; "form" where the record is a form of the
row, such as its lock form). A mode entry with documented_mode false (a library run in a mode outside its documented
use: a two-core mode, a library not made for two cores) is never counted on a row and not shown on the pages
(the reviewer, 2026-12-09); the summary itself labels it.

  stress_summaries.py [ROOT]    print what the pages take from the summaries (a check; exit 1 on a fault)"""
import glob, json, os, re, sys

SCHEMA = "stress-unit-summary/1"
ISR, MP = "ISR (main and an interrupt)", "two interrupts (MPSC/SPMC)"
# the modes of each test, and the cores they use; a two-core mode of the ISR test counts in the two-cores column
ISR_ONE_CORE = ("single", "block", "sweep", "sweep-block", "dma", "sweep-dma")
ISR_TWO_CORES = ("smp", "smp-block", "sweep-smp", "sweep-smp-block")
MP_MODES = {"mpsc": ("MPSC", 1), "spmc": ("SPMC", 1), "oc-mpsc": ("MPSC", 2), "oc-spmc": ("SPMC", 2)}
COUNTS = ("runs", "runs_with_errors", "errors")


def load(root):
    """Every summary under ROOT/records/campaign/*/*/*.json: a list of (path from ROOT, summary). A file there that is
    not of the schema stops the run (no other file has this depth)."""
    out = []
    for f in sorted(glob.glob(os.path.join(root, "records", "campaign", "*", "*", "*.json"))):
        d = json.load(open(f, encoding="utf-8"))
        rel = os.path.relpath(f, root).replace(os.sep, "/")
        if d.get("schema") != SCHEMA:
            sys.exit(f"{rel}: not a {SCHEMA} summary")
        if d.get("test") not in (ISR, MP):
            sys.exit(f"{rel}: test {d.get('test')!r}")
        if d.get("records") != "the runs' records are not in this release":
            sys.exit(f"{rel}: no line that the runs' records are not in this release")
        for m, v in d["modes"].items():
            if m not in (ISR_ONE_CORE + ISR_TWO_CORES if d["test"] == ISR else tuple(MP_MODES)):
                sys.exit(f"{rel}: mode {m!r} is not a mode of the test {d['test']!r}")
            for k, e in v["libraries"].items():
                if not isinstance(e.get("documented_mode"), bool) or not e.get("configuration"):
                    sys.exit(f"{rel}: {m}: {k}: no documented_mode or configuration")
                if any(not isinstance(e.get(c), int) or e[c] < 0 for c in COUNTS + ("starved",)) or \
                        e["runs_with_errors"] > e["runs"] or e["runs"] > v["valid"] or (e["errors"] > 0) != (e["runs_with_errors"] > 0):
                    sys.exit(f"{rel}: {m}: {k}: counts that do not add up")
        out.append((rel, d))
    return out


def strip_lang(n):
    return re.sub(r" \((C\+\+|C|Rust)\)$", "", n)


def counted(e):
    """the counts of a summary's library entry as a row shows them: the valid runs less those in which the library was
    starved or did not finish without an error (reported, not counted, as the pages say of the ISR test's runs)"""
    nc = e.get("starved", 0) + e.get("did_not_finish", 0) if not e["errors"] else 0
    return {"runs": e["runs"] - nc, "errors": e["errors"], "runs_with_errors": e["runs_with_errors"],
            **({"not_counted": nc} if nc else {})}


def add(t, c):
    for k in COUNTS:
        t[k] = t.get(k, 0) + c[k]
    if c.get("not_counted"):
        t["not_counted"] = t.get("not_counted", 0) + c["not_counted"]
    return t


def for_rows(summaries, boards, meta, rows):
    """What the rows take from the summaries, by the configuration and mode each was measured on.
    boards: board name -> id; meta: libs-meta.json (record name -> entry); rows: row name -> record name.
    Returns {record name of the row: {"stress": {board: counts}, "smp": {board: counts},
             "mp_stress": {board: {MODE: counts + summary}}, "mp_stress_two_cores": {...},
             "mp_also": {board: {MODE: [{form, counts}]}}, "lock_isr": {board: counts + form}}}"""
    out, pend = {}, {}
    for rel, d in summaries:
        b = boards.get(d["board"])
        if b is None:
            sys.exit(f"{rel}: board {d['board']!r} is no board of the pages")
        for m, v in d["modes"].items():
            for rec, e in v["libraries"].items():
                if not e["documented_mode"]:
                    continue   # outside the documented use: never on a row (the summary labels it)
                row = rows.get(e["configuration"])
                if row is None:
                    sys.exit(f"{rel}: {m}: {rec}: configuration {e['configuration']!r} is no row")
                mm = meta[row]
                mp = mm.get("mp") or {}
                o = out.setdefault(row, {})
                c = counted(e)
                c_sum = dict(c, summary=rel, measured=d["measured"])
                if d["test"] == ISR:
                    if rec == row:
                        key = "stress" if m in ISR_ONE_CORE else "smp"
                        add(o.setdefault(key, {}).setdefault(b, {}), c)
                        o.setdefault(key + "_summaries", {}).setdefault(b, set()).add(rel)
                    elif rec in (mp.get("speed_from") or {}).values():   # the row's lock form, shown in its MP views
                        if m not in ISR_ONE_CORE:
                            sys.exit(f"{rel}: {m}: {rec}: a lock form in a two-core mode")
                        t = o.setdefault("lock_isr", {}).setdefault(b, {"form": e.get("form") or rec, "summary": rel})
                        add(t, c)
                    else:
                        sys.exit(f"{rel}: {m}: {rec}: neither the row {row!r} nor one of its modes' forms")
                else:
                    mode, cores = MP_MODES[m]
                    if mode not in (mp.get("modes") or []):
                        sys.exit(f"{rel}: {m}: {rec}: {row!r} has no mode {mode}")
                    if cores == 1 and mode not in (mp.get("two_interrupt_test") or []):
                        sys.exit(f"{rel}: {m}: {rec}: {row!r} has no two_interrupt_test {mode} in libs-meta")
                    if cores == 2 and mp.get("cores") != 2:
                        sys.exit(f"{rel}: {m}: {rec}: {row!r} is not a two-core row")
                    pend.setdefault((row, b, mode, cores), []).append(dict(c_sum, form=e.get("form") or rec, record=rec))
    # the two-interrupt test: in a mode's view the cell is the form whose speeds the view shows (libs-meta
    # mp.speed_from); the test's record names are its own, so a row with one form in a mode has that one, and a row
    # with several (pxq: Topology::MPSC, its reserve/commit form and Topology::MPMC in the MPSC runs) has the one whose
    # form ends the speed record's name; the others go in the cell's "more"
    for (row, b, mode, cores), es in sorted(pend.items()):
        o = out[row]
        shown = strip_lang((meta[row].get("mp", {}).get("speed_from") or {}).get(mode, row))
        pick = es if len(es) == 1 else [x for x in es if shown == x["form"] or shown.endswith(" " + x["form"])]
        if len(pick) != 1:
            sys.exit(f"{row}: {mode} on {b}: {len(es)} forms in the two-interrupt test, {len(pick)} of them the form "
                     f"its view's speeds are of ({shown!r})")
        key = "mp_stress" if cores == 1 else "mp_stress_two_cores"
        slot = o.setdefault(key, {}).setdefault(b, {})
        if mode in slot:
            sys.exit(f"{row}: {mode} on {b}: a second summary")
        slot[mode] = {k: v for k, v in pick[0].items() if k != "record"}
        rest = [{k: v for k, v in x.items() if k != "record"} for x in es if x is not pick[0]]
        if rest:
            o.setdefault("mp_also", {}).setdefault(b, {})[mode] = sorted(rest, key=lambda x: x["form"])
    for row, o in out.items():
        for b in ("stress_summaries", "smp_summaries"):
            if b in o:
                o[b] = {k: sorted(v) for k, v in o[b].items()}
        mp = (meta[row].get("mp") or {})
        for mode in mp.get("two_interrupt_test") or []:
            if not any(mode in v for v in o.get("mp_stress", {}).values()):
                sys.exit(f"{row}: libs-meta two_interrupt_test {mode}, and no summary of it on any board")
    for row, mm in meta.items():
        for mode in ((mm if isinstance(mm, dict) else {}).get("mp") or {}).get("two_interrupt_test") or []:
            if row not in out or not any(mode in v for v in out[row].get("mp_stress", {}).values()):
                sys.exit(f"{row}: libs-meta two_interrupt_test {mode}, and no summary of it")
    return out


def control(summaries, test=MP):
    """the control per campaign of a test: {campaign date: {"runs": n, "caught": n}}, each (board, campaigns, mode)
    once (the units' summaries of one board share the campaign)"""
    seen, out = set(), {}
    for rel, d in summaries:
        if d["test"] != test:
            continue
        for m, v in d["modes"].items():
            k = (d["board"], tuple(d["campaigns"]), m)
            if k in seen:
                continue
            seen.add(k)
            t = out.setdefault(d["measured"], {"runs": 0, "caught": 0})
            t["runs"] += v["runs"]
            t["caught"] += v["control_caught"]
    return out


if __name__ == "__main__":
    root = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), ".."))
    s = load(root)
    print(f"{len(s)} summaries")
    print(json.dumps(control(s), indent=1))
