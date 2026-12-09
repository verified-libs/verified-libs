#!/usr/bin/env python3
"""A test that a campaign's summary counts every record of its runs.tsv (tools-v1.4.1, the reviewer: the Nordic records,
*-rb-nordic-stress-*, were not matched by summarize.analyse and their runs counted as unfinished without a word):
  - a campaign with an ISR record and a Nordic record: both read, both runs valid;
  - runs.tsv naming its records by another path (a campaign copied elsewhere): read by their names in the directory;
  - a record of runs.tsv that is in the directory under a name no pattern reads: the summary refuses (exit).
Made-up records in a scratch directory; no board, no build. Usage: python3 -I test_summary_records.py  (exit 0: ok)"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import summarize   # noqa: E402

CTRL = summarize.CONTROL
fails = 0


def check(name, ok):
    global fails
    print(("ok   " if ok else "FAIL ") + name)
    fails += not ok


def rec(lib):
    d = {"errors": 0, "transferred": 100, "irqs": 10, "full_events": 1, "empty_events": 1}
    c = dict(d, errors=5)
    return {"mode": "single bytes", "libs": [{"name": lib, "isr_to_main": dict(d), "main_to_isr": dict(d)},
                                             {"name": CTRL, "isr_to_main": dict(c), "main_to_isr": dict(c)}]}


def campaign(d, names, prefix=""):
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "runs.tsv"), "w") as fh:
        fh.write("run\tstart_utc\tmode\tprescaler\tcache\tcode\ttransfers\tmain_seed\tisr_seed\texit\trecord\n")
        for i, n in enumerate(names):
            json.dump(rec("lib x (C)"), open(os.path.join(d, n), "w"))
            fh.write(f"{i}\t2026-12-09T00:00:0{i}Z\tsingle\t0\t1\tflash\t100\t0x1u\t0x2u\t0\t{prefix or d}/{n}\n")


with tempfile.TemporaryDirectory() as t:
    a = os.path.join(t, "a")
    campaign(a, ["nrf5340-rb-stress-single-20990101T000000Z.json", "nrf5340-rb-nordic-stress-single-20990101T000001Z.json"])
    runs, records, valid, invalid, unf, agg = summarize.analyse(a)
    check("an ISR record and a Nordic record: both read, both valid", len(records) == 2 and len(valid) == 2 and not unf)
    b = os.path.join(t, "b")
    campaign(b, ["nrf5340-rb-stress-single-20990101T000000Z.json"], prefix="/home/elsewhere/lab-runs/x")
    runs, records, valid, invalid, unf, agg = summarize.analyse(b)
    check("runs.tsv naming another path: read by the name in the directory", len(valid) == 1 and not unf)
    c = os.path.join(t, "c")
    campaign(c, ["nrf5340-rb-stress-single-20990101T000000Z.json", "nrf5340-rb-other-test-single-20990101T000001Z.json"])
    r = subprocess.run([sys.executable, "-I", "-c", f"import sys; sys.path.insert(0, {HERE!r}); import summarize; "
                        f"summarize.analyse({c!r})"], capture_output=True, text=True)
    check("a record of runs.tsv that no pattern reads: the summary refuses",
          r.returncode != 0 and "is not read as a stress record" in r.stderr)
print("test_summary_records: " + ("every case as expected" if not fails else f"{fails} FAILED"))
sys.exit(1 if fails else 0)
