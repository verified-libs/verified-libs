#!/usr/bin/env python3
"""The Python port (timersquery.py) against the timers page's own script (site/compare-timers.js), as
test_parity_pools.py does for the pools kind.

site/compare-timers.js is run as it is, under gjs with the same stand-in for the page (page_harness.js), for
every board (and "every board" with every configuration), language and class filter, and an address with no
fragment; in the one-context view every operation and cache; with weights each weight alone at every N and cache,
mixes with filters, weights outside the scored view, addresses written by hand, and views drawn with a fixed seed.
For each view the port must give the same address, header, rows in the same order with the same text in every cell
(the score and its marks included), count line, note and source line.

Two data files: the committed site/data/timers.json, and data written by site/timers_data.py from other records
in a temporary directory (VL_PARITY_TIMERS_RECORDS, default ~/vl-scratch/smoke-records: all six boards' smoke
runs, marked preview), skipped if that directory does not exist. And the committed records with the bytes of
record-shaped sizes files outside the tree (VL_PARITY_TIMERS_SIZES, default ~/vl-scratch/timers-sizes-preview:
the host build's, marked preview), skipped if that directory does not exist; and with those and the cycle records
of a directory outside the tree too (VL_PARITY_TIMERS_CYCLES, default ~/vl-scratch/timers-cost-a/records-preview),
skipped if it does not exist. Every view also in the one-context view (every operation, both caches). Skipped if gjs is not installed.

    python3 -m unittest discover -s mcp-server/tests
"""
import json
import os
import random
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
import vlquery   # noqa: E402  (split_source: the source line as the page lists it)

COMPARE_JS = os.path.join(ROOT, "site", "compare-timers.js")
HARNESS = os.path.join(HERE, "page_harness.js")
OTHER = os.environ.get("VL_PARITY_TIMERS_RECORDS", os.path.expanduser("~/vl-scratch/smoke-records"))
SIZES = os.environ.get("VL_PARITY_TIMERS_SIZES", os.path.expanduser("~/vl-scratch/timers-sizes-preview"))
CYCLES = os.environ.get("VL_PARITY_TIMERS_CYCLES", os.path.expanduser("~/vl-scratch/timers-cost-a/records-preview"))


