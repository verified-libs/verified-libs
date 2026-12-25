#!/usr/bin/env python3
"""The Python port (cryptotools.py page_view) against the cryptographic primitives' page script
(site/compare-crypto.js), as test_parity_protobuf.py does: the script run as it is under gjs with the page's stand-in
(page_harness.js), for every job, board, cache and language, addresses written by hand and views drawn with a fixed
seed. For each view the port must give the same address, header, rows in the same order with the same text in every
cell, count, note and source line. On the committed site/data/crypto.json, and on copies of it made
here (never in the tree): with rows without results, and with a second job that has a table per direction. Skipped if gjs is not installed.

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


def with_directions(D):
    """a copy of the data with a made-up job of two directions: each SHA-256 configuration again, in turn with and without
    a key setup, with every value of what a row says in words, one without a result"""
    D = json.loads(json.dumps(D))
    lens = ["0", "64", "1024", "4096"]
    tabs = [{"id": d, "name": d.capitalize(), "cpb": "cpb_" + d, "ops": [["setup", "key setup"]] + [[f"{d}:{n}", n + " B"] for n in lens]
             + ([["stream:4096/64", "4096 B in 64-byte pieces"]] if d == "seal" else []),
             "weights": [{"id": "short", "name": "64 B", "of": ["cycles", d + ":64"]}, {"id": "cpb", "name": "per byte", "of": ["cpb_" + d]}]
             + ([{"id": "pieces", "name": "pieces", "of": ["cycles", "stream:4096/64"]}] if d == "seal" else [])
             + [m for m in D["weights"] if m["id"] in ("flash", "stack")]} for d in ("seal", "open")]
    have = {f["key"] for f in D["filters"]}
    D["filters"] += [{"key": k, "name": n} for k, n in (("tag", "Tag compared by"), ("stream", "Streamed form")) if k not in have]
    D["primitives"].append({"id": "made-up", "name": "Made-up", "tables": tabs})
    new, of = {}, {}
    for i, c in enumerate([c for c in D["configs"] if c["primitive"] == D["primitives"][0]["id"]]):
        n = dict(c, id="m_" + c["id"], name="M " + c["name"], primitive="made-up", key_setup=i % 2 == 0,
                 tag_check=["library", "library-call", "adapter"][i % 3], after_refusal=["zeroed", "not stated"][i % 2])
        if i == 2:
            n["build_note"] = {"text": "taken by a made-up layer", "where": "src/y.c:7"}
        if i == 5:
            n["build_note"] = {"text": "not measured on some boards for a made-up reason", "where": "https://example.org/x?id=1"}
        if i == 1 and n["host_kat"]:
            n["host_kat"] = dict(n["host_kat"], not_defined_by_c=[{"what": "does a made-up thing", "file": "src/x.h", "lines": [5, 6], "compiler": "GCC documents it"},
                                                                {"what": "does another", "file": "src/x.h", "lines": [7]},
                                                                {"what": "does a made-up thing", "file": "src/y.c", "lines": [8], "compiler": "GCC documents it"}])
        n["filters"] = dict(c["filters"], tag=[["the library", "our adapter"][i % 2]] if i != 5 else [], stream=["yes" if i % 3 else "no"])
        new[c["id"]], of[c["id"]] = n, i
    D["configs"] += new.values()
    for r in [r for r in D["rows"] if r["config"] in new]:
        i = of[r["config"]]
        m = dict(r, config="m_" + r["config"], timed_buffers=["in-place", "separate"][i % 2])
        m["kat"] = dict(r["kat"], refused_output=["zeroed", "plaintext"][i % 2]) if r["kat"] else None
        m["cycles"] = {c: {**{f"{d}:{n}": v[f"one:{n}"] for d in ("seal", "open") for n in lens},
                           **({"setup": v["one:0"]} if i % 2 == 0 else {}), **({"stream:4096/64": v["stream:4096/64"]} if i % 3 else {})}
                       for c, v in (r["cycles"] or {}).items()}
        cpb = m.pop("cpb", None)
        m.update(cpb_seal=cpb, cpb_open=cpb, **({"stream_bytes": 200 + i} if i % 3 else {}))
        if i == 5:
            m.update(kat=None, cycles=None, cpb_seal=None, cpb_open=None, record=None, not_tested=["kat", "cycles", "size"])
            if D["boards"].index(r["board"]) % 2:
                m["not_measured"] = True
        D["rows"].append(m)
    return D


def fragments(D, seed=20261221, random_views=200):
    none = [0] * len(D["weights"])

    def f(prim, board, cache, lang, lic="", build="", w=none, dir_=None, **more):
        return ct.frag({**more, "dir": dir_, "prim": prim, "board": board, "cache": cache, "lang": lang, "licence": lic, "build": build,
                        "w": {m["id"]: x for m, x in zip(D["weights"], w)}})

    prims, boards, ls = [p["id"] for p in D["primitives"]], D["boards"], [""] + ct.every_value(D, "lang")
    out = ["#", "#prim=nothing&board=nowhere&cache=x&lang=Go", "#board=", "#cache=off", "#lang=C"]
    for p in prims:
        for b in boards:
            for c in ("on", "off"):
                for lg in ls:
                    out.append(f(p, b, c, lg))
                for t in ct.tables(D, p):
                    out += [f(p, b, c, "", dir_=t["id"]), f(p, b, c, "", dir_=t["id"], w=[1, 2, 3, 4, 5]), f(p, b, c, "", dir_=t["id"], tag="our adapter"),
                            f(p, b, c, "", dir_=t["id"], stream="no", w=[0, 0, 5, 0, 0]), f(p, b, c, "", dir_="x")]
                for k in range(len(none)):
                    out.append(f(p, b, c, "", w=[5 if i == k else 0 for i in range(len(none))]))
                out += [f(p, b, c, "", lic=x) for x in ct.every_value(D, "licence")] + [f(p, b, c, "", build=x) for x in ct.every_value(D, "build")]
                out += [f(p, b, c, "", dir_="open", tables=x) for x in ct.every_value(D, "tables")]
    rnd = random.Random(seed)
    for _ in range(random_views):
        out.append(f(rnd.choice(prims + ["x"]), rnd.choice(boards + ["x"]), rnd.choice(["on", "off", "x"]),
                     rnd.choice(ls + ["x"]), rnd.choice(["", "", "x"] + ct.every_value(D, "licence")),
                     rnd.choice(["", "", "x"] + ct.every_value(D, "build")), [rnd.choice([0, 0, 1, 5, 10]) for _ in none]))
    out += ["#w=1,2", "#w=99,-3,x,4,5,6", "#w="]
    return out


def joined(r):
    return [["".join(c) for c in row] for row in r["rows"]]


def with_every_aes_word(D):
    """a copy of the data in which the AES configurations say everything a row of theirs can: results on every board, each
    value of the column "AES tables", a library with 128-bit keys only, one with more than its build has, an operation that
    was not timed, no key setup, and an output documented as undefined"""
    D = json.loads(json.dumps(D))
    ops = [o for p in D["primitives"] if p["id"] == "aes-gcm" for t in p["tables"] for o, _ in t["ops"]]
    cs = [c for c in D["configs"] if c["primitive"] == "aes-gcm"]
    place = {c["id"]: i for i, c in enumerate(cs)}
    for i, c in enumerate(cs):
        c.update(key_lens=[[16], [16], [16, 24, 32], [16, 32]][i % 4], keys=["128 bits", "128 bits", "128, 192 and 256 bits", "128 and 256 bits"][i % 4],
                 key_setup=i % 5 != 2, tag_check="library", after_refusal=["undefined", "zeroed", "not stated"][i % 3])
        c.pop("keys_limited", None)
        if i % 4 == 1:
            c["keys_limited"] = True
        word = ["none", "in flash", "in RAM, made at the start", "in RAM, one set per context"][i % 4]
        c["aead"] = dict(c["aead"], tables={"text": word, "where": "src/x.c:1"})
        c["filters"] = dict(c["filters"], tables=[word], tag=["the library"], refused=["documented as undefined"], stream=["no"], inplace=[])
    for r in [r for r in D["rows"] if r["config"] in place]:
        i = place[r["config"]]
        for k in ("not_tested", "not_measured", "not_timed"):
            r.pop(k, None)
        r.update(kat={"sets": [{"name": "s", "source": "x", "vectors": 9, "passed": 9}], "pass": True, "refused_output": ["other", "zeroed", "plaintext"][i % 3]},
                 cycles={c: {o: [1000.0 + 7 * i, 1100.0 + 9 * i] for o in ops} for c in ("on", "off")}, timed_buffers="separate",
                 cpb_seal={"on": [9.1, 9.4 + i], "off": [9.2, 9.6]}, cpb_open={"on": [9.1, 9.4], "off": [9.2, 9.6 + i]},
                 flash_bytes=4000 + i, ram_bytes=0, ctx_bytes=200, stack_bytes=300 + i, record="records/x.json")
        if i % 4 == 2:
            r["not_timed"] = {"off": ["seal256:4096", "open256:4096"]}
            for o in r["not_timed"]["off"]:
                del r["cycles"]["off"][o]
    return D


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
        """of each job, a declared configuration without a result and one without a stack figure, made here (never in the
        tree): under every filter it belongs to; with weights without a score and last"""
        D = json.loads(json.dumps(ct.crypto_data()[0]))
        job = {c["id"]: c["primitive"] for c in D["configs"]}
        for b, p in [(b, p["id"]) for b in D["boards"] for p in D["primitives"]]:
            rs = [r for r in D["rows"] if r["board"] == b and job[r["config"]] == p]
            of = [r for r in rs if not r.get("not_measured")]
            x = of[len(of) // 2]   # (a job may have one row on a board)
            for k in ("cpb", "cpb_seal", "cpb_open", "timed_buffers", "stream_bytes", "stack_bytes"):
                x.pop(k, None)
            x.update(kat=None, cycles=None, flash_bytes=None, ram_bytes=None, ctx_bytes=None, record=None,
                     not_tested=["kat", "cycles", "size"])
            rs[-1].pop("stack_bytes", None)
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as t:
            json.dump(D, t)
        try:
            self.check(t.name)
            for p in D["primitives"]:
                v = ct.page_view(D, ct.state(D, f"#prim={p['id']}&w=5"))
                none = [r[3] for r in v["rows"] if r[1] == "–"]   # the rows without a score: one made here, and those not measured
                left = [r for r in ct.rows_on(D, p["id"], D["boards"][0]) if len(r.get("not_tested") or []) == 3 and not r.get("not_measured")]
                self.assertTrue(left, p["id"])
                self.assertEqual(none.count(ct.NOT_TESTED), len(left), p["id"])   # the one made here, and any the data has
                self.assertLessEqual(set(none), {ct.NOT_TESTED, "not measured"}, p["id"])
                self.assertEqual([r[3] for r in v["rows"][-len(none):]], none, p["id"])
        finally:
            os.unlink(t.name)
            ct._D.clear()

    @unittest.skipUnless(shutil.which("gjs"), "gjs is not installed")
    def test_every_word_of_an_aes_row(self):
        if "aes-gcm" not in [p["id"] for p in ct.crypto_data()[0]["primitives"]]:
            self.skipTest("no AES configuration in the data")
        D = with_every_aes_word(ct.crypto_data()[0])
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as t:
            json.dump(D, t)
        try:
            self.check(t.name)
            rows = ct.page_view(D, ct.state(D, "#prim=aes-gcm&dir=open&cache=off"))["rows"]
            words = {x for r in rows for x in r}
            for w in (ct.NOT_BUILT, ct.NOT_TIMED, ct.IN_CALL, "none", "in flash", "in RAM, made at the start", "in RAM, one set per context",
                      "other; documented as undefined"):
                self.assertIn(w, words)
            self.assertTrue(any(ct.NOT_TIMED_NOTE in x for x in words))
            self.assertFalse(any(ct.NOT_TIMED_NOTE in x for r in ct.page_view(D, ct.state(D, "#prim=aes-gcm&dir=open&cache=on"))["rows"] for x in r))
            one = ct.page_view(D, ct.state(D, "#prim=aes-gcm&tables=in%20flash"))
            self.assertEqual({r[one["header"].index("AES tables")] for r in one["rows"]}, {"in flash"})
        finally:
            os.unlink(t.name)
            ct._D.clear()

    @unittest.skipUnless(shutil.which("gjs"), "gjs is not installed")
    def test_a_job_with_two_directions(self):
        D = with_directions(ct.crypto_data()[0])
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as t:
            json.dump(D, t)
        try:
            self.check(t.name)
            rows = ct.page_view(D, ct.state(D, "#prim=made-up&dir=open"))["rows"]
            words = {x for r in rows for x in r}
            for w in (ct.IN_CALL, "in place", "separate buffers", "the library", "the library, in a call of its own", "our adapter",
                      "zeroed, as documented", "plaintext; the library does not say", ct.NOT_TESTED):
                self.assertIn(w, words)
            self.assertTrue(any("taken by a made-up layer (src/y.c:7)" in x for x in words))
            self.assertTrue(any("Its code does a made-up thing (src/x.h:5, 6; src/y.c:8), which the C standard does not define." in x for x in words))
        finally:
            os.unlink(t.name)
            ct._D.clear()


if __name__ == "__main__":
    unittest.main()
