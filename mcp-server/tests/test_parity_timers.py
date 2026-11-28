#!/usr/bin/env python3
"""The Python port (timersquery.py) against the timers page's own script (site/compare-timers.js), as
test_parity_pools.py does for the pools kind.

site/compare-timers.js is run as it is, under gjs with the same stand-in for the page (page_harness.js), for
every board (and "every board" with every configuration), language and class filter, and an address with no
fragment. For each view the port must give the same address, header, rows with the same text in every cell, count
line, note and source line.

Two data files: the committed site/data/timers.json, and data written by site/timers_data.py from other records
in a temporary directory (VL_PARITY_TIMERS_RECORDS, default ~/vl-scratch/smoke-records: all six boards' smoke
runs, marked preview), skipped if that directory does not exist. Skipped if gjs is not installed.

    python3 -m unittest discover -s mcp-server/tests
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "site"))
import timersquery as tq   # noqa: E402

COMPARE_JS = os.path.join(ROOT, "site", "compare-timers.js")
HARNESS = os.path.join(HERE, "page_harness.js")
OTHER = os.environ.get("VL_PARITY_TIMERS_RECORDS", os.path.expanduser("~/vl-scratch/smoke-records"))


def fragments(T):
    out = ["#"]   # no fragment (the harness skips an empty line)
    boards = [b["name"] for b in T["boards"]] + [tq.ALL]
    for b in boards:
        for c in ([x["adapter"] for x in T["configs"]] if b == tq.ALL else [T["configs"][0]["adapter"]]):
            for lg in ["", "C", "Rust"]:
                for k in ["", "within", "outside", "ours"]:
                    out.append(tq.frag({"board": b, "config": c, "lang": lg, "class": k}))
    return out


def run_page(data_path, frags):
    with tempfile.TemporaryDirectory() as t:
        f = os.path.join(t, "frags.txt")
        open(f, "w").write("\n".join(frags) + "\n")
        p = subprocess.run(["gjs", HARNESS, COMPARE_JS, data_path, f], capture_output=True, text=True, check=True)
    lines = [json.loads(ln) for ln in p.stdout.splitlines() if ln.strip()]
    return [ln for ln in lines if "ascii_order" not in ln]


@unittest.skipUnless(shutil.which("gjs"), "gjs is not installed")
class Parity(unittest.TestCase):
    def compare(self, data_path):
        T, _ = tq.load(data_path)
        frags = fragments(T)
        views = run_page(data_path, frags)
        self.assertEqual(len(views), len(frags))
        n = 0
        for fr, js in zip(frags, views):
            st = tq.state_of(T, fr)
            py = tq.page_view(T, st)
            with self.subTest(fragment=fr):
                self.assertEqual(js["written"], py["written"])
                self.assertEqual(js["header"], py["header"])
                self.assertEqual(js["rows"], py["rows"])
                self.assertEqual(js["count"], py["count"])
                self.assertEqual(js["note"], py["note"])
                self.assertEqual(js["src"], py["src"])
            n += len(py["rows"])
        return len(frags), n

    def test_committed(self):
        v, r = self.compare(tq.default_data_path())
        print(f"committed data: {v} views, {r} rows the same")

    @unittest.skipUnless(os.path.isdir(OTHER), "no other records to make data from")
    def test_other_records(self):
        import timers_data
        with tempfile.TemporaryDirectory() as t:
            p = os.path.join(t, "timers.json")
            open(p, "w").write(timers_data.text(OTHER))
            v, r = self.compare(p)
        print(f"data from {OTHER}: {v} views, {r} rows the same")


if __name__ == "__main__":
    unittest.main()