def fragments(T, seed=20261129, random_views=600):
    ids = tq.weight_ids(T)

    def f(**kw):
        st = {"lang": "", "class": "", "view": "", "op": T["ops"][0]["op"] if T.get("ops") else "", "cache": "on",
              "n": str(T["ns"][0]) if T.get("ns") else "1", "w": {m: 0 for m in ids}}
        w = kw.pop("w", None)
        st.update(kw)
        if w:
            st["w"] = dict(zip(ids, w + [0] * (len(ids) - len(w))))
        return tq.frag(st)

    out = ["#"]   # no fragment (the harness skips an empty line)
    boards = [b["name"] for b in T["boards"]] + [tq.ALL]
    for b in boards:
        for c in ([x["adapter"] for x in T["configs"]] if b == tq.ALL else [T["configs"][0]["adapter"]]):
            for lg in ["", "C", "Rust"]:
                for k in ["", "within", "outside", "ours"]:
                    out.append(f(board=b, config=c, lang=lg, **{"class": k}))
    # the one-context view: every operation, both caches, every board and "every board" with every configuration,
    # and one language and class filter each
    for b in boards:
        for c in ([x["adapter"] for x in T["configs"]] if b == tq.ALL else [T["configs"][0]["adapter"]]):
            for o in [x["op"] for x in T.get("ops") or []]:
                for cache in ["on", "off"]:
                    out.append(f(board=b, config=c, view="op", op=o, cache=cache))
            for n in [str(x) for x in T.get("ns") or []]:
                for cache in ["on", "off"]:
                    out.append(f(board=b, config=c, view="cost", n=n, cache=cache))
            out.append(f(board=b, config=c, lang="Rust", view="op", op="start_middle", cache="off", **{"class": "ours"}))
            out.append(f(board=b, config=c, lang="Rust", view="cost", n="10", cache="off", **{"class": "ours"}))
    out += ["#view=cost&op=nothing-of-that-name&cache=neither", "#view=op&op=stop_last&n=10", "#view=nosuch&w=5",
            "#view=op&w=5,5,5,5,5"]
    # the weights: each weight alone at every N and cache on every board, a few mixes, filters with weights, the
    # weights outside the scored view (the sweep, every board), and addresses a reader could write by hand
    c0 = T["configs"][0]["adapter"] if T["configs"] else ""
    for b in boards[:-1]:
        for i in range(len(ids)):
            for n in [str(x) for x in T.get("ns") or []]:
                for cache in ["on", "off"]:
                    w = [0] * len(ids)
                    w[i] = 7
                    out.append(f(board=b, config=c0, view="cost", cache=cache, n=n, w=w))
        for w in ([10, 10, 10], [1, 0, 0, 5], [0, 0, 3, 3, 3], [2] * len(ids), [0, 4, 0, 0, 9], [0, 0, 0, 0, 6]):
            out.append(f(board=b, config=c0, view="cost", n="100", w=w))
            out.append(f(board=b, config=c0, view="cost", lang="Rust", cache="off", w=w))
            out.append(f(board=b, config=c0, view="cost", w=w, **{"class": "within"}))
            out.append(f(board=b, config=c0, view="cost", w=w, **{"class": "ours"}))
            out.append(f(board=b, config=c0, w=w))
    for c in [x["adapter"] for x in T["configs"]][:3]:
        out.append(f(board=tq.ALL, config=c, view="cost", w=[5, 5]))
        out.append(f(board=tq.ALL, config=c, w=[0, 0, 1]))
    b0 = tq._enc(boards[0]) if len(boards) > 1 else ""
    out += [f"#board={b0}&view=cost&w=12,-3,x", f"#board={b0}&view=cost&w=%203,4.5,+2", f"#board={b0}&view=cost&w=3",
            f"#board={b0}&view=cost&w=" + ",".join(["1"] * (len(ids) + 4)), f"#board={b0}&view=cost&w=0,0,0",
            f"#board={b0}&view=cost&n=7&w=0,0,0,5", f"#board={b0}&view=cost&n=&w=0,0,0,5", "#w=5", "#view=cost&w=1",
            f"#board={b0}&view=cost&w=,,,,4", f"#board={b0}&view=cost&w=1,0,0,5,0,0,0,0,0,0,0,0,0",
            f"#board={b0}&view=cost&w=1,2,3,4,5,6"]
    # the rest drawn with a fixed seed
    rnd = random.Random(seed)
    ops = [x["op"] for x in T.get("ops") or []]
    for _ in range(random_views if len(boards) > 1 else 0):
        w = [rnd.choice([0, 0, 0, 1, 3, 10]) for _ in ids]
        out.append(f(board=rnd.choice(boards), config=rnd.choice([x["adapter"] for x in T["configs"]]),
                     lang=rnd.choice(["", "", "C", "Rust"]), view=rnd.choice(["", "cost", "cost", "op"]),
                     op=rnd.choice(ops) if ops else "", cache=rnd.choice(["on", "off"]),
                     n=rnd.choice([str(x) for x in T.get("ns") or ["1"]]), w=w,
                     **{"class": rnd.choice(["", "", "within", "outside", "ours"])}))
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
                self.assertEqual(js["src"], "".join(vlquery.split_source(py["src"])))   # a list of items on the page
                self.assertEqual(js["note_more"], py["note_more"])
                # the first render from the address hides what a change would: the configuration choice unless
                # every board, the operation unless its view
                self.assertEqual(js["hidden"], sorted((["tm-config-l"] if st["board"] != tq.ALL else [])
                                                      + (["tm-op-l"] if st.get("view") != "op" else [])
                                                      + (["cmp-note-more-p"] if not py["note_more"] else [])))
            n += len(py["rows"])
        return len(frags), n

    def test_hidden_is_hidden(self):
        """the hidden attribute must win over the display of the form's rows (site/style.css)"""
        css = open(os.path.join(ROOT, "site", "style.css")).read()
        self.assertIn("[hidden]{display:none!important}", css)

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

    @unittest.skipUnless(os.path.isdir(SIZES), "no sizes files to make data from")
    def test_with_sizes(self):
        import timers_data
        with tempfile.TemporaryDirectory() as t:
            p = os.path.join(t, "timers.json")
            open(p, "w").write(timers_data.text(None, SIZES))
            T, _ = tq.load(p)
            self.assertTrue(T["sizes"], "the sizes files give bytes")
            v, r = self.compare(p)
        print(f"data with the bytes of {SIZES}: {v} views, {r} rows the same")

    @unittest.skipUnless(os.path.isdir(SIZES) and os.path.isdir(CYCLES), "no sizes and cycle records to make data from")
    def test_with_cycles(self):
        import timers_data
        with tempfile.TemporaryDirectory() as t:
            p = os.path.join(t, "timers.json")
            open(p, "w").write(timers_data.text(None, SIZES, CYCLES))
            T, _ = tq.load(p)
            self.assertTrue(T["cycles"], "the cycle records give cycles")
            v, r = self.compare(p)
        print(f"data with the bytes of {SIZES} and the cycles of {CYCLES}: {v} views, {r} rows the same")


if __name__ == "__main__":
    unittest.main()
