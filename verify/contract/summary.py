#!/usr/bin/env python3
"""Turn the output of run.sh into the comparison page's data.

Usage: summary.py OUTPUT.txt [--single] [--commit C] [--date D] [--json site/data/contract.json]
       summary.py --stored [--json FILE | --check]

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
--stored reads the run site/data/contract.json is made from, kept in the tree (STORED below: its path under
verify/contract, its checksum, commit, date and kind of run; it names held configurations, so it is not exported);
--check then exits 1 if site/data/contract.json is not what it gives. A new run is stored the same way and STORED
changed with it.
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
LINE = re.compile(r"^(?P<name>\S.*?)\s+capacity\s+(?P<cap>\d+)\s+(?P<trials>\d+) trials\s+(?P<v>pass|FAIL)\b")


def main():
    args = sys.argv[1:]
    check = "--check" in args
    if "--stored" in args:
        src = os.path.join(HERE, STORED["path"])
        if not os.path.exists(src):
            sys.exit(f"{src}: the stored run is not in this tree (it is not exported)")
        if hashlib.sha256(open(src, "rb").read()).hexdigest() != STORED["sha256"]:
            sys.exit(f"{src}: not the stored run (its checksum differs from STORED)")
        rest = [a for a in args if a not in ("--stored", "--check")]
        args = [src, "--commit", STORED["commit"], "--date", STORED["date"]] + (["--single"] if STORED["single"] else []) + rest
        if check:
            fd, tmp = tempfile.mkstemp(suffix=".json")
            os.close(fd)
            args += ["--json", tmp]
    elif check:
        sys.exit(__doc__)
    opts = {}
    for k in ("--commit", "--date", "--json"):
        if k in args:
            i = args.index(k)
            opts[k] = args[i + 1]
            del args[i:i + 2]
    single = "--single" in args
    if single:
        args.remove("--single")
    if len(args) != 1:
        sys.exit(__doc__)
    src = args[0]
    text = open(src).read()
    if not re.search(r"^exit 0$", text, re.M):
        sys.exit(f"{src}: no 'exit 0' line (incomplete run, or a verdict not as expected)")
    commit = opts.get("--commit") or subprocess.check_output(
        ["git", "-C", ROOT, "log", "-1", "--format=%h", "--", "verify/contract"], text=True).strip()
    date = opts.get("--date") or datetime.date.fromtimestamp(os.path.getmtime(src)).isoformat()
    # The allow list (the reviewer's ruling, 2026-12-07): only the configurations of the released ring-buffer units
    # enter the file: a run's name is a released configuration's record name, with or without its language suffix,
    # or a name of site/data/contract-as.json (both joined from the released units by site/gate/join_pages.py). Any
    # other name (a held configuration in a run made before its hold) never enters it; no list of held names is read.
    rl = os.path.join(ROOT, "site/data/row-library.json")
    ca = os.path.join(ROOT, "site/data/contract-as.json")
    rb = list(json.load(open(rl, encoding="utf-8")).get("rb", {})) if os.path.exists(rl) else []
    oc = os.path.join(ROOT, "site/data/off-comparison.json")   # a unit off the comparison page: not in its data
    off = set(json.load(open(oc, encoding="utf-8"))) if os.path.exists(oc) else set()
    rb = [n for n in rb if n not in off]
    allowed = ({n for n in rb} | {re.sub(r" \((C\+\+|C|Rust)\)$", "", n) for n in rb}
               | (set(json.load(open(ca, encoding="utf-8"))) if os.path.exists(ca) else set()))
    configs = {}
    for line in text.splitlines():
        m = LINE.match(line)
        if m and not m["name"].startswith(("control:", "mutant:")) and m["name"] in allowed:
            configs[m["name"]] = {"verdict": m["v"].lower(), "trials": int(m["trials"])}
    out = {"commit": commit, "date": date, "source": os.path.basename(src),
           "interrupts_per_call": 1 if single else 2, "configs": configs,
           "trials": sum(c["trials"] for c in configs.values())}
    if "--json" in opts:
        json.dump(out, open(opts["--json"], "w"), indent=1, ensure_ascii=False)
    if check:
        want = os.path.join(ROOT, "site/data/contract.json")
        got = open(opts["--json"]).read()
        os.remove(opts["--json"])
        if got != open(want).read():
            sys.exit("site/data/contract.json is not what the stored run gives (summary.py --stored --json site/data/contract.json)")
        print(f"site/data/contract.json: as the stored run gives it ({len(configs)} configurations, {out['trials']} trials)")
        return
    for n, c in configs.items():
        print(f"{n:44} {c['verdict']:5} {c['trials']:>8}")
    print(f"{len(configs)} configurations, {out['trials']} trials, commit {commit}, {date}")


if __name__ == "__main__":
    main()
