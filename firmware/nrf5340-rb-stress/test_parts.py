#!/usr/bin/env python3
"""A test of the campaign in parts (2026-12-01, the reviewer's ruling; the SAM D20's flash holds a third of the
libraries' images at a time): an old whole campaign is split, in a scratch directory, into three parts as a campaign
in parts records them (each part's records with the other parts' libraries "not_run", "partial" and its "part"), and

  - summarize.analyse over the parts, added up, gives every library's numbers of the whole campaign (runs, bytes,
    interrupts, errors, starved, did not finish, full/empty);
  - summarize.join_parts finds 3 parts; reference.make over the parts gives every mode's libraries as over the whole,
    and every mode's runs;
  - join_parts refuses: a part missing, a library run in two parts, two commits, a part twice, parts beside a whole
    campaign.

Usage: python3 -I test_parts.py [CAMPAIGN_DIR]   (default: the SAM D20's campaign of 2026-11-22 under ~/lab-runs)
Exit 0: as expected.
"""
import copy
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import reference  # noqa: E402
import summarize  # noqa: E402
from decode import LIBS  # noqa: E402

SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/lab-runs/overnight-20261122T001440Z-sam-d20-xpro")
CTRL = summarize.CONTROL
fails = 0


def check(name, cond):
    global fails
    print(("ok   " if cond else "FAIL ") + name)
    fails += not cond


def split(src, out, parts, edit=None):
    """Copies of src's runs.tsv and records, one directory per part; part k keeps the libraries of parts[k] run."""
    dirs = []
    for k, libs in enumerate(parts, 1):
        d = os.path.join(out, f"part{k}")
        os.makedirs(d)
        # runs.tsv names each record by its path: now the copy's
        with open(os.path.join(src, "runs.tsv")) as fi, open(os.path.join(d, "runs.tsv"), "w") as fo:
            for line in fi:
                fo.write(line.replace(os.path.join(os.path.abspath(src), ""), os.path.join(d, "")))
        for f in glob.glob(os.path.join(src, "*-rb-stress-*.json")):
            rec = json.load(open(f))
            for lib in rec["libs"]:
                if lib["name"] != CTRL and lib["name"] not in libs:
                    lib["not_run"] = True
            rec["not_run"] = [lib["name"] for lib in rec["libs"] if lib.get("not_run")]
            rec["partial"] = True
            rec["part"] = f"{k}/{len(parts)}"
            if edit:
                edit(k, rec)
            json.dump(rec, open(os.path.join(d, os.path.basename(f)), "w"))
        dirs.append(d)
    return dirs


def refused(dirs):
    r = subprocess.run([sys.executable, "-I", "-c",
                        f"import sys; sys.path.insert(0, {HERE!r}); import summarize; summarize.join_parts({dirs!r})"],
                       capture_output=True, text=True)
    return r.returncode != 0, (r.stderr.strip().splitlines() or [""])[-1]


def main():
    if not os.path.isfile(os.path.join(SRC, "runs.tsv")):
        sys.exit(f"{SRC}: no campaign (runs.tsv) here")
    real = [n for n in LIBS if n != CTRL and n not in summarize.MUTANTS]
    thirds = [set(real[i::3]) for i in range(3)]   # every third library: each part a mix of the rotation's libraries
    _, _, valid_w, _, _, agg_w = summarize.analyse(SRC)
    with tempfile.TemporaryDirectory(dir=os.path.expanduser("~/vl-scratch")) as t:
        dirs = split(SRC, os.path.join(t, "ok"), thirds)
        total = {}
        for d in dirs:
            for key, a in summarize.analyse(d)[5].items():
                s = total.setdefault(key, {"runs": 0, "bytes": 0, "irqs": 0, "errors": 0, "starved": 0, "dnf": 0,
                                           "full": {x: 0 for x in summarize.DIRS},
                                           "empty": {x: 0 for x in summarize.DIRS}})
                for f in ("runs", "bytes", "irqs", "errors", "starved", "dnf"):
                    s[f] += a[f]
                for f in ("full", "empty"):
                    for x in summarize.DIRS:
                        s[f][x] += a[f][x]
        whole = {k: {f: (v[f] if not isinstance(v[f], dict) else dict(v[f]))
                     for f in ("runs", "bytes", "irqs", "errors", "starved", "dnf", "full", "empty")}
                 for k, v in agg_w.items()}
        check(f"analyse: {len(whole)} library keys over {len(valid_w)} valid runs, the parts added up give each the "
              "whole campaign's numbers", total == whole)
        check("join_parts: 3 parts", summarize.join_parts(dirs) == 3)
        rw, rp = os.path.join(t, "whole.json"), os.path.join(t, "parts.json")
        reference.make([SRC], rw)
        reference.make(dirs, rp)
        w, p = json.load(open(rw)), json.load(open(rp))
        check("reference.make: every mode's libraries as over the whole",
              all(w["modes"][m]["libs"] == p["modes"][m]["libs"] for m in w["modes"]) and w["modes"].keys() == p["modes"].keys())
        check("reference.make: every mode's runs as over the whole",
              all(w["modes"][m]["runs"] == p["modes"][m]["runs"] for m in w["modes"]))
        check("reference.make: the parts named", p.get("parts") == 3)
        # refusals
        bad, why = refused(dirs[:2])
        check(f"refused: a part missing ({why})", bad and "not all of" in why)
        two = [set(s) for s in thirds]
        # a library of part 1 that moved bytes in the source campaign, the first in name order (not next(iter(...)):
        # a set's order follows the string hash seed, and a library that did not run there shows nothing to refuse)
        two[1].add(min(n for n in two[0] if agg_w.get(n, {}).get("bytes", 0) > 0))
        bad, why = refused(split(SRC, os.path.join(t, "two"), two))
        check(f"refused: a library in two parts ({why})", bad and "ran in part" in why)
        bad, why = refused(split(SRC, os.path.join(t, "commit"), thirds,
                                 edit=lambda k, r: r.update(source_commit="0" * 12) if k == 2 else None))
        check(f"refused: two commits ({why})", bad and "more than one commit" in why)
        d3 = split(SRC, os.path.join(t, "twice"), thirds)
        bad, why = refused(d3 + [d3[0]])
        check(f"refused: a part twice ({why})", bad and "twice" in why)
        bad, why = refused(dirs + [SRC])
        check(f"refused: parts beside a whole campaign ({why})", bad and "whole campaigns" in why)
    print(f"{fails} cases not as expected")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
