#!/usr/bin/env python3
"""Write RESULTS.md's GenMC table and its intro line from each configuration's newest GenMC result (the configurations'
results, read as gen_libdata.py reads them), so no row carries a hand-written commit, version or count.

Usage: python3 site/genmc_table.py [--check | --print]
Replaces the text between <!-- table:genmc --> and <!-- /table:genmc --> in RESULTS.md: one row per configuration with
a GenMC result (every configuration, also one off the comparison page, as the speed table lists them), in name order
(no ranking): its name, version and commit as the speed table writes them, the tools version, and the result: the
verdict with the executions of the single-byte scenario, then each further scenario the result has, with its
executions, and the configuration's notes ([N..], site/data/libs-meta.json). The intro line names the dates of the
results and the configurations of each date.
--check: exit 1 if RESULTS.md is not up to date; --print: the block to stdout, RESULTS.md untouched.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def block():
    sys.path.insert(0, HERE)
    import gen_libdata, results_tables   # noqa: E402  (the configurations' results; the speed table's versions)
    ver = results_tables.versions()
    meta = json.load(open(os.path.join(HERE, "data/libs-meta.json"), encoding="utf-8"))
    rows, dates = [], {}
    cs = sorted(gen_libdata.configs(ROOT), key=lambda c: c[1]["config"].lower())
    unit = {}   # a unit's directory -> its configurations' names, for a configuration with no meta entry of its own
    for d, use, _ in cs:
        unit.setdefault(os.path.dirname(os.path.dirname(d)), []).append(use["config"])
    for d, use, res in cs:
        name = use["config"]
        sib = next((x for x in unit[os.path.dirname(os.path.dirname(d))] if x in ver), None)
        shown_ver = ver.get(name) or (ver[sib] if sib else "–")
        for k, r in sorted(res.items()):
            if not k.startswith("genmc|") or not isinstance(r, dict):
                continue
            mode, cores = k.split("|")[2], k.split("|")[3]
            sc = {s["scenario"]: s for s in r.get("scenarios") or []}
            one = sc.get("single")
            res_ = f"**{r['verdict']}" + (f" ({one['executions']})" if one else "") + "**"
            more = [f"{n} ({s['executions']})" for n, s in sorted(sc.items()) if n != "single" and s.get("verdict") == r["verdict"]]
            if more:
                res_ += "; also " + ", ".join(more)
            m = meta.get(name) if isinstance(meta.get(name), dict) else {}
            notes = " ".join(f"[{n}]" for n in (m.get("notes") or []))
            label = name + (f", {mode}" if mode != "SPSC" else "") + (", two cores" if cores == "2" else "")
            tools = (r.get("tools") or "").replace("tools-v", "tools v")
            rows.append(f"| {label} | {shown_ver} | {tools} | {res_}{' ' + notes if notes else ''} |")
            dates.setdefault(r["date"], []).append(label)
    intro = ("Results of " + "; ".join(f"{dt} ({', '.join(ns)})" for dt, ns in sorted(dates.items()))
             + ", each at the commit its row names. The count is the executions of the single-byte scenario; "
             "\"also\": the result's further scenarios, with their executions.")
    return "\n".join([intro, "", "| Configuration | Version · commit | Tools | Result |", "|---|---|---|---|"] + rows)


def main():
    b = block()
    if "--print" in sys.argv:
        print(b)
        return 0
    p = os.path.join(ROOT, "RESULTS.md")
    s = open(p, encoding="utf-8").read()
    m = re.search(r"(<!-- table:genmc -->\n)(.*?)(\n<!-- /table:genmc -->)", s, re.S)
    if not m:
        sys.exit("RESULTS.md has no <!-- table:genmc --> ... <!-- /table:genmc --> block")
    new = s[:m.start(2)] + b + s[m.end(2):]
    # the summary line of the table's fold-out, from the same results
    rows = [l for l in b.splitlines() if l.startswith("| ") and not l.startswith(("| Configuration", "|---"))]
    npass = sum("**pass" in l for l in rows)
    line = (f"<summary><strong>Model checking</strong> (GenMC, C11 memory model): {len(rows)} configurations"
            + (", all pass" if npass == len(rows) else f", {npass} pass, {len(rows) - npass} do not") + "</summary>")
    new, k = re.subn(r'(<details id="model-checking-genmc-c11-memory-model" markdown="1">\n)<summary>.*?</summary>',
                     lambda x: x.group(1) + line, new, count=1)
    if k != 1:
        sys.exit('RESULTS.md has no <details id="model-checking-genmc-c11-memory-model" markdown="1"> with a <summary> line')
    if "--check" in sys.argv:
        return 0 if new == s else 1
    if new != s:
        open(p, "w", encoding="utf-8").write(new)
    print("RESULTS.md: GenMC table written")
    return 0


if __name__ == "__main__":
    sys.exit(main())
