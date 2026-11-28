#!/usr/bin/env python3
"""The timers tools of the MCP server (timerstools.py): list_timer_configurations and compare_timers.

- The rows of compare_timers are the page's (timersquery.py, tested against site/compare-timers.js): the same
  count, the same text in every cell, and the address of the same view on the site.
- A cell keeps its class; a library outside its documentation is never given a verdict word.
- Bad arguments are refused; board 'every' needs a configuration.
- The other tools: their definitions are those of the server without the timers tools, which come last.

    python3 -m unittest discover -s mcp-server/tests
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import server   # noqa: E402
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
            for k in ("any", "within", "outside", "ours"):
                out = self.call("compare_timers", {"board": b, "class": k})
                st = {"board": b, "config": self.T["configs"][0]["adapter"], "lang": "", "class": "" if k == "any" else k}
                view = tq.page_view(self.T, st)
                self.assertEqual(out["count"], view["count"])
                self.assertEqual([[r["configuration"]] for r in out["rows"]], [v[0] for v in view["rows"]])
                for r, v in zip(out["rows"], view["rows"]):
                    if "S1" in r:
                        self.assertEqual([r["S1"]["as_on_the_page"]], v[1])
                        self.assertEqual([r["S2"]["as_on_the_page"]], v[2])
                        for scen in ("S1", "S2"):
                            if r[scen]["class"] == "outside":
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
        with self.assertRaises(server.ToolError):
            self.call("compare_timers", {"weights": {}})

    def test_timers_tools_last_and_the_others_unchanged(self):
        keep = tt.tool_defs
        try:
            tt.tool_defs = lambda: []
            without = server.tool_list(self.D)
        finally:
            tt.tool_defs = keep
        full = server.tool_list(self.D)
        self.assertEqual(full[:len(without)], without)
        self.assertEqual([t["name"] for t in full[len(without):]], ["list_timer_configurations", "compare_timers"])
        about = self.call("about", {})["project"]
        for t in ("list_timer_configurations", "compare_timers", "method-timers.html"):
            self.assertIn(t, about)


if __name__ == "__main__":
    unittest.main()
