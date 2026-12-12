#!/usr/bin/env python3
"""The Python port (protobufquery.py) against the Protocol Buffers page's own script (site/compare-protobuf.js), as
test_parity_timers.py does for the timers kind: the script run as it is under gjs with the page's stand-in
(page_harness.js), for every board, message, cache and language, each weight alone, mixes, addresses written by hand
and views drawn with a fixed seed. For each view the port must give the same address, header, rows in the same order
with the same text in every cell (the score and its marks included), count, note and source line. On the committed
site/data/protobuf.json, and on data written with the held configurations kept (VL_PROTOBUF_SHOW_HELD=1) in a
temporary file. Skipped if gjs is not installed.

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
import protobufquery as pq   # noqa: E402
import vlquery   # noqa: E402  (split_source: the source line as the page lists it)

COMPARE_JS = os.path.join(ROOT, "site", "compare-protobuf.js")
HARNESS = os.path.join(HERE, "page_harness.js")


def fragments(D, seed=20261130, random_views=400):
    ids = pq.weight_ids()

    def f(board, msg, cache="on", lang="", w=None):
        s = {"board": board, "msg": msg, "cache": cache, "lang": lang, "w": dict.fromkeys(ids, 0)}
        if w:
            s["w"] = dict(zip(ids, w + [0] * (len(ids) - len(w))))
        return pq.frag(s)

    out = ["#", "#board=nowhere&msg=none&cache=x&lang=Go", "#w=1,2,3,4,5,6", "#w=a,-3,11,2.5, 4", "#w=,,7"]
    boards, msgs = [b["name"] for b in D["boards"]], [m["id"] for m in D["msgs"]]
    for b in boards:
        for m in msgs:
            for c in ("on", "off"):
                for lg in ["", "C", "C++", "Rust"]:
                    out.append(f(b, m, c, lg))
            for i in range(len(ids)):
                w = [0] * len(ids)
                w[i] = 5
                out.append(f(b, m, "on", "", w))
    rnd = random.Random(seed)
    for _ in range(random_views):
        out.append(f(rnd.choice(boards), rnd.choice(msgs), rnd.choice(["on", "off"]), rnd.choice(["", "C", "C++", "Rust"]),
                     [rnd.choice([0, 0, 1, 3, 7, 10]) for _ in ids]))
    return out


def joined(r):
    return [["".join(c) for c in row] for row in r["rows"]]


class Parity(unittest.TestCase):
    def check(self, path):
        D, _ = pq.load(path)
        frs = fragments(D)
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as t:
            t.write("\n".join(frs) + "\n")
        try:
            out = subprocess.run(["gjs", HARNESS, COMPARE_JS, path, t.name], capture_output=True, text=True,
                                 check=True).stdout.splitlines()
        finally:
            os.unlink(t.name)
        page = [json.loads(x) for x in out[1:]]
        self.assertEqual(len(page), len(frs))
        for fr, p in zip(frs, page):
            v = pq.page_view(D, pq.state(D, fr))
            self.assertEqual(v["written"], p["written"], fr)
            self.assertEqual(v["header"], p["header"], fr)
            self.assertEqual(v["rows"], joined(p), fr)
            for k in ("count", "note", "note_more"):
                self.assertEqual(v[k], p[k], (fr, k))
            self.assertEqual("".join(vlquery.split_source(v["src"])), p["src"], (fr, "src"))   # a list of items on the page

    @unittest.skipUnless(shutil.which("gjs"), "gjs is not installed")
    def test_committed_data(self):
        self.check(os.path.join(ROOT, "site", "data", "protobuf.json"))

    @unittest.skipUnless(shutil.which("gjs"), "gjs is not installed")
    def test_held_kept(self):
        env = dict(os.environ, VL_PROTOBUF_SHOW_HELD="1")
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as t:
            t.write(subprocess.run([sys.executable, "-I", os.path.join(ROOT, "site", "protobuf_data.py")], env=env,
                                   capture_output=True, text=True, check=True).stdout)
        try:
            self.check(t.name)
        finally:
            os.unlink(t.name)


if __name__ == "__main__":
    unittest.main()
