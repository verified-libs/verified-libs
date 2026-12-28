#!/usr/bin/env python3
"""The MCP server's Protocol Buffers tools (protobuftools.py) on the committed site/data/protobuf.json:

- list_protobuf_configurations: the configurations of the data, in its order, with licence and messages claimed;
- compare_protobuf: the page's rows (protobufquery.py, tested against the page in test_parity_protobuf.py), a library
  not claiming the message named apart, weights give a score, bad arguments refused;
- the other tools: their definitions are those of the server without the Protocol Buffers tools, which come last;
- held configurations: no name of site/data/protobuf-held.txt in the data or in any answer of these tools.

    python3 -m unittest discover -s mcp-server/tests
"""
import json
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.dirname(HERE))
import protobufquery as pq   # noqa: E402
import protobuftools as pbt   # noqa: E402
import server   # noqa: E402
import vlquery as q   # noqa: E402

HELD = os.path.join(ROOT, "site", "data", "protobuf-held.txt")
CONFIGS = os.path.join(ROOT, "kinds", "protobuf", "configs.txt")


def held_names():
    """patterns of the held configurations: each adapter (a whole word), its name in configs.txt, and the library's
    first word (any case) unless a shown configuration's name or repository holds that word too (two libraries are
    called micropb: the Rust crate and MicroPB, P-i-N/micropb)"""
    if not os.path.exists(HELD):
        return []
    held = {l.split()[0] for l in open(HELD) if l.strip() and not l.startswith("#")}
    rows = [line.split(None, 2) for line in open(CONFIGS) if line.strip() and not line.startswith("#")]
    shown = " ".join(n for a, _, n in rows if a not in held).lower()
    shown += " " + " ".join(c["url"].lower() for c in pbt.protobuf_data()[0]["configs"])
    out = []
    for a, _, n in rows:
        if a in held:
            out += [re.compile(r"\b" + re.escape(a) + r"\b"), re.compile(re.escape(n.strip()))]
            w = n.split()[0].lower()
            if w not in shown:
                out.append(re.compile(re.escape(w), re.I))
    return out


class Protobuf(unittest.TestCase):
    def setUp(self):
        pbt.protobuf_data(pq.default_path())
        self.D, self.prov = q.load()
        self.P = pbt.protobuf_data()[0]

    def call(self, name, args):
        return server.call_tool(self.D, self.prov, name, args)

    def test_list(self):
        out = self.call("list_protobuf_configurations", {})
        self.assertEqual([c["adapter"] for c in out["configurations"]], [c["adapter"] for c in self.P["configs"]])
        for c in out["configurations"]:
            self.assertTrue(c["licence"])
            self.assertTrue(c["messages_claimed"])
        self.assertTrue(any("ranking" in n for n in out["notes"]))
        with self.assertRaises(server.ToolError):
            self.call("list_protobuf_configurations", {"x": 1})

    def test_compare(self):
        b = self.P["boards"][0]["name"]
        out = self.call("compare_protobuf", {"board": b, "message": "reading"})
        self.assertEqual(len(out["rows"]), len(pq.rows(self.P, pq.state(self.P, f"#board={pq.quote(b)}&msg=reading"))[0]))
        self.assertNotIn("score", out["rows"][0])
        self.assertTrue(all(v.startswith("caught") for v in out["controls"].values()))
        w = self.call("compare_protobuf", {"board": b, "message": "reading", "weights": {"decode": 5}})
        self.assertIn("score", w["rows"][0])
        p2 = self.call("compare_protobuf", {"board": b, "message": "reading2"})
        self.assertTrue(p2["not_claimed_by"])
        for bad in ({"board": "nowhere"}, {"message": "m9"}, {"weights": {"speed": 1}}, {"weights": {"flash": 11}},
                    {"cache": "maybe"}, {"language": "Go"}):
            with self.assertRaises(server.ToolError):
                self.call("compare_protobuf", bad)

    def test_tools_last_and_the_others_unchanged(self):
        # the kinds whose tools come after them in site/kinds.json are left out of both lists (their own tests)
        later = server.KIND_MODULES[server.KIND_MODULES.index(pbt) + 1:]
        keep = {m: m.tool_defs for m in [pbt] + later}
        try:
            for m in later:
                m.tool_defs = lambda: []
            pbt.tool_defs = lambda: []
            without = server.tool_list(self.D)
            pbt.tool_defs = keep[pbt]
            full = server.tool_list(self.D)
        finally:
            for m, f in keep.items():
                m.tool_defs = f
        self.assertEqual(full[:len(without)], without)
        self.assertEqual([t["name"] for t in full[len(without):]],
                         ["list_protobuf_configurations", "compare_protobuf"])
        about = self.call("about", {})["project"]
        for t in ("list_protobuf_configurations", "compare_protobuf", "method-protobuf.html"):
            self.assertIn(t, about)

    def test_held_nowhere(self):
        names = held_names()
        if not names:
            self.skipTest("no configuration is held")
        texts = [open(pq.default_path()).read(), json.dumps(self.call("list_protobuf_configurations", {}))]
        for b in self.P["boards"]:
            for m in self.P["msgs"]:
                texts.append(json.dumps(self.call("compare_protobuf", {"board": b["name"], "message": m["id"]})))
        texts.append(json.dumps(server.tool_list(self.D)))
        for t in texts:
            for n in names:
                self.assertIsNone(n.search(t), n.pattern)


if __name__ == "__main__":
    unittest.main()
