#!/usr/bin/env python3
"""The Python port (poolsquery.py) against the pools page's own script
(site/compare-pools.js), as test_parity_crc.py does for the CRC kind.

site/compare-pools.js is run as it is, under gjs with the same stand-in for
the page (page_harness.js), for every board, scenario, cache and sort, with
filters, weights and a chosen configuration, and views drawn with a fixed
seed. For each view the port must give the same header, the same rows in the
same order with the same text in every cell (the overlap marks included), the
same separators, count line, note, source line and address.

Two data files: the committed site/data/pools.json, and a copy of it in a
temporary directory with one library's results on one board taken out, so
that its use file's declaration there gives a row "not tested" (never written
into the tree). VL_PARITY_POOLS_DATA names another file instead of the
committed one.

Skipped if gjs is not installed.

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
import poolsquery as pq   # noqa: E402
import vlquery   # noqa: E402  (split_source: the source line as the page lists it)

# the page's script as site/build.py inlines it: site/compare-core.js, then site/compare-pools.js
COMPARE_JS = os.path.join(ROOT, "site", "compare-core.js") + ":" + os.path.join(ROOT, "site", "compare-pools.js")
def not_tested(tmp, P):
    """A copy of the data without the first library's results on the first board, in tmp; returns (path, the
    configuration's adapter, the board)."""
    c = next(c for c in P["configurations"] if c["role"] == "library")
    b = P["boards"][0]["id"]
    Q = dict(P, rows=[r for r in P["rows"] if not (r["board"] == b and r["adapter"] == c["adapter"])])
    out = os.path.join(tmp, "pools-not-tested.json")
    with open(out, "w") as fh:
        json.dump(Q, fh, ensure_ascii=False)
    return out, c["adapter"], b


def fragments(P, seed=20261126, random_views=1500):
    """The views to compare: the corner cases by hand, every plain view, the rest drawn."""
    boards = [b["id"] for b in P["boards"]]
    ads = [c["adapter"] for c in P["configurations"]]
    enc = pq._enc
    out = ["", "#", "#board=nosuchboard", "#scen=init", "#scen=nosuch", "#cache=maybe", "#sort=score", "#sort=-flash",
           "#sort=-", "#lang=Ada", "#kind=hardware", "#row=nosuch", "#row=%E0%A4%A", "#board=%",
           "#board=pico2&board=nucleo-h723zg", "#unknown=1&cache=off", "#w=12,-3,x", "#w=0,0,0", "#w=3", "#w=1,2,3,4,5",
           "#w=%203,4.5,+2", "#w=0,0,7&sort=name", "#w=5,5,5&sort=-ram", "#w=0,10,0&scen=empty", "#w=10,0,0&lang=Rust",
           "#kind=ours", "#kind=library&w=10,0,0", "#kind=ours&w=3,3,3&row=adapter_ref_primask",
           "#row=adapter_heapless&board=nucleo-g0b1re", "#board=sam-d20-xpro&row=adapter_heapless",
           "#scen=empty&row=adapter_etl&cache=off", "#board=nucleo-h723zg&cache=off&w=10,0,0"]
    weights = ["10,0,0", "0,10,0", "0,0,10", "5,5,0", "3,3,3", "10,10,1", "1,0,10"]
    for b in boards:
        for s in pq.SCENS:
            for cache in ("on", "off"):
                out.append(f"#board={b}&scen={s}&cache={cache}")
        base = f"#board={b}"
        out += [base + "&sort=" + d + k for k in pq.SORTS for d in ("", "-")]
        out += [base + "&cache=off&row=" + enc(a) for a in ads]
        out += [base + "&scen=pair_full&row=" + enc(a) for a in ads]
        out += [base + "&lang=" + enc(x) for x in pq.LANGS] + [base + "&kind=" + k for k in pq.KINDS]
        out += [base + "&kind=" + k + "&w=3,3,3" for k in pq.KINDS]
        for w in weights:
            out += [base + "&w=" + w, base + "&w=" + w + "&cache=off&scen=mixed", base + "&w=" + w + "&scen=empty",
                    base + "&w=" + w + "&row=" + enc(ads[len(w) % len(ads)]) if ads else base,
                    base + "&w=" + w + "&sort=-flash"]
    isr = ["documented"] + (["passed"] if pq.has_isr(P) else [])
    for f in isr:   # the filter on use from interrupts, alone and with the others
        out += ["#isr=" + f, "#isr=nosuch", "#isr=" + f + "&kind=library", "#isr=" + f + "&w=3,3,3",
                "#isr=" + f + "&sort=-flash", "#isr=" + f + "&row=adapter_etl"]
        out += [f"#board={b}&isr=" + f + x for b in boards for x in ("", "&cache=off", "&w=10,0,0", "&kind=ours")]
    rnd = random.Random(seed)
    for _ in range(random_views if boards else 50):
        parts = ["board=" + (rnd.choice(boards) if boards else "x")]
        for key, vals, p in (("scen", pq.SCENS, 0.7), ("cache", ["on", "off"], 0.5), ("lang", pq.LANGS, 0.2),
                             ("kind", pq.KINDS, 0.2), ("row", ads or ["adapter_etl"], 0.5),
                             ("sort", [d + k for k in pq.SORTS for d in ("", "-")], 0.3),
                             ("w", [",".join(str(rnd.choice([0, 0, 1, 3, 5, 10])) for _ in range(3)) for _ in range(4)], 0.6),
                             ("isr", isr, 0.3)):
            if rnd.random() < p:
                parts.append(key + "=" + enc(rnd.choice(vals)))
        rnd.shuffle(parts)
        out.append("#" + "&".join(parts))
    return out


