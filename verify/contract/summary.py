#!/usr/bin/env python3
"""Turn the output of run.sh into the comparison page's data.

Usage: summary.py OUTPUT.txt [--single] [--commit C] [--date D] [--json site/data/contract.json]
       summary.py --stored [--from DIR] [--json FILE | --check] [--runs-tsv FILE]

OUTPUT.txt is what `bash run.sh` printed (one line per configuration:
name, capacity, trials, pass/FAIL; the run's exit line last). --commit is
the commit run.sh was run at (default: the last commit that changed
verify/contract), --date the day of the run (default: the file's date),
--single for a run with CONTRACT_DOUBLE=0 (one interrupt per call; the
default is the full run, up to two interrupts per call).
Only a complete run is accepted (its "exit 0" line: every verdict as
expected, controls and mutants failed). site/gen_libdata.py reads the JSON
and keys it by the configuration names of the records; the page shows only
the configurations it shows anyway. Only the released units' configurations
enter the JSON (an allow list: site/data/row-library.json and contract-as.json, less
site/data/off-comparison.json).
--stored reads the runs site/data/contract.json is made from (STORED_RUNS below, a list: each run's path under
verify/contract, its checksum, commit, date and kind of run; they name held configurations, so they are kept on lab
and never exported): under this directory, or under DIR with --from (lab's verify/contract); --check then exits 1 if
site/data/contract.json is not what they give; --runs-tsv FILE writes which runs it was made from (path, sha256,
commit, date per line, as site/data/contract-run.tsv). A new run is stored the same way and
added to STORED (the reviewer's ruling, 2026-12-09: a run of other configurations, e.g. own2/run.sh's, beside the full
one). Each configuration comes from exactly one run: a name in two runs is an error. The file keeps the first run's
commit, date, source, interrupts per call and trials; with more than one run it also lists them ("runs": each run's
source, commit, date, interrupts per call, its configurations' names and its trials), so a one-run list gives the file
as before, and the file less "runs" and the later runs' entries is the first run's.
"""
import datetime
import hashlib
import tempfile
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
STORED = {"path": "held/runs/e075234-20261206/full-double.txt",
          "sha256": "c1fbde9f14cee8e51ab2fd53bcdd2fba0737f69f03f18ae989aed55cd5d83501",
          "commit": "e075234", "date": "2026-12-06", "single": False}
# every stored run, the first one first (STORED stays the first run, for a reader of one run)
STORED_RUNS = [STORED,
               {"path": "held/runs/934fca3-20261209/own2-double.txt",   # own2/run.sh: the configurations of 2026-12-08/09
                "sha256": "0443d9e0b322b496c4997cb5d2d949969b4ed4047401048525313ed9beb0581b",
                "commit": "934fca3", "date": "2026-12-09", "single": False}]
LINE = re.compile(r"^(?P<name>\S.*?)\s+capacity\s+(?P<cap>\d+)\s+(?P<trials>\d+) trials\s+(?P<v>pass|FAIL)\b")


def allowed_names():
    """The allow list (the reviewer's ruling, 2026-12-07): only the configurations of the released ring-buffer units
    enter the file: a run's name is a released configuration's record name, with or without its language suffix, or a
    name of site/data/contract-as.json (both joined from the released units by site/gate/join_pages.py). Any other name
    (a held configuration in a run made before its hold) never enters it; no list of held names is read."""
    rl = os.path.join(ROOT, "site/data/row-library.json")
    ca = os.path.join(ROOT, "site/data/contract-as.json")
    rb = list(json.load(open(rl, encoding="utf-8")).get("rb", {})) if os.path.exists(rl) else []
    oc = os.path.join(ROOT, "site/data/off-comparison.json")   # a unit off the comparison page: not in its data
    off = set(json.load(open(oc, encoding="utf-8"))) if os.path.exists(oc) else set()
    rb = [n for n in rb if n not in off]
    return ({n for n in rb} | {re.sub(r" \((C\+\+|C|Rust)\)$", "", n) for n in rb}
            | (set(json.load(open(ca, encoding="utf-8"))) if os.path.exists(ca) else set()))


