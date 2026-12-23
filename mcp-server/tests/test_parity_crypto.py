#!/usr/bin/env python3
"""The Python port (cryptotools.py page_view) against the cryptographic primitives' page script
(site/compare-crypto.js), as test_parity_protobuf.py does: the script run as it is under gjs with the page's stand-in
(page_harness.js), for every job, board, cache and language, addresses written by hand and views drawn with a fixed
seed. For each view the port must give the same address, header, rows in the same order with the same text in every
cell, count, note and source line. On the committed site/data/crypto.json. Skipped if gjs is not installed.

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
import cryptotools as ct   # noqa: E402
import vlquery   # noqa: E402  (split_source: the source line as the page lists it)

COMPARE_JS = os.path.join(ROOT, "site", "compare-core.js") + ":" + os.path.join(ROOT, "site", "compare-crypto.js")
HARNESS = os.path.join(HERE, "page_harness.js")


def fragments(D, seed=20261221, random_views=200):
    none = [0] * len(D["weights"])

    def f(prim, board, cache, lang, lic="", build="", w=none):
        return ct.frag({"prim": prim, "board": board, "cache": cache, "lang": lang, "licence": lic, "build": build,
                        "w": {m["id"]: x for m, x in zip(D["weights"], w)}})

    prims, boards, ls = [p["id"] for p in D["primitives"]], D["boards"], [""] + ct.every_value(D, "lang")
    out = ["#", "#prim=nothing&board=nowhere&cache=x&lang=Go", "#board=", "#cache=off", "#lang=C"]
    for p in prims:
        for b in boards:
            for c in ("on", "off"):
                for lg in ls:
                    out.append(f(p, b, c, lg))
                for k in range(len(none)):
                    out.append(f(p, b, c, "", w=[5 if i == k else 0 for i in range(len(none))]))
                out += [f(p, b, c, "", lic=x) for x in ct.every_value(D, "licence")] + [f(p, b, c, "", build=x) for x in ct.every_value(D, "build")]
    rnd = random.Random(seed)
    for _ in range(random_views):
        out.append(f(rnd.choice(prims + ["x"]), rnd.choice(boards + ["x"]), rnd.choice(["on", "off", "x"]),
                     rnd.choice(ls + ["x"]), rnd.choice(["", "", "x"] + ct.every_value(D, "licence")),
                     rnd.choice(["", "", "x"] + ct.every_value(D, "build")), [rnd.choice([0, 0, 1, 5, 10]) for _ in none]))
    out += ["#w=1,2", "#w=99,-3,x,4,5,6", "#w="]
    return out


def joined(r):
    return [["".join(c) for c in row] for row in r["rows"]]


class Parity(unittest.TestCase):
    def check(self, path):
        D, _ = ct.crypto_data(path)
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
            v = ct.page_view(D, ct.state(D, fr))
            self.assertEqual(v["written"], p["written"], fr)
            self.assertEqual(v["header"], p["header"], fr)
            self.assertEqual(v["rows"], joined(p), fr)
            for k in ("count", "note"):
                self.assertEqual(v[k], p[k], (fr, k))
            self.assertEqual("".join(vlquery.split_source(v["src"])), p["src"], (fr, "src"))

    @unittest.skipUnless(shutil.which("gjs"), "gjs is not installed")
    def test_committed_data(self):
        self.check(os.path.join(ROOT, "site", "data", "crypto.json"))

    @unittest.skipUnless(shutil.which("gjs"), "gjs is not installed")
    def test_a_row_without_results(self):
        """a declared configuration without a result and one without a stack figure, made here (never in the tree): under
        every filter it belongs to; with weights without a score and last"""
        D = json.loads(json.dumps(ct.crypto_data()[0]))
        for b in D["boards"]:
            rs = [r for r in D["rows"] if r["board"] == b]
            rs[1].update(kat=None, cycles=None, flash_bytes=None, ram_bytes=None, ctx_bytes=None, record=None,
                         not_tested=["kat", "cycles", "size"])
            rs[1].pop("cpb"), rs[1].pop("stack_bytes"), rs[2].pop("stack_bytes")
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as t:
            json.dump(D, t)
        try:
            self.check(t.name)
            v = ct.page_view(D, ct.state(D, "#w=5"))
            self.assertEqual((v["rows"][-1][1], v["rows"][-1][3]), ("–", ct.NOT_TESTED))
        finally:
            os.unlink(t.name)
            ct._D.clear()


if __name__ == "__main__":
    unittest.main()