def port_view(P, frag):
    st = pq.state_from_hash(P, frag)
    v = pq.page_view(P, st)
    v.update(hash=frag, written=pq.hash_of(st))
    return v


def page_views(data_path, frags):
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "fragments.txt")
        with open(path, "w") as fh:
            fh.write("\n".join(frags) + "\n")
        env = dict(os.environ, LC_ALL="C.UTF-8", LANG="C.UTF-8")
        p = subprocess.run(["gjs", os.path.join(HERE, "page_harness.js"), COMPARE_JS, data_path, path],
                           capture_output=True, text=True, timeout=600, env=env)
    if p.returncode != 0:
        raise RuntimeError("page_harness.js failed:\n" + p.stderr[-2000:])
    return [json.loads(line) for line in p.stdout.splitlines() if line.startswith("{")][1:]


class _Parity:
    data_path = None

    @classmethod
    def setUpClass(cls):
        cls.P, _ = pq.load(cls.data_path)
        cls.frags = fragments(cls.P)
        cls.page = page_views(cls.data_path, cls.frags)

    def compare_all(self):
        frags = [f for f in self.frags if f != ""]
        self.assertEqual(len(self.page), len(frags))
        stats = {"shown": set(), "marked": 0, "chosen": 0, "above": 0, "scored": 0, "na": 0, "nt": 0, "more": 0}
        for frag, page in zip(frags, self.page):
            port = port_view(self.P, frag)
            for key in ("written", "header", "seps", "count", "note"):
                self.assertEqual(port[key], page[key], f"{key} differs for {frag}")
            # the source line: a list of short items on the page (its fold "Where these numbers come from")
            self.assertEqual("".join(vlquery.split_source(port["src"])), page["src"], f"src differs for {frag}")
            self.assertEqual([r[0][0] for r in port["rows"]], [r[0][0] for r in page["rows"]], f"row order differs for {frag}")
            self.assertEqual(port["rows"], page["rows"], f"a cell differs for {frag}")
            stats["shown"].update(r[0][0] for r in port["rows"])
            stats["marked"] += sum(1 for r in port["rows"] for c in r if "overlaps" in c)
            stats["chosen"] += any("chosen" in r[0] for r in port["rows"])
            stats["above"] += sum(1 for r in port["rows"] for c in r if pq.ABOVE_TEXT in c)
            stats["scored"] += "Score (your weights)" in port["header"]
            stats["na"] += sum(1 for r in port["rows"] for c in r if c[:1] == ["not applicable"])
            stats["nt"] += sum(1 for r in port["rows"] if "supported, not tested" in r[0])
            stats["more"] += sum(1 for r in port["rows"] if "more" in r[0])
        return stats

    def test_address_round_trip(self):
        for page in self.page:
            st = pq.state_from_hash(self.P, page["written"])
            self.assertEqual(pq.hash_of(st), page["written"])
            self.assertEqual(st, pq.state_from_hash(self.P, page["hash"]), page["hash"])


