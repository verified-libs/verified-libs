#!/usr/bin/env python3
"""test_record_form.py: record form 2 of decode.py (tools-v1.4.2, the reviewer's ruling (b), 2026-12-09) on a stored
dump (test-data/record-form/mp-words.txt: a one-library MPSC run of 2026-12-09 with the control, built with
-DSEQ_CHECK=1, numbers only) with made-up metadata: form 2 names the control by the tools' own name and pins only the
record's libraries (../nrf5340-rb-stress/libpins.py); form 1 (--record-form 1) gives the control its earlier name and keeps every
pin; every count is the same in both forms.
Usage: python3 test_record_form.py   exit 0: as expected"""
import json, os, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import decode
fails = 0


def check(name, cond):
    global fails
    print(("ok   " if cond else "FAIL ") + name)
    fails += not cond


def run(form):
    meta = {"build_flags": "-DCOVERAGE=1 -DSEQ_CHECK=1", "per_lib": {"own": True, "bundle_libs": [7, 9, 10]},
            "libs_pinned": ["freertos-kernel 0001", "lwrb 0002", "made-up-other 0003"]}
    with tempfile.TemporaryDirectory() as t:
        json.dump(meta, open(f"{t}/m.json", "w"))
        a = ["python3", os.path.join(H, "decode.py"), os.path.join(H, "test-data/record-form/mp-words.txt"),
             f"{t}/m.json", f"{t}/r.json"] + (["--record-form", "1"] if form == 1 else [])
        subprocess.run(a, capture_output=True, text=True)
        return json.load(open(f"{t}/r.json"))


r2, r1 = run(2), run(1)
c2 = [l["name"] for l in r2["libs"] if l["name"].startswith("control")]
c1 = [l["name"] for l in r1["libs"] if l["name"].startswith("control")]
check("form 2: the control by the tools' own name", c2 == ["control: an SPSC queue with two producers"])
check("form 1: the control by its earlier name (the table's)", len(c1) == 1 and c1[0] != c2[0]
      and c1[0] in decode.LIBS[1] and decode.control_form2(c1[0]) == c2[0])
check("form 2: only the record's libraries' pins", r2["libs_pinned"] == ["freertos-kernel 0001"] and r2["record_form"] == 2)
check("form 1: every pin", r1["libs_pinned"] == ["freertos-kernel 0001", "lwrb 0002", "made-up-other 0003"]
      and "record_form" not in r1)
strip = lambda l: {k: v for k, v in l.items() if k != "name"}
check("every count the same in both forms", [strip(l) for l in r2["libs"]] == [strip(l) for l in r1["libs"]]
      and r2["order_check"] == r1["order_check"])
print(f"{fails} cases not as expected")
sys.exit(1 if fails else 0)
