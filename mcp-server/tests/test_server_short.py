#!/usr/bin/env python3
"""The short form a client gets by default (shortform.py, server.answer) against the full answers, which the parity tests
compare with the pages: every short row is its full row with fields left out, in the same order; what must never be left
out is there; both spellings of a board and a named configuration work in every tool; an answer about one board without a
filter stays under LIMIT characters.

    python3 -m unittest discover -s mcp-server/tests
"""
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import cryptotools as ct   # noqa: E402
import protobuftools as pbt   # noqa: E402
import server   # noqa: E402
import shortform as sf   # noqa: E402
import timerstools as tt   # noqa: E402
import vlquery as q   # noqa: E402

LIMIT = 35000   # characters: a client shows an answer of this size; Claude Code writes one over 50,000 to a file


def size(o):
    return len(json.dumps(o, ensure_ascii=False, separators=(",", ":")))


def part_of(short, full):
    """whether short is full with fields left out"""
    if isinstance(short, dict) and isinstance(full, dict):
        return all(k in full and part_of(v, full[k]) for k, v in short.items())
    return type(short) is type(full) and short == full


class Short(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.D, cls.prov = q.load()
        cls.boards = [b["id"] for b in cls.D["boards"]]

    def both(self, name, args):
        full = server.answer(self.D, self.prov, name, dict(args, detail="full"))
        return server.answer(self.D, self.prov, name, args), full

    def views(self):
        """(tool, arguments): each compare tool on every board, with every job, view and set of weights once; the lists"""
        for name in sf.KEEP:
            if name.startswith("list_"):
                yield name, {}
        for b in self.boards:
            for a in ({}, {"include_single_context": True, "weights": {"push": 5, "zero_copy": 1}}, {"topology": "MPMC"}, {"topology": "MPSC"}):
                yield "compare_ring_buffers", dict(a, board=b)
            for c in server.crc_data()[0]["crcs"]:
                yield "compare_crc", {"board": b, "crc": c, "cache": "off"}
            yield "compare_crc", {"board": b, "weights": {"cycles": 1, "bytes": 1}}
            for a in ({}, {"scenario": "empty", "cache": "off", "weights": {"alloc": 1, "bytes": 2}}):
                yield "compare_pools", dict(a, board=b)
            for a in ({}, {"view": "one_context", "weights": {"flash": 1, "start": 1}}, {"view": "one_operation"}):
                yield "compare_timers", dict(a, board=b)
            for m in pbt.protobuf_data()[0]["msgs"]:
                yield "compare_protobuf", {"board": b, "message": m["id"], "weights": {"flash": 1}}
            for p in ct.crypto_data()[0]["primitives"]:
                for d in [{"direction": t["id"]} for t in p.get("tables") or []] or [{}]:
                    yield "compare_crypto", dict(d, board=b, primitive=p["id"])
                    yield "compare_crypto", dict(d, board=b, primitive=p["id"], cache="off", weights={"cpb": 1})

    def test_rows_are_the_full_rows_with_fields_left_out(self):
        for name, args in self.views():
            short, full = self.both(name, args)
            key = sf.KEEP[name][0]
            self.assertEqual(len(short[key]), len(full[key]), (name, args))
            self.assertIn("'detail': 'full'", short["form"])
            self.assertNotIn("form", full)
            for s, f in zip(short[key], full[key]):
                f = dict(f)
                if name == "compare_crypto":   # the cells by the header's words, those of a field of their own apart
                    f["as_the_page_shows"] = cells = dict(zip(full["header"], f["as_the_page_shows"]))
                    self.assertEqual({h for h, c in cells.items() if c != "\u2013"} - set(s["as_the_page_shows"]),
                                     {h for h in sf.CELL_OF_ITS_OWN if cells.get(h, "\u2013") != "\u2013"})
                    self.assertTrue(s["name"] and s["licence"] == cells["Licence"])
                    self.assertEqual(s.get("score"), f.get("score"))
                self.assertTrue(part_of(s, f), (name, args, s))
            for k, v in short.items():
                if k not in (key, "form", "how_to_read", "notes", "board", "boards", "header"):
                    self.assertEqual(v, full[k], (name, k))
            self.assertTrue(set(short.get("notes") or []) <= set(full.get("notes") or []))

    def test_what_is_never_left_out(self):
        for name, args in self.views():
            short, full = self.both(name, args)
            key = sf.KEEP[name][0]
            for s, f in zip(short[key], full[key]):
                self.assertEqual(sf.row_name(s), sf.row_name(f))
                for k in ("not_tested", "not_measured", "not_timed", "note", "score_not_told_apart_from_the_row_above", "overlaps",
                          "overlaps_above", "written_by_project_owner", "ours_not_a_library", "hardware_not_a_library",
                          "reference_baseline_not_a_library", "another_build_of", "baseline_not_scored", "no_record", "from_the_tests"):
                    if f.get(k) and name.startswith("compare_") and not (k == "note" and name == "compare_protobuf"):
                        self.assertEqual(s.get(k), f[k], (name, args, sf.row_name(f), k))
                if name == "compare_ring_buffers":
                    self.assertEqual(s.get("cycles"), f["cycles"])   # with its placement_range
                    self.assertTrue(s.get("version") or s.get("commit"))
                    for k in ("isr_stress_this_board", "one_core_contract", "two_interrupts_this_board", "two_cores_this_board", "genmc"):
                        self.assertEqual(k in s, f[k] != "not applicable", (sf.row_name(f), k))
                        of = f[k].items() if k in ("two_interrupts_this_board", "two_cores_this_board", "genmc") and isinstance(f[k], dict) else [(None, f[k])]
                        for m, c in of:
                            got = s.get(k) if m is None else s[k][m]
                            if isinstance(c, dict):
                                self.assertEqual([got.get(x) for x in ("errors", "runs", "verdict", "starved")],
                                                 [c.get(x) or (0 if c.get(x) == 0 else None) for x in ("errors", "runs", "verdict", "starved")])
                                self.assertEqual(got.get("runs_with_errors", 0), c.get("runs_with_errors") or 0)
                            elif c != "not applicable":
                                self.assertEqual(got, c)
                if name == "compare_pools" and f.get("use_from_interrupts_observed"):
                    o, g = f["use_from_interrupts_observed"], s["use_from_interrupts_observed"]
                    self.assertEqual([g.get(k) for k in ("class", "as_on_the_page", "reason")], [o.get(k) for k in ("class", "as_on_the_page", "reason")])
                    self.assertEqual(g.get("observed") or [], o.get("observed") or [])
                if name == "compare_timers" and "S1" in f:
                    for k in ("S1", "S2"):
                        self.assertEqual(s[k], {x: f[k][x] for x in ("class", "short_as_on_the_page")})
            for k in ("conflict_of_interest", "ranking", "not_a_review", "not_claimed_by", "controls", "our_reference", "same_view_on_the_site", "page", "data"):
                self.assertEqual(short.get(k), full.get(k), (name, k))
            if name.startswith("compare_"):
                self.assertTrue("ranking" in json.dumps({k: v for k, v in short.items() if k != sf.KEEP[name][0]}), name)
            if name == "compare_crypto":
                self.assertEqual(short["not_measured"], ct.NOT_MEASURED)

    def test_a_licence_of_the_data_is_in_the_row(self):
        """CRC and timers: the licence of the data's configurations, where their use file has one"""
        for load, key, name, col in ((server.crc_data, "configurations", "compare_crc", "name"), (tt.timers_data, "configs", "compare_timers", "configuration")):
            cs = load()[0][key]
            kept = [c.get("licence") for c in cs]
            try:
                for c in cs:
                    c["licence"] = "MIT of " + c["name"]
                for tool in (name, name.replace("compare_", "list_").rstrip("s") + "_configurations"):
                    for out in self.both(tool, {}):
                        rows = [r for r in out[sf.KEEP[tool][0]] if not r.get("reference_baseline_not_a_library")]
                        self.assertEqual([r["licence"] for r in rows], ["MIT of " + sf.row_name(r) for r in rows], tool)
            finally:
                for c, l in zip(cs, kept):
                    c["licence"] = l

    def test_a_natural_question_stays_short(self):
        for name in sf.KEEP:
            for args in ([{}] if name.startswith("list_") else [{"board": b} for b in self.boards]):
                self.assertLess(size(server.answer(self.D, self.prov, name, args)), LIMIT, (name, args))

    def test_both_spellings_of_a_board(self):
        for name in [n for n in sf.KEEP if n.startswith("compare_")]:
            for b in self.D["boards"]:
                want = server.answer(self.D, self.prov, name, {"board": b["id"]})
                for v in (b["name"], b["id"].upper(), b["name"].lower()):
                    self.assertEqual(server.answer(self.D, self.prov, name, {"board": v}), want, (name, v))
            for v in ("stm32", "", "x", 5, None, "nucleo"):   # no board, or more than one
                with self.assertRaises(server.ToolError):
                    server.answer(self.D, self.prov, name, {"board": v})

    def test_a_named_configuration_is_the_full_row(self):
        for name in sf.KEEP:
            key = sf.KEEP[name][0]
            full = server.answer(self.D, self.prov, name, {"detail": "full"})
            for row in full[key][:3]:
                n = sf.row_name(row)
                got = [r for r in server.answer(self.D, self.prov, name, {"configuration": n.upper()})[key]]
                self.assertEqual([sf.row_name(r) for r in got], [n])
                self.assertTrue(part_of(row, got[0]), (name, n))   # list_crypto_configurations adds the notes
                self.assertEqual(server.answer(self.D, self.prov, name, {"configuration": n, "detail": "short"})["form"], server.FORM)
            for bad in ("no such configuration", "", 3):
                with self.assertRaises(server.ToolError):
                    server.answer(self.D, self.prov, name, {"configuration": bad})
            with self.assertRaises(server.ToolError):
                server.answer(self.D, self.prov, name, {"detail": "long"})

    def test_every_board_of_one_timer(self):
        c = tt.timers_data()[0]["configs"][0]
        out = server.answer(self.D, self.prov, "compare_timers", {"board": "every", "configuration": c["name"]})
        self.assertEqual({r["configuration"] for r in out["rows"]}, {c["name"]})
        self.assertEqual(len({r["board"] for r in out["rows"]}), len(out["rows"]))
        self.assertLess(size(out), LIMIT)
        with self.assertRaises(server.ToolError):
            server.answer(self.D, self.prov, "compare_timers", {"board": "every"})

    def test_schemas_offer_it(self):
        for t in server.tool_list(self.D):
            p = t["inputSchema"].get("properties", {})
            self.assertEqual("detail" in p and "configuration" in p, t["name"] in sf.KEEP, t["name"])
            self.assertNotIn("more", json.dumps([list(v) for v in p.values()]))
            if "board" in p:
                self.assertNotIn("enum", p["board"])
                self.assertTrue(all(b in p["board"]["description"] for b in self.boards))


if __name__ == "__main__":
    unittest.main()
