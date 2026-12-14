#!/usr/bin/env python3
"""Summarise a stress campaign (overnight.sh) into a markdown report.

Usage: summarize.py CAMPAIGN_DIR    (report on stdout; safe to run any time)

Reads runs.tsv and every *-rb-stress-*.json in the directory. A run
counts as valid only if it finished and its negative control was caught in
every direction where its bug can show (main_to_isr for single bytes, both
directions for blocks).
"""
import csv
import glob
import json
import os
import sys
from collections import defaultdict

CONTROL = "broken (negative control)"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decode import MULTICORE_DOCUMENTED, MUTANTS, UNSAFE_BY_OWN_DOCS   # noqa: E402  (SMP documented mode; mutants.c; unsafe by docs)
DIRS = ["isr_to_main", "main_to_isr"]


def control_caught(rec):
    """The negative control showed errors where its bug can show: main_to_isr
    for single bytes, both directions for blocks, either direction in SMP."""
    ctrl = next(l for l in rec["libs"] if l["name"] == CONTROL)
    if rec.get("smp", False):
        return any(ctrl[x]["errors"] > 0 for x in DIRS)
    must = DIRS if rec.get("mode", "").startswith("blocks") else ["main_to_isr"]
    return all(ctrl[x]["errors"] > 0 for x in must)


def harness_fault(rec):
    """A run whose result the test harness itself spoiled, or None. RP2350
    SMP with one image per library and code in SRAM, before the startup
    code reset core 1 (2026-11-16, README "RP2350"): core 1 went on running
    the previous library's code while core 0 copied the next image over it."""
    if (rec.get("smp") and rec.get("code_location") == "sram"
            and (rec.get("images") or {}).get("kind") == "per_library"
            and rec.get("time", "") < "2026-11-16T06:00:00Z"):
        return "harness: core 1 not reset"
    return None


def analyse(d):
    """runs (runs.tsv rows), records {path: record}, valid / invalid /
    unfinished run rows, and per-library aggregates over the valid runs."""
    with open(os.path.join(d, "runs.tsv")) as fh:
        runs = list(csv.DictReader(fh, delimiter="\t"))
    # every stress record of the directory, the Nordic ones (*-rb-nordic-stress-*) too (before tools-v1.4.1 they were
    # not matched, and their runs counted as unfinished without a word); keyed as runs.tsv names them (a campaign copied
    # elsewhere: by the file's name in the directory)
    found = {}
    for pat in ("*-rb-stress-*.json", "*-rb-nordic-stress-*.json"):
        for path in glob.glob(os.path.join(d, pat)):
            with open(path) as fh:
                found[os.path.basename(path)] = json.load(fh)
    records = {}
    for r in runs:
        if r["record"] in ("", "-"):
            continue
        base = os.path.basename(r["record"])
        if base in found:
            records[r["record"]] = found[base]
        elif os.path.exists(r["record"]) or os.path.exists(os.path.join(d, base)):
            # a record of runs.tsv that is there but not read as one: the summary would miss it
            sys.exit(f"summarize: {base} (runs.tsv run {r['run']}) is in {d} but is not read as a stress record")

    agg = defaultdict(lambda: {"runs": 0, "bytes": 0, "irqs": 0, "errors": 0, "runs_with_errors": [], "starved": 0,
                               "dnf": 0, "runs_dnf": [],
                               "full": {x: 0 for x in DIRS}, "empty": {x: 0 for x in DIRS}})
    valid, invalid, unfinished = [], [], []
    for r in runs:
        rec = records.get(r["record"])
        if rec is None:
            unfinished.append(r)
            continue
        smp = rec.get("smp", False)
        if not control_caught(rec) or harness_fault(rec):
            invalid.append(r)
            continue
        valid.append(r)
        for lib in rec["libs"]:
            # not_run: a library a run left out (LIBS; a campaign in parts runs each library in one part only)
            if lib["name"] == CONTROL or lib.get("n/a") or lib["name"] in MUTANTS or lib.get("not_run"):
                continue
            # SMP runs (RP2350, other side on core 1) are kept apart; there
            # only MULTICORE_DOCUMENTED libraries are in their documented mode.
            tags = []
            if rec.get("sweep") is not None:   # sweep: trials, not a byte stream
                tags.append("sweep")
            if smp:
                tags.append("SMP" if lib["name"] in MULTICORE_DOCUMENTED else "SMP, single-core design")
            key = lib["name"] + (f" [{', '.join(tags)}]" if tags else "")
            a = agg[key]
            a["runs"] += 1
            # one library per reset (run.sh PER_LIB=1): a library that did not
            # finish in its time limit; its counters are what it got to
            if lib.get("did_not_finish"):
                a["dnf"] += 1
                a["runs_dnf"].append(r["run"])
            errs = 0
            for x in DIRS:
                a["bytes"] += lib[x]["transferred"]
                a["irqs"] += lib[x]["irqs"]
                errs += lib[x]["errors"]
                a["full"][x] += lib[x]["full_events"] > 0
                a["empty"][x] += lib[x]["empty_events"] > 0
            a["errors"] += errs
            a["starved"] += sum(1 for s in rec.get("starved", []) if s.startswith(lib["name"] + " / "))
            if errs:
                a["runs_with_errors"].append(r["run"])
    return runs, records, valid, invalid, unfinished, agg