@unittest.skipUnless(shutil.which("gjs"), "gjs is not installed: the website's script cannot be run here")
class ParityPoolsCommitted(_Parity, unittest.TestCase):
    """The committed data: every view with rows, marks, scores, the concurrency series' column and the filters."""
    data_path = os.environ.get("VL_PARITY_POOLS_DATA") or pq.default_data_path()

    def test_every_view_is_the_same(self):
        stats = self.compare_all()
        # the views together must have shown every configuration and the reference, and marked overlaps
        self.assertEqual(stats["shown"], {c["name"] for c in self.P["configurations"]} | {pq.BASE_NAME})
        self.assertGreater(stats["chosen"], 100)
        self.assertGreater(stats["marked"], 100)
        self.assertGreater(stats["scored"], 300)
        self.assertGreater(stats["above"], 100)
        self.assertGreater(stats["more"], 1000)
        if not os.environ.get("VL_PARITY_POOLS_DATA"):
            self.assertGreater(stats["na"], 50)

    def test_ours_and_documented(self):
        """Our row is labelled in every row it has and scored like any row; 'library' leaves it out and gives the
        scores of the data without it. What a library documents is in no score: the same views without it give the
        same order and scores, the filter on it apart."""
        P = self.P
        ours = {c["adapter"] for c in P["configurations"] if c["role"] == "ours"}
        self.assertEqual(ours, {"adapter_ref_primask"})
        P2 = dict(P, configurations=[c for c in P["configurations"] if c["adapter"] not in ours])
        P3 = dict(P, configurations=[dict(c, documented_interrupts=None, use=dict(c["use"], documented=None))
                                     for c in P["configurations"]])
        for frag in fragments(P, random_views=300):
            st = pq.state_from_hash(P, frag)
            _, rs = pq.shown(P, st)
            v = pq.page_view(P, st)
            for x, row in zip(rs, v["rows"]):
                self.assertEqual(pq.OURS_LABEL in row[0], x["c"]["adapter"] in ours, frag)
            self.assertEqual([t for _, t in v["seps"]], [pq.BASE_TEXT] if pq.baseline_of(P, st) else [], frag)
            _, c3 = pq.shown(P3, st)
            self.assertEqual([(x["c"]["adapter"], x.get("score")) for x in rs],
                             [(x["c"]["adapter"], x.get("score")) for x in c3], frag)
            if pq.weighted(st):
                _, a = pq.shown(P, dict(st, kind="library"))
                _, b = pq.shown(P2, dict(st, kind=""))
                self.assertEqual([(x["c"]["adapter"], x["score"]) for x in a], [(x["c"]["adapter"], x["score"]) for x in b],
                                 frag)
        # heapless is not on the two Cortex-M0+ boards (its use file gives why), and a chosen heapless row is dropped
        # (only when heapless is in the data)
        for b in ("nucleo-g0b1re", "sam-d20-xpro") if any(c["adapter"] == "adapter_heapless" for c in P["configurations"]) else ():
            st = pq.state_from_hash(P, f"#board={b}&row=adapter_heapless")
            self.assertEqual(st["row"], "")
            self.assertFalse(any(x["c"]["adapter"] == "adapter_heapless" for x in pq.shown(P, st)[0]))

    def test_rounded_marks_differ(self):
        """The score's marks are judged before rounding: judged on the shown text, the port must differ from the page
        somewhere (so the parity test would catch that change)."""
        raw = pq.score_overlap

        def rounded(a, b):
            t = lambda r: [float(pq.q.to_fixed(r[0], 1)), float(pq.q.to_fixed(r[1], 1))]   # noqa: E731
            return pq.overlap(t(a), t(b))
        differ = 0
        try:
            for frag in fragments(self.P):
                st = pq.state_from_hash(self.P, frag)
                if not pq.weighted(st):
                    continue
                want = pq.page_view(self.P, st)["rows"]
                pq.score_overlap = rounded
                got = pq.page_view(self.P, st)["rows"]
                pq.score_overlap = raw
                differ += want != got
        finally:
            pq.score_overlap = raw
        self.assertGreater(differ, 0)

    def test_isr_column_filters_and_no_score(self):
        P = self.P
        self.assertTrue(pq.has_isr(P))
        P0 = dict(P, rows=[{k: v for k, v in r.items() if k != "isr"} for r in P["rows"]])
        for frag in fragments(P, random_views=300):
            st = pq.state_from_hash(P, frag)
            v = pq.page_view(P, st)
            self.assertEqual(v["header"][-1:], pq.ISR_HEADERS, frag)
            _, rs = pq.shown(P, st)
            if st["isr"] == "passed":
                self.assertTrue(all(x["r"]["isr"]["passed"] for x in rs), frag)
                self.assertTrue(all(x["r"]["isr"]["class"] in ("within", "ours") for x in rs), frag)
            elif st["isr"] == "documented":
                self.assertTrue(all(pq.documents(x["c"]) for x in rs), frag)
            else:   # without a filter the series changes nothing of the order or the scores
                _, r0 = pq.shown(P0, st)
                self.assertEqual([(x["c"]["adapter"], x.get("score")) for x in rs],
                                 [(x["c"]["adapter"], x.get("score")) for x in r0], frag)
        # a library is tested only in the use its documentation covers: no result outside it
        self.assertEqual([r["adapter"] for r in P["rows"] if r.get("isr") and r["isr"]["class"] == "outside"], [])
        na = {c["adapter"] for c in P["configurations"] if c["role"] == "library" and not c["use"]["interrupts"]}
        self.assertTrue(na)
        self.assertEqual([r["adapter"] for r in P["rows"] if r["adapter"] in na and r.get("isr")], [])


@unittest.skipUnless(shutil.which("gjs"), "gjs is not installed: the website's script cannot be run here")
class ParityPoolsNotTested(_Parity, unittest.TestCase):
    """The committed data less one library's results on one board: its use file still declares the board, so the row
    is "not tested" there, on the page as in the port."""
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        P, _ = pq.load()
        cls.data_path, cls.adapter, cls.board = not_tested(cls._tmp.name, P)
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def test_every_view_is_the_same(self):
        stats = self.compare_all()
        self.assertGreater(stats["nt"], 10)
        st = pq.state_from_hash(self.P, "#board=" + self.board)
        v = pq.page_view(self.P, st)
        row = next(r for r in v["rows"] if "supported, not tested" in r[0])
        self.assertIn(["not tested"], row)


if __name__ == "__main__":
    unittest.main()
