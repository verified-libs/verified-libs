#!/usr/bin/env python3
"""The cryptographic primitives' MCP test: the server lists the kind's two tools from site/kinds.json; compare_crypto
gives the data's rows of the job and board, in the data's order, with the record's address, the rows without a result
as not tested, and the two fixed sentences in every answer.
Usage: python3 mcp-server/tests/test_server_crypto.py"""
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import server   # noqa: E402
import cryptotools as ct   # noqa: E402
import vlquery as q   # noqa: E402


class CryptoAnswers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.D, cls.prov = q.load()
        cls.C = ct.crypto_data()[0]

    def test_tools_listed(self):
        names = [t["name"] for t in server.tool_list(self.D)]
        self.assertIn("list_crypto_configurations", names)
        self.assertIn("compare_crypto", names)

    def test_list_carries_the_sentences(self):
        out = server.call_tool(self.D, self.prov, "list_crypto_configurations", {})
        self.assertEqual(out["not_measured"], ct.NOT_MEASURED)
        self.assertEqual(out["not_a_review"], ct.NOT_A_REVIEW)
        self.assertEqual([c["id"] for c in out["configurations"]], [c["id"] for c in self.C["configs"]])
        self.assertFalse([c["id"] for c in out["configurations"] if "notes" in c])

    def test_one_configuration_has_its_notes(self):
        for c in self.C["configs"]:
            one, = server.call_tool(self.D, self.prov, "list_crypto_configurations", {"configuration": c["id"]})["configurations"]
            self.assertEqual((one["id"], one["notes"]), (c["id"], c["notes"]))
        with self.assertRaises(server.ToolError):
            server.call_tool(self.D, self.prov, "list_crypto_configurations", {"configuration": "nothing"})
        shown = json.dumps(server.call_tool(self.D, self.prov, "compare_crypto", {}), ensure_ascii=False)
        self.assertNotIn("what was built and timed", shown)   # the fold is the page's, not an answer's

    def test_every_row_says_what_its_library_says_of_its_timing(self):
        """asked for some of the libraries only, an agent took the others' words for none (a try, 2026-12-27)"""
        by = {c["name"]: c for c in self.C["configs"]}
        for p in self.C["primitives"]:
            for r in server.answer(self.D, self.prov, "compare_crypto", {"primitive": p["id"], "board": "nrf5340dk"})["rows"]:
                c = by[r["name"]]
                self.assertEqual(r["its_own_words_on_its_timing"], c.get("documented_timing") or "none found in the files searched")
                self.assertTrue(c.get("documented_timing") or c.get("timing_searched"), c["name"])
                self.assertEqual("other_key_lengths" in r, bool(c.get("keys_limited")))

    def test_compare_is_the_data(self):
        prim = {c["id"]: c["primitive"] for c in self.C["configs"]}
        for p in self.C["primitives"]:
            for b in self.C["boards"]:
                for cache in ("on", "off"):
                    out = server.call_tool(self.D, self.prov, "compare_crypto",
                                           {"primitive": p["id"], "board": b, "cache": cache})
                    want = [r for r in self.C["rows"] if r["board"] == b and prim[r["config"]] == p["id"]]
                    self.assertEqual([r["record"] for r in out["rows"]],
                                     [ct.REPO + r["record"] if r["record"] else None for r in want])
                    ops = [o for o, _ in ct.table_of(self.C, ct.state(self.C, "#prim=" + p["id"]))["ops"]]
                    self.assertEqual([r["cycles"] for r in out["rows"]],
                                     [{o: ((r["cycles"] or {}).get(cache) or {}).get(o) for o in ops} for r in want])
                    self.assertEqual("direction" in out, "tables" in p)
                    self.assertEqual([r.get("not_tested") for r in out["rows"]], [r.get("not_tested") for r in want])
                    self.assertEqual(out["not_a_review"], ct.NOT_A_REVIEW)

    def test_direction_only_where_the_job_has_one(self):
        with self.assertRaises(server.ToolError):
            server.call_tool(self.D, self.prov, "compare_crypto", {"primitive": "sha256", "direction": "seal"})

    def test_weights_and_filters(self):
        out = server.call_tool(self.D, self.prov, "compare_crypto", {"weights": {"flash": 5}})
        flash = [r["flash_bytes"] for r in out["rows"]]
        self.assertEqual(flash, sorted(flash))   # one exact weight: the smallest first
        self.assertEqual(out["rows"][0]["score"], {"min": 100.0, "max": 100.0})
        self.assertIn("&w=0,0,0,5,0", out["same_view_on_the_site"])
        out = server.call_tool(self.D, self.prov, "compare_crypto", {"licence": "MIT"})
        self.assertTrue(out["rows"] and all("MIT" in r["licence"] for r in out["rows"]))
        for bad in ({"weights": {"flash": 11}}, {"weights": {"speed": 1}}, {"licence": "no-such"}):
            with self.assertRaises(server.ToolError):
                server.call_tool(self.D, self.prov, "compare_crypto", bad)

    def test_bad_board(self):
        with self.assertRaises(server.ToolError):
            server.call_tool(self.D, self.prov, "compare_crypto", {"board": "no-such-board"})


if __name__ == "__main__":
    unittest.main()