def join_parts(dirs):
    """A campaign run in parts (overnight.sh LIBS with LIBS_BUNDLE=1 and CAMPAIGN_PART "k/N"; the SAM D20 since
    2026-12-01, whose flash holds a third of the libraries' images at a time): None if no record of dirs names a part.
    Otherwise N, after checking that the parts make one campaign, and exiting if not: every part 1/N..N/N present
    once, each directory of one part only, one source commit, the same rotation entries in every part (runs.tsv:
    mode, prescaler, cache, code, transfers; retries aside), and every library run in exactly one part (the control,
    the mutants and libraries not applicable in every part)."""
    parts, plain = {}, []
    for d in dirs:
        runs, records, valid, _, _, _ = analyse(d)
        ps = {rec.get("part") for rec in records.values()}
        if ps <= {None}:
            plain.append(d)
            continue
        if None in ps or len(ps) != 1:
            sys.exit(f"{d}: records of more than one part, or with and without one: {sorted(map(str, ps))}")
        p = ps.pop()
        if p in parts:
            sys.exit(f"part {p} twice: {parts[p]['dir']} and {d}")
        ran, names = set(), set()
        for rec in records.values():
            for lib in rec["libs"]:
                names.add(lib["name"])
                if not lib.get("not_run") and lib["name"] != CONTROL and lib["name"] not in MUTANTS:
                    ran.add(lib["name"])
        parts[p] = {"dir": d, "ran": ran, "names": names,
                    "entries": sorted((r["mode"], r["prescaler"], r["cache"], r["code"], r["transfers"])
                                      for r in runs if not r["run"].endswith("r")),
                    "commits": {rec.get("source_commit") for rec in records.values()}}
    if not parts:
        return None
    if plain:
        sys.exit(f"a campaign in parts ({', '.join(sorted(parts))}) and whole campaigns of the same board: {plain}")
    ns = {p.split("/")[-1] for p in parts}
    if len(ns) != 1 or not all(p.split("/")[0].isdigit() for p in parts):
        sys.exit(f"parts not of one count: {sorted(parts)}")
    n = int(ns.pop())
    want = [f"{k}/{n}" for k in range(1, n + 1)]
    if sorted(parts, key=lambda p: int(p.split("/")[0])) != want:
        sys.exit(f"the parts present are {sorted(parts)}, not all of {want}")
    commits = set().union(*(v["commits"] for v in parts.values()))
    if len(commits) != 1:
        sys.exit(f"the parts were made at more than one commit: {sorted(map(str, commits))}")
    first = parts[want[0]]["entries"]
    for p in want[1:]:
        if parts[p]["entries"] != first:
            sys.exit(f"part {p} ran other rotation entries than part {want[0]}")
    names = set().union(*(v["names"] for v in parts.values())) - {CONTROL} - set(MUTANTS)
    seen = {}
    for p in want:
        for lib in parts[p]["ran"]:
            if lib in seen:
                sys.exit(f"{lib} ran in part {seen[lib]} and in part {p}")
            seen[lib] = p
    missing = names - set(seen)
    if missing:
        sys.exit(f"libraries run in no part: {sorted(missing)}")
    return n


def mutant_table(rows, records, valid):
    """Per mutant and run mode (runs.tsv mode): in how many valid runs it
    was caught, per direction. {(mutant, mode): [runs, caught i2m, caught m2i]}"""
    for r in valid:
        rec = records[r["record"]]
        for lib in rec["libs"]:
            if lib["name"] in MUTANTS and not lib.get("n/a"):
                c = rows.setdefault((lib["name"], r["mode"]), [0, 0, 0])
                c[0] += 1
                c[1] += lib["isr_to_main"]["errors"] > 0
                c[2] += lib["main_to_isr"]["errors"] > 0
    return rows


