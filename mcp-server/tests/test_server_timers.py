#!/usr/bin/env python3
"""The timers tools of the MCP server (timerstools.py): list_timer_configurations and compare_timers.

- The rows of compare_timers are the page's (timersquery.py, tested against site/compare-timers.js): the same
  count, the same text in every cell, and the address of the same view on the site.
- A cell keeps its class; a scenario a library's documentation does not cover is "not applicable" with the reason,
  never a verdict word; each row gives its use file's readings (declared_use).
- Bad arguments are refused; board 'every' needs a configuration.
- With weights in view 'one_context' on one board, the rows, their order and their scores are the page's; outside
  that view there is no score.
- The other tools: their definitions are those of the server without the timers tools, which come last.

    python3 -m unittest discover -s mcp-server/tests
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import server   # noqa: E402
import protobuftools as pbt   # noqa: E402
import timersquery as tq   # noqa: E402
import timerstools as tt   # noqa: E402
import vlquery as q   # noqa: E402


class Timers(unittest.TestCase):
    def setUp(self):
        tt.timers_data(tq.default_data_path())
        self.D, self.prov = q.load()
        self.T = tt.timers_data()[0]

    def call(self, name, args):
        return server.call_tool(self.D, self.prov, name, args)

    def test_list(self):
        out = self.call("list_timer_configurations", {})
        self.assertEqual([c["adapter"] for c in out["configurations"]], [c["adapter"] for c in self.T["configs"]])
        self.assertEqual(len(out["documented"]), len(self.T["claims"]))
        self.assertTrue(any("ranking" in n for n in out["notes"]))
        with self.assertRaises(server.ToolError):
            self.call("list_timer_configurations", {"board": "x"})

    def test_rows_are_the_pages(self):
        if not self.T["boards"]:
            out = self.call("compare_timers", {})
            self.assertEqual((out["published"], out["rows"]), (False, []))
            return
        for b in [x["name"] for x in self.T["boards"]]:
            for k in ("any", "within", "ours"):
                out = self.call("compare_timers", {"board": b, "class": k})
                st = {"board": b, "config": self.T["configs"][0]["adapter"], "lang": "", "class": "" if k == "any" else k}
                view = tq.page_view(self.T, st)
                self.assertEqual(out["count"], view["count"])
                # the page's name cell: the name, with the row's note where the board's line says another sweep
                shown = tq.rows(self.T, dict(tq.default_state(self.T), **st))
                self.assertEqual([r["configuration"] + tq.swept(x[3]) for r, x in zip(out["rows"], shown)],
                                 [v[0][0] for v in view["rows"]])
                for r, x in zip(out["rows"], shown):
                    self.assertEqual((r.get("sweep") or "").split("; the longest")[0], (x[3] or {}).get("sweep") or "")
                self.assertTrue(all("declared_use" in r for r in out["rows"]))
                for r, v in zip(out["rows"], view["rows"]):
                    if "S1" in r:
                        self.assertEqual(r["S1"]["as_on_the_page"], "".join(v[6]))
                        self.assertEqual(r["S2"]["as_on_the_page"], "".join(v[7]))
                        for scen in ("S1", "S2"):
                            self.assertNotEqual(r[scen]["class"], "outside")
                            if r[scen]["class"] == "na":
                                self.assertTrue(r[scen]["not_applicable"])
                                self.assertNotRegex(r[scen]["as_on_the_page"], "passed|FAIL|caught")
                self.assertEqual(out["same_view_on_the_site"], tq.view_url(st))

    def test_every_board(self):
        if not self.T["boards"]:
            self.skipTest("no records")
        a = self.T["configs"][5]["adapter"]
        out = self.call("compare_timers", {"board": "every", "configuration": a})
        self.assertEqual(len(out["rows"]), sum(1 for b in self.T["boards"] if a in self.T["cells"].get(b["name"], {})))
        by_name = self.call("compare_timers", {"board": "every", "configuration": self.T["configs"][5]["name"]})
        self.assertEqual(out["rows"], by_name["rows"])
        with self.assertRaises(server.ToolError):
            self.call("compare_timers", {"board": "every"})
        with self.assertRaises(server.ToolError):
            self.call("compare_timers", {"board": "every", "configuration": "nosuch"})
        with self.assertRaises(server.ToolError):
            self.call("compare_timers", {"board": "nosuch"})
        with self.assertRaises(server.ToolError):
            self.call("compare_timers", {"class": "best"})
        for bad in ({"weights": {"best": 3}}, {"weights": {"flash": 11}}, {"weights": {"flash": True}},
                    {"weights": [3]}, {"view": "one_context", "pending_alarms": 7}):
            with self.assertRaises(server.ToolError):
                self.call("compare_timers", bad)

    def test_weights(self):
        if not self.T.get("cycles"):
            self.skipTest("no cycle records")
        ids = tq.weight_ids(self.T)
        for b in [x["name"] for x in self.T["boards"]]:
            for w in ({"flash": 3, "start": 5}, {"ram": 10}, {"expiry": 4, "stop": 1}, {m: 1 for m in ids}):
                out = self.call("compare_timers", {"board": b, "view": "one_context", "pending_alarms": 100,
                                                   "cache": "off", "weights": w})
                st = dict(tq.default_state(self.T), board=b, view="cost", n="100", cache="off")
                st["w"].update(w)
                view = tq.page_view(self.T, st)
                self.assertEqual(view["header"][1], "Score (your weights)")
                self.assertEqual([r["configuration"] for r in out["rows"]], [x[1]["name"] for x in tq.rows(self.T, st)])
                for r, v in zip(out["rows"], view["rows"]):
                    self.assertEqual(r["score"]["as_on_the_page"] if r["score"] else "–", v[1][0])
                self.assertTrue(out["rows"][-1].get("baseline_not_scored"))
                self.assertEqual(out["same_view_on_the_site"], tq.view_url(st))
                self.assertTrue(any("Ordered by the score" in n for n in out["notes"]))
                # the tool's note is the page's line above the table and its part in the fold, together
                self.assertEqual(out["note"], " ".join(x for x in (view["note"], view["note_more"]) if x))
                for r, v in zip(out["rows"], view["rows"]):   # the values behind the score, as the page shows them
                    self.assertEqual(r["ram_at_pending_alarms"]["as_on_the_page"], v[3][0])
                    self.assertEqual([r["cycles"]["as_on_the_page"][m] for m in ("start", "stop", "expiry")], v[4:7])
                    if "S1" in r:   # the sweep's verdicts in short, last
                        self.assertEqual([r["S1"]["short_as_on_the_page"], r["S2"]["short_as_on_the_page"]],
                                         ["".join(v[7]), "".join(v[8])])
        out = self.call("compare_timers", {"board": self.T["boards"][0]["name"], "view": "one_operation",
                                           "operation": "stop_last"})
        self.assertEqual(out["rows"][0]["cycles"]["operation"], "stop_last")
        self.assertIn("view=op", out["same_view_on_the_site"])
        out = self.call("compare_timers", {"weights": {"flash": 5}})
        self.assertNotIn("score", out["rows"][0])
        self.assertIn(tq.NO_SCORE, out["note"])

    def test_timers_tools_last_and_the_others_unchanged(self):
        # the kinds whose tools come after them in site/kinds.json are left out of both lists (their own tests)
        later = server.KIND_MODULES[server.KIND_MODULES.index(tt) + 1:]
        keep = {m: m.tool_defs for m in [tt] + later}
        try:
            for m in later:
                m.tool_defs = lambda: []
            tt.tool_defs = lambda: []
            without = server.tool_list(self.D)
            tt.tool_defs = keep[tt]
            full = server.tool_list(self.D)
        finally:
            for m, f in keep.items():
                m.tool_defs = f
        self.assertEqual(full[:len(without)], without)
        self.assertEqual([t["name"] for t in full[len(without):]], ["list_timer_configurations", "compare_timers"])
        about = self.call("about", {})["project"]
        for t in ("list_timer_configurations", "compare_timers", "method-timers.html"):
            self.assertIn(t, about)


if __name__ == "__main__":
    unittest.main()