def one_run(src, single, commit, date, allowed):
    """A run's output: its configurations (controls and mutants left out, only allowed names) and its facts."""
    text = open(src).read()
    if not re.search(r"^exit 0$", text, re.M):
        sys.exit(f"{src}: no 'exit 0' line (incomplete run, or a verdict not as expected)")
    commit = commit or subprocess.check_output(
        ["git", "-C", ROOT, "log", "-1", "--format=%h", "--", "verify/contract"], text=True).strip()
    date = date or datetime.date.fromtimestamp(os.path.getmtime(src)).isoformat()
    configs = {}
    for line in text.splitlines():
        m = LINE.match(line)
        if m and not m["name"].startswith(("control:", "mutant:")) and m["name"] in allowed:
            configs[m["name"]] = {"verdict": m["v"].lower(), "trials": int(m["trials"])}
    return {"commit": commit, "date": date, "source": os.path.basename(src),
            "interrupts_per_call": 1 if single else 2, "configs": configs}


def main():
    args = sys.argv[1:]
    check = "--check" in args
    opts = {}
    for k in ("--commit", "--date", "--json", "--from", "--runs-tsv"):
        if k in args:
            i = args.index(k)
            opts[k] = args[i + 1]
            del args[i:i + 2]
    allowed = allowed_names()
    if "--stored" in args:
        if [a for a in args if a not in ("--stored", "--check")]:
            sys.exit(__doc__)
        runs = []
        for st in STORED_RUNS:
            src = os.path.join(opts.get("--from", HERE), st["path"])
            if not os.path.exists(src):
                sys.exit(f"{src}: the stored run is not in this tree (it is not exported)")
            if hashlib.sha256(open(src, "rb").read()).hexdigest() != st["sha256"]:
                sys.exit(f"{src}: not the stored run (its checksum differs from STORED)")
            runs.append(one_run(src, st["single"], st["commit"], st["date"], allowed))
        if check and "--json" not in opts:
            fd, tmp = tempfile.mkstemp(suffix=".json")
            os.close(fd)
            opts["--json"] = tmp
    elif check:
        sys.exit(__doc__)
    else:
        single = "--single" in args
        if single:
            args.remove("--single")
        if len(args) != 1:
            sys.exit(__doc__)
        runs = [one_run(args[0], single, opts.get("--commit"), opts.get("--date"), allowed)]
    configs = {}
    for r in runs:
        for n, c in r["configs"].items():
            if n in configs:
                sys.exit(f"{n}: in two stored runs ({r['source']} and an earlier one); each configuration comes from one run")
            configs[n] = c
    first = runs[0]
    # the first run's facts stay at the top, its trials too; every later run is listed with its own (so the file less
    # "runs" and the later runs' entries is the first run's file, byte for byte)
    out = {"commit": first["commit"], "date": first["date"], "source": first["source"],
           "interrupts_per_call": first["interrupts_per_call"], "configs": configs,
           "trials": sum(c["trials"] for c in first["configs"].values())}
    if len(runs) > 1:
        out["runs"] = [{"source": r["source"], "commit": r["commit"], "date": r["date"],
                        "interrupts_per_call": r["interrupts_per_call"], "configs": list(r["configs"]),
                        "trials": sum(c["trials"] for c in r["configs"].values())} for r in runs]
    if "--json" in opts:
        json.dump(out, open(opts["--json"], "w"), indent=1, ensure_ascii=False)
    if "--runs-tsv" in opts:
        with open(opts["--runs-tsv"], "w", encoding="utf-8") as fh:
            fh.write("# the stored runs site/data/contract.json was made from (verify/contract/summary.py STORED_RUNS): "
                     "path under\n# verify/contract, sha256, commit, date\n")
            for st in STORED_RUNS:
                fh.write(f"{st['path']}\t{st['sha256']}\t{st['commit']}\t{st['date']}\n")
    if check:
        want = os.path.join(ROOT, "site/data/contract.json")
        got = open(opts["--json"]).read()
        os.remove(opts["--json"])
        if got != open(want).read():
            sys.exit("site/data/contract.json is not what the stored runs give (summary.py --stored --json site/data/contract.json)")
        print(f"site/data/contract.json: as the stored runs give it ({len(runs)} runs, {len(configs)} configurations)")
        return
    for n, c in configs.items():
        print(f"{n:44} {c['verdict']:5} {c['trials']:>8}")
    print(f"{len(configs)} configurations, " +
          ", ".join(f"{r['source']} at {r['commit']}, {r['date']}" for r in runs))


if __name__ == "__main__":
    main()