def real_errors(agg):
    """Libraries with errors, leaving out configurations that are not
    ISR-safe by their own docs and single-core designs in SMP runs."""
    return {n: a for n, a in agg.items()
            if a["errors"] and n.split(" [")[0] not in UNSAFE_BY_OWN_DOCS and "single-core design" not in n}


def main():
    d = sys.argv[1]
    runs, records, valid, invalid, unfinished, agg = analyse(d)
    print(f"# Stress campaign {os.path.basename(d)}\n")
    retries = sum(1 for r in runs if r["run"].endswith("r"))
    cycles = sum(1 for r in runs if r.get("power_cycled") == "yes")
    print(f"Runs started: {len(runs)}; valid: {len(valid)}; no record (run failed on the board): {len(unfinished)}; "
          f"invalid (control not caught, or harness fault): {len(invalid)}. Retries after a failed run: {retries}; "
          f"runs preceded by a power cycle: {cycles}.\n")
    errs = real_errors(agg)
    if errs:
        print("**ERRORS in real libraries:** " + ", ".join(
            f"{n} ({a['errors']} errors in runs {', '.join(a['runs_with_errors'])})" for n, a in errs.items()) + "\n")
    else:
        print("**No errors in any real library across all valid runs.**\n")
    dnf = {n: a for n, a in agg.items() if a["dnf"]}
    if dnf:
        print("**Did not finish in their time limit (one library per reset; not error-free):** " + ", ".join(
            f"{n} (runs {', '.join(a['runs_dnf'])})" for n, a in dnf.items()) + "\n")

    print("## Per library (valid runs)\n")
    print("| Library | Runs | Bytes | Interrupts | Errors | Starved parts | Did not finish | Full reached isr→main / main→isr | Empty reached isr→main / main→isr |")
    print("|---|---|---|---|---|---|---|---|---|")
    for name, a in agg.items():
        tag = " *(not claimed ISR-safe)*" if name in UNSAFE_BY_OWN_DOCS else ""
        print(f"| {name}{tag} | {a['runs']} | {a['bytes']:,} | {a['irqs']:,} | {a['errors']:,} | {a['starved']} | {a['dnf']} | "
              f"{a['full']['isr_to_main']} / {a['full']['main_to_isr']} | "
              f"{a['empty']['isr_to_main']} / {a['empty']['main_to_isr']} |")

    mt = mutant_table({}, records, valid)
    if mt:
        print("\n## Mutants (mutants.c): valid runs where each was caught, isr→main / main→isr\n")
        modes = sorted({m for _, m in mt})
        print("| Mutant | " + " | ".join(modes) + " |")
        print("|---|" + "---|" * len(modes))
        for name in sorted({n for n, _ in mt}):
            cells = []
            for m in modes:
                c = mt.get((name, m))
                cells.append(f"{c[1]} / {c[2]} of {c[0]}" if c else "-")
            print(f"| {name[8:]} | " + " | ".join(cells) + " |")

    print("\n## Runs\n")
    print("Sweep runs (modes sweep*): 'Interrupts' are trials, one interrupt each; "
          "'Bytes/lib/dir' in the run table is the number of start positions.\n")
    print("| Run | Start (UTC) | Mode | Prescaler | Cache | Code | Flags | Bytes/lib/dir | Seeds | Status |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for r in runs:
        hf = harness_fault(records[r["record"]]) if r["record"] in records else None
        status = ("valid" if r in valid else f"invalid ({hf})" if hf else "invalid (control)" if r in invalid
                  else "build failed" if r["exit"] == "3"
                  else "too slow: still running at the time limit" if r["exit"] == "4"
                  else f"did not finish (exit {r['exit']})")
        if r.get("power_cycled") == "yes":
            status += ", after power cycle"
        code = r.get("code") or ("sram" if "sram" in r.get("ldscript", "") else "flash")
        print(f"| {r['run']} | {r['start_utc']} | {r['mode']} | {r['prescaler']} | {'on' if r['cache'] == '1' else 'off'} | "
              f"{code} | {r.get('opt') or '-O2'}{' LTO' if r.get('lto') == '1' else ''}{(' ' + r['compiler']) if r.get('compiler') not in (None, '', 'gcc') else ''} | {int(r['transfers']):,} | "
              f"{r['main_seed']} / {r['isr_seed']} | {status} |")


if __name__ == "__main__":
    main()
