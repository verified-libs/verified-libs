#!/usr/bin/env python3
"""The server as an MCP client meets it: a process, JSON lines in, JSON lines out.

    python3 -m unittest discover -s mcp-server/tests
"""
import json
import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SERVER = os.path.join(os.path.dirname(HERE), "server.py")
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.dirname(HERE))
import server   # noqa: E402
import vlquery as q   # noqa: E402


def talk(lines, timeout=60):
    """Start the server, send the lines, close its input. Returns (answers, stderr, exit code)."""
    data = b"".join((l if isinstance(l, bytes) else json.dumps(l).encode()) + b"\n" for l in lines)
    p = subprocess.run([sys.executable, SERVER], input=data, capture_output=True, timeout=timeout)
    out = p.stdout.decode("utf-8")
    # Every line the server writes to stdout must be one JSON-RPC message, with no line break inside.
    answers = [json.loads(line) for line in out.split("\n") if line]
    assert out == "" or out.endswith("\n")
    return answers, p.stderr.decode(), p.returncode


def init(version="2025-11-25", mid=1):
    return {"jsonrpc": "2.0", "id": mid, "method": "initialize",
            "params": {"protocolVersion": version, "capabilities": {}, "clientInfo": {"name": "test", "version": "0"}}}


INITIALIZED = {"jsonrpc": "2.0", "method": "notifications/initialized"}


def call(mid, name, args=None):
    params = {"name": name}
    if args is not None:
        params["arguments"] = args
    return {"jsonrpc": "2.0", "id": mid, "method": "tools/call", "params": params}


class Protocol(unittest.TestCase):
    def test_initialize_each_version(self):
        for v in server.PROTOCOL_VERSIONS:
            ans, _, rc = talk([init(v), INITIALIZED, {"jsonrpc": "2.0", "id": 2, "method": "tools/list"}])
            self.assertEqual(rc, 0)
            self.assertEqual(len(ans), 2, "a notification gets no answer")
            r = ans[0]["result"]
            self.assertEqual(r["protocolVersion"], v)
            self.assertEqual(r["capabilities"], {"tools": {"listChanged": False}})
            self.assertEqual(r["serverInfo"]["name"], "verified-libs")
            self.assertEqual(r["serverInfo"]["version"], server.SERVER_VERSION)
            self.assertIn("written by the project owner", r["instructions"])
            tools = ans[1]["result"]["tools"]
            self.assertEqual([t["name"] for t in tools], list(server.TOOLS))
            for t in tools:
                self.assertEqual(t["inputSchema"]["type"], "object")
                self.assertEqual("title" in t, v >= "2025-06-18")
                self.assertEqual("annotations" in t, v >= "2025-03-26")

    def test_readme_names_the_server_version(self):
        """The README names the version the server reports (one bump changes both)."""
        readme = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "README.md"),
                      encoding="utf-8").read()
        self.assertIn("version " + server.SERVER_VERSION + ".", readme)

    def test_unknown_version_gets_the_latest(self):
        ans, _, _ = talk([init("2099-01-01")])
        self.assertEqual(ans[0]["result"]["protocolVersion"], server.PROTOCOL_VERSIONS[0])

    def test_ping_and_ids(self):
        ans, _, _ = talk([init(), {"jsonrpc": "2.0", "id": "abc", "method": "ping"}, {"jsonrpc": "2.0", "id": 0, "method": "ping"}])
        self.assertEqual(ans[1], {"jsonrpc": "2.0", "id": "abc", "result": {}})
        self.assertEqual(ans[2], {"jsonrpc": "2.0", "id": 0, "result": {}})

    def test_errors(self):
        ans, err, rc = talk([
            init(),
            b"this is not json",
            b"\xff\xfe",
            {"jsonrpc": "2.0", "id": 2, "method": "resources/list"},
            call(3, "no_such_tool"),
            {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "about", "arguments": [1]}},
            {"id": 5, "method": "ping"},
            {"jsonrpc": "2.0", "id": 6, "method": "tools/call", "params": [1]},
            {"jsonrpc": "2.0", "id": 7, "result": {}},
            {"jsonrpc": "2.0", "method": "notifications/cancelled", "params": {"requestId": 3}},
            {"jsonrpc": "2.0", "id": 8, "method": "ping"},
        ])
        self.assertEqual(rc, 0)
        codes = [(a.get("id"), a["error"]["code"] if "error" in a else None) for a in ans]
        self.assertEqual(codes, [(1, None), (None, -32700), (None, -32700), (2, -32601), (3, -32602), (4, -32602),
                                 (None, -32600), (6, -32602), (8, None)])
        self.assertIn("Unknown tool: no_such_tool", ans[4]["error"]["message"])
        self.assertNotIn("Traceback", err)

    def test_batch(self):
        ans, _, _ = talk([init("2025-03-26"), [{"jsonrpc": "2.0", "id": 2, "method": "ping"}, INITIALIZED,
                                               {"jsonrpc": "2.0", "id": 3, "method": "tools/list"}], []])
        self.assertEqual([a["id"] for a in ans[1]], [2, 3])
        self.assertEqual(ans[2]["error"]["code"], -32600)

    def test_bad_arguments_come_back_as_tool_errors(self):
        bad = [("compare_ring_buffers", {"board": "stm32"}), ("compare_ring_buffers", {"bord": "pico2"}),
               ("compare_ring_buffers", {"weights": {"push": 11}}), ("compare_ring_buffers", {"weights": {"push": True}}),
               ("compare_ring_buffers", {"weights": {"speed": 1}}), ("compare_ring_buffers", {"sort": "score"}),
               ("compare_ring_buffers", {"require": ["fast"]}), ("compare_ring_buffers", {"require": "block_api"}),
               ("compare_ring_buffers", {"reverse": "yes"}), ("compare_ring_buffers", {"topology": "spsc"}),
               ("get_ring_buffer", {}), ("get_ring_buffer", {"name": "no such library"}), ("get_ring_buffer", {"name": "r"}),
               ("get_ring_buffer", {"name": ""}), ("about", {"x": 1}), ("list_ring_buffers", {"x": 1})]
        ans, _, _ = talk([init()] + [call(i + 2, n, a) for i, (n, a) in enumerate(bad)])
        for (n, a), r in zip(bad, ans[1:]):
            self.assertTrue(r["result"]["isError"], (n, a))
            self.assertNotIn("structuredContent", r["result"])
            self.assertTrue(r["result"]["content"][0]["text"])
        self.assertIn("nrf5340dk", ans[1]["result"]["content"][0]["text"], "the error names the valid values")

    def test_structured_content_by_version(self):
        for v in server.PROTOCOL_VERSIONS:
            ans, _, _ = talk([init(v), call(2, "list_ring_buffers"), call(3, "about", {})])
            for a in ans[1:]:
                r = a["result"]
                self.assertFalse(r["isError"])
                self.assertEqual("structuredContent" in r, v >= "2025-06-18")
                if "structuredContent" in r:    # the text block is the same object, serialised
                    self.assertEqual(json.loads(r["content"][0]["text"]), r["structuredContent"])


class Answers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.D, cls.prov = q.load()

    def tool(self, name, args=None):
        return server.call_tool(self.D, self.prov, name, args or {})

    def test_compare_is_the_page(self):
        """The rows of a tool call are the rows of the page at the address the answer gives."""
        cases = [{}, {"board": "pico2", "topology": "MPSC", "include_single_context": True},
                 {"board": "nucleo-g0b1re", "weights": {"push": 5, "pop": 5, "zero_copy": 2}, "require": ["zero_stress_errors"]},
                 {"board": "nucleo-h723zg", "cores": "two", "sort": "code_size", "reverse": True},
                 {"language": "C++", "require": ["permissive_license", "contract_pass", "genmc_pass"]},
                 {"language": "Rust", "weights": {"block": 10}, "sort": "name"},
                 {"board": "sam-d20-xpro", "topology": "MPMC", "weights": {"push": 1}, "require": ["not_unsafe_by_own_docs", "block_api", "zero_copy_api"]},
                 {"board": "pico2", "topology": "MPMC", "cores": "two"}, {"board": "nrf5340dk", "topology": "SPMC"}]
        for args in cases:
            out = self.tool("compare_ring_buffers", args)
            url = out["same_view_on_the_site"]
            self.assertTrue(url.startswith(q.SITE_URL + "/compare.html#"))
            st = q.state_from_hash(self.D, url.split("#", 1)[1])
            self.assertEqual(st, server.state_from_args(self.D, args), args)
            page = q.compare(self.D, st)
            self.assertEqual([r["name"] for r in out["rows"]], [r["lib"]["name"] for r in page], args)
            sup = q.supported_rows(self.D, st, page)
            self.assertEqual(out["shown"], q.count_text(self.D, st, len(page), len(sup)))
            self.assertEqual([x["name"] for x in (out.get("supported_not_tested") or {}).get("configurations", [])],
                             [x["lib"]["name"] for x in sup], args)
            self.assertEqual(sum(out["groups"].values()), len(out["rows"]))
            order = [q.GROUP[r["isr_stress_group"]] for r in out["rows"]]
            self.assertEqual(order, sorted(order), "the three groups come in their order, whatever the sort")
            for r in out["rows"]:
                self.assertEqual("score" in r, "weights" in args)

    def test_result_on_its_configuration(self):
        """A result stands only on the configuration it was measured on (the owner, 2026-12-09): in a mode view the
        stress, GenMC and contract fields of a row name the configurations tested, with no number of another one."""
        out = self.tool("compare_ring_buffers", {"board": "nucleo-h723zg", "topology": "MPMC"})
        for r in out["rows"]:
            s = r["isr_stress_this_board"]
            self.assertTrue(set(s) <= {"result", "why", "where"}, (r["name"], s))
            self.assertNotIn("runs", s)
        rows = {r["name"]: r for r in out["rows"]}
        self.assertEqual(rows["ETL queue_mpmc_mutex"]["genmc"], "tested on MPSC, SPMC")
        self.assertEqual(rows["DNedic lockfree spsc::RingBuf"]["genmc"], "tested on SPSC, MPSC, SPMC")
        out = self.tool("compare_ring_buffers", {"board": "nucleo-h723zg", "topology": "MPSC"})
        rows = {r["name"]: r for r in out["rows"]}
        self.assertEqual(rows["DNedic lockfree spsc::RingBuf"]["genmc"], "pass (63488)")
        s = rows["RIOT tsrb"]["isr_stress_this_board"]   # the mode's own count, from the test's unit summary
        self.assertEqual((s["test"], s["errors"]), ("two interrupts, MPSC", 0))
        self.assertGreater(s["runs"], 0)
        self.assertEqual(s["records"], "the runs' records are not in this release")
        self.assertIn("records/campaign/mp-", s["summary"])
        out = self.tool("compare_ring_buffers", {"board": "nucleo-h723zg"})
        rows = {r["name"]: r for r in out["rows"]}
        self.assertEqual(rows["ETL queue_mpmc_mutex"]["genmc"], "tested on MPSC, SPMC")

    def test_summary_counts(self):
        """The stress tests' unit summaries (site/stress_summaries.py; the reviewer, 2026-12-09): each count on the row and
        mode it was measured on, the summary named with its line that the runs' records are not in this release; a mode
        outside a library's documented use is never on a row (ETL queue_lockable's two-core modes on the Pico 2)."""
        out = self.tool("compare_ring_buffers", {"board": "pico2", "topology": "MPSC"})
        rows = {r["name"]: r for r in out["rows"]}
        li = rows["lwrb"]["lock_form_isr_stress_this_board"]
        self.assertEqual((li["test"], li["form"], li["errors"]), ("main and an interrupt, SPSC", "lwrb + PRIMASK lock", 0))
        tc = rows["pxq Topology::CrossCore"]["two_cores_pico2"]
        self.assertEqual((tc["form"], tc["errors"]), ("MPSC, OneCoreLock", 0))
        pxq = rows["pxq RingBuffer_PackedState"]["isr_stress_this_board"]
        self.assertEqual(pxq["form"], "Topology::MPSC")
        self.assertEqual(sorted(a["form"] for a in pxq["also_in_these_runs"]), ["Topology::MPMC", "Topology::MPSC, reserve/commit"])
        out = self.tool("compare_ring_buffers", {"board": "pico2"})
        rows = {r["name"]: r for r in out["rows"]}
        etl = rows["ETL queue_lockable + PRIMASK lock"]
        self.assertEqual(etl["isr_stress_this_board"]["records"], "the runs' records are not in this release")
        self.assertNotIn("runs", etl["two_cores_pico2"])   # its two-core modes: outside its documented use, not shown
        self.assertNotIn("lock_form_isr_stress_this_board", rows["lwrb"])   # the SPSC view is the unlocked configuration

    def test_earlier_order_check(self):
        """The earlier SPMC order check's errors where the exact check's run has none (the reviewer, 2026-12-09): the cell
        is the exact check's run; the earlier errors are given, not counted."""
        out = self.tool("compare_ring_buffers", {"board": "nrf5340dk", "topology": "SPMC"})
        s = {r["name"]: r for r in out["rows"]}["FreeRTOS stream buffer"]["isr_stress_this_board"]
        self.assertEqual((s["errors"], s["order_check"]), (0, "exact (tools v1.4.1)"))
        e = s["earlier_order_check"]
        self.assertFalse(e["counted"])
        self.assertGreater(e["errors"], 0)
        self.assertIn("that check's limit", e["note"])
        out = self.tool("compare_ring_buffers", {"board": "nrf5340dk", "topology": "SPMC"})
        lw = {r["name"]: r for r in out["rows"]}["lwrb"]["isr_stress_this_board"]
        self.assertNotIn("earlier_order_check", lw)
        self.assertEqual(lw["exact_order_check_rerun"]["errors"], 0)

    def test_two_cores_only_row(self):
        """A row whose form is two cores and that has no one-core ISR count (pxq Topology::CrossCore; the reviewer,
        2026-12-09): its stress answer is its Pico 2 two-core count, on every board and in the mode views."""
        for board in ("pico2", "nrf5340dk"):
            out = self.tool("compare_ring_buffers", {"board": board})
            s = {r["name"]: r for r in out["rows"]}["pxq Topology::CrossCore"]
            self.assertEqual((s["isr_stress_this_board"]["result"], s["isr_stress_this_board"]["board"]), ("two cores", "pico2"))
            self.assertEqual(s["isr_stress_group"], "clean")
            self.assertIn("also_one_core_same_campaign", s["isr_stress_this_board"])
        out = self.tool("compare_ring_buffers", {"board": "nrf5340dk", "topology": "SPMC"})
        s = {r["name"]: r for r in out["rows"]}["pxq Topology::CrossCore"]
        self.assertEqual((s["isr_stress_this_board"]["result"], s["isr_stress_this_board"]["form"]), ("two cores", "SPMC, OneCoreLock"))
        self.assertEqual(s["two_cores_pico2"]["form"], "SPMC, OneCoreLock")   # the column is the Pico 2's on every board

    def test_supported_not_tested(self):
        """Two cores and MPMC keeps pxq as supported, not tested (the owner, 2026-12-09): no numbers."""
        out = self.tool("compare_ring_buffers", {"board": "pico2", "topology": "MPMC", "cores": "two"})
        sup = out["supported_not_tested"]["configurations"]
        self.assertIn("pxq Topology::CrossCore", [x["name"] for x in sup])
        for x in sup:
            self.assertTrue(set(x) <= {"name", "version", "commit", "url", "language", "license",
                                       "written_by_project_owner", "supported_not_tested"})

    def test_no_ranking_without_weights(self):
        out = self.tool("compare_ring_buffers", {"board": "pico2"})
        self.assertTrue(out["ranking"].startswith("none"))
        self.assertTrue(all("score" not in r for r in out["rows"]))
        self.assertNotIn("board_note", out)
        self.assertIn("board_note", self.tool("compare_ring_buffers"))

    def test_owner_is_labelled_everywhere(self):
        """Principle 6: wherever the owner's library appears, the answer says whose it is."""
        own = {lib["name"] for lib in self.D["libs"] if lib.get("own")}
        self.assertTrue(own)
        for args in ({}, {"include_single_context": True}, {"topology": "MPSC"}, {"weights": {"push": 1}}):
            out = self.tool("compare_ring_buffers", args)
            shown = {r["name"] for r in out["rows"]}
            for r in out["rows"]:
                self.assertEqual(r["written_by_project_owner"], r["name"] in own)
            self.assertEqual("conflict_of_interest" in out, bool(shown & own), args)
        # a view without it carries no such note
        out = self.tool("compare_ring_buffers", {"language": "C"})
        self.assertFalse({r["name"] for r in out["rows"]} & own)
        self.assertNotIn("conflict_of_interest", out)
        lst = self.tool("list_ring_buffers")
        self.assertEqual({c["name"] for c in lst["configurations"] if c["written_by_project_owner"]}, own)
        self.assertIn("conflict_of_interest", lst)
        self.assertIn("Erik N (pxq.dk)", self.tool("about")["conflict_of_interest"])
        for name in own:
            cfg = self.tool("get_ring_buffer", {"name": name})["configurations"]
            self.assertEqual(len(cfg), 1)
            self.assertTrue(cfg[0]["written_by_project_owner"])
            self.assertIn(server.COI_URL, cfg[0]["conflict_of_interest"])
        caps = self.tool("ring_buffer_capabilities")
        own_libs = {l["library"] for l in self.D["libs"] if l.get("own")}
        self.assertEqual({l["library"] for l in caps["libraries"] if l["written_by_project_owner"]}, own_libs)
        self.assertIn("conflict_of_interest", caps)
        other = self.tool("get_ring_buffer", {"name": "lwrb"})["configurations"][0]
        self.assertFalse(other["written_by_project_owner"])
        self.assertNotIn("conflict_of_interest", other)

    def test_every_configuration_can_be_fetched(self):
        for lib in self.D["libs"]:
            cfg = self.tool("get_ring_buffer", {"name": lib["name"].upper()})["configurations"]
            self.assertEqual([c["name"] for c in cfg], [lib["name"]])
            self.assertEqual(cfg[0]["commit"], lib["commit"])
        self.assertEqual(self.tool("list_ring_buffers")["count"], len(self.D["libs"]))

    def test_answers_name_their_data(self):
        for name, args in (("about", {}), ("list_ring_buffers", {}), ("compare_ring_buffers", {}), ("get_ring_buffer", {"name": "lwrb"}),
                           ("list_findings", {})):
            self.assertEqual(len(self.tool(name, args)["data"]["sha256"]), 64)

    def test_answers_name_their_release(self):
        """In a release tree the answers name its tools version and site commit (RELEASE); in a tree without RELEASE
        they carry no "release" key (0.17.0; "exported_from_commit" is read only where EXPORTED_FROM is)."""
        rel = os.path.join(ROOT, "RELEASE")
        want = None
        if os.path.isfile(rel):
            lines = [l.split() for l in open(rel) if l.strip()]
            want = {"tools": next(l[1] for l in lines if l[0] == "tools"), "site": next(l[1] for l in lines if l[0] == "site")}
        for name, args in (("about", {}), ("get_ring_buffer", {"name": "lwrb"})):
            self.assertEqual(self.tool(name, args)["data"].get("release"), want)
            self.assertEqual("exported_from_commit" in self.tool(name, args)["data"],
                             os.path.isfile(os.path.join(ROOT, "EXPORTED_FROM")))

    def test_notes_and_findings(self):
        """What the results page says in words reaches the agent, with links that lead somewhere."""
        D = self.D
        with_more = {lib["name"] for lib in D["libs"] if lib["notes"] or lib["findings"]}
        self.assertTrue(with_more)
        for tool, key in (("list_ring_buffers", "configurations"), ("compare_ring_buffers", "rows")):
            rows = self.tool(tool, {} if tool == "list_ring_buffers" else {"include_single_context": True})[key]
            self.assertEqual({r["name"] for r in rows if "from_the_tests" in r}, with_more & {r["name"] for r in rows})
        found = self.tool("list_findings")
        self.assertEqual(found["count"], len(D["findings"]))
        self.assertEqual([f["title"] for f in found["findings"]], [f["title"] for f in D["findings"]])
        urls = [f["report"] for f in found["findings"]]
        for lib in D["libs"]:
            cfg = self.tool("get_ring_buffer", {"name": lib["name"]})["configurations"][0]
            self.assertEqual([n["text"] for n in cfg.get("notes_from_the_results_page", [])], [n["text"] for n in lib["notes"]])
            self.assertEqual([f["title"] for f in cfg.get("published_findings", [])],
                             [f["title"] for f in D["findings"] if f["id"] in lib["findings"]])
            for f in cfg.get("published_findings", []):
                self.assertIn(lib["name"], f["version_in_the_comparison"])
                self.assertIn(lib["commit"], f["version_in_the_comparison"][lib["name"]])
            for n in cfg.get("notes_from_the_results_page", []):
                urls += list(n.get("links", {}).values())
            for n in lib["notes"]:        # a link into the repository names a file that is there
                for x in n["links"]:
                    self.assertTrue("url" in x or os.path.exists(os.path.join(ROOT, x["path"])), x)
        for f in D["findings"]:
            self.assertTrue(os.path.exists(os.path.join(ROOT, f["path"])), f["path"])
            self.assertTrue(f["configurations"])
        self.assertTrue(urls)
        for u in urls:
            self.assertTrue(u.startswith(server.SITE + "/") or u.startswith(server.REPO), u)

    def test_notes_are_those_of_the_results_page(self):
        """libs.json carries the notes and findings as the repository has them now (site/gen_libdata.py)."""
        sys.path.insert(0, os.path.join(ROOT, "site"))
        import gen_libdata as gen
        notes, findings = gen.result_notes(), gen.published_findings()
        seen = 0
        for lib in self.D["libs"]:
            for n in lib["notes"]:
                self.assertEqual(n, notes[n["id"]], f"{lib['name']}: note {n['id']} is not the text of RESULTS.md; run site/gen_libdata.py")
                seen += 1
        self.assertTrue(seen)
        self.assertEqual([{k: v for k, v in f.items() if k != "configurations"} for f in self.D["findings"]], list(findings.values()))

    def test_capability_matrix_is_the_page(self):
        """ring_buffer_capabilities says, cell by cell, what site/capability_pages.py puts on capabilities.html."""
        sys.path.insert(0, os.path.join(ROOT, "site"))
        import capability_pages as cp
        ans = self.tool("ring_buffer_capabilities")
        groups = cp.groups(self.D["libs"])
        self.assertEqual([g for g, _ in groups], [l["library"] for l in ans["libraries"]])
        self.assertEqual([k for k, _, _ in cp.READ_COLS], [k for k, _, _ in q.CAP_COLS])
        cells = 0
        for (name, confs), got in zip(groups, ans["libraries"]):
            self.assertEqual(got["page"], server.SITE + "/" + cp.slug(name))
            for k, _, _ in cp.READ_COLS:
                best = min(confs, key=lambda l: cp.ORDER.index(cp.reading_key(l["capabilities"][k], k)))["capabilities"][k]
                self.assertEqual(got[server.CAP_NAMES[k]]["reading"], cp.words(best, k)[1], f"{name} {k}")
                cells += 1
        self.assertEqual(cells, len(groups) * 6)
        # get_ring_buffer has all six readings of every configuration
        for lib in self.D["libs"]:
            c = server._capabilities(lib)
            self.assertTrue(all(c[v] for v in server.CAP_NAMES.values()), lib["name"])

    def test_command_line_call(self):
        p = subprocess.run([sys.executable, SERVER, "--call", "compare_ring_buffers", '{"board": "pico2"}'],
                           capture_output=True, text=True, timeout=60)
        self.assertEqual(p.returncode, 0)
        self.assertEqual(json.loads(p.stdout), self.tool("compare_ring_buffers", {"board": "pico2"}))
        p = subprocess.run([sys.executable, SERVER, "--call", "compare_ring_buffers", '{"board": "x"}'],
                           capture_output=True, text=True, timeout=60)
        self.assertEqual((p.returncode, p.stdout), (2, ""))


class CRCAnswers(unittest.TestCase):
    """The CRC tools: the rows of the page (crcquery.py, tested against site/compare-crc.js), ranges and overlaps."""
    @classmethod
    def setUpClass(cls):
        import crcquery as cq
        cls.cq = cq
        cls.C, _ = cq.load()
        cls.D, cls.prov = q.load()

    def tool(self, name, args=None):
        return server.call_tool(self.D, self.prov, name, args or {})

    def test_compare_crc_is_the_page(self):
        cq = self.cq
        cases = [{}, {"board": "nucleo-h723zg", "cache": "off"}, {"crc": "CRC-8/SMBUS", "board": "pico2", "length": 1024, "offset": 1},
                 {"crc": "CRC-16/IBM-3740", "board": "sam-d20-xpro", "language": "C++", "sort": "flash_bytes", "reverse": True},
                 {"board": "nucleo-g0b1re", "table": "RAM"}, {"class": "table of 256", "sort": "name"},
                 {"weights": {"cycles": 5, "bytes": 5}}, {"board": "nrf5340dk", "cache": "off", "weights": {"cycles": 3, "cycles_per_byte": 3, "bytes": 3}},
                 {"crc": "CRC-8/SMBUS", "weights": {"bytes": 10}, "sort": "ram_bytes"},
                 {"board": "nucleo-g474re", "kind": "library", "weights": {"cycles_per_byte": 10}},
                 {"board": "nucleo-h723zg", "kind": "hardware_unit", "class": "hardware unit"}]
        for args in cases:
            out = self.tool("compare_crc", args)
            url = out["same_view_on_the_site"]
            self.assertTrue(url.startswith(q.SITE_URL + "/compare-crc.html#"), url)
            st = cq.state_from_hash(self.C, url.split("#", 1)[1])
            self.assertEqual(st, server.crc_state_from_args(self.C, args), args)
            view = cq.page_view(self.C, st)
            self.assertEqual([r["name"] for r in out["rows"]], [r[0][0] for r in view["rows"]], args)
            self.assertEqual(out["shown"], view["count"])
            wd = "weights" in args
            self.assertEqual(view["header"][1] == "Score (your weights)", wd)
            for j, (r, cells) in enumerate(zip(out["rows"], view["rows"])):
                want = {"cycles": cells[7 + wd][0], "cycles_per_byte": cells[8 + wd][0]}
                if wd and "score" in r:
                    want["score"] = cells[1][0]
                    self.assertLessEqual(r["score"]["min"], r["score"]["max"])
                    if not st["sort"] and j > 0:
                        self.assertEqual(r["score_not_told_apart_from_the_row_above"], cq.ABOVE_TEXT in cells[1], args)
                self.assertEqual(r["as_on_the_page"], want)
                self.assertLessEqual(r["cycles"]["min"], r["cycles"]["max"])
            self.assertTrue(out["rows"][-1]["reference_baseline_not_a_library"])
            self.assertTrue(all(r.get("record", "").startswith(server.REPO + "records/crc/") for r in out["rows"][:-1]))
            self.assertEqual(bool(view["note"]), view["note"] in out["notes"])

    def test_overlaps_are_those_the_page_marks(self):
        """Choosing a row on the page marks the rows the tool lists in that row's 'overlaps'."""
        cq = self.cq
        for args in ({"board": "nucleo-g474re", "cache": "off"}, {"crc": "CRC-8/SMBUS", "board": "nucleo-h723zg", "cache": "off"}):
            out = self.tool("compare_crc", args)
            st = server.crc_state_from_args(self.C, args)
            for r in out["rows"][:-1]:
                st["row"] = next(c["adapter"] for c in self.C["configurations"] if c["name"] == r["name"])
                view = cq.page_view(self.C, st)
                marked = {"cycles": [x[0][0] for x in view["rows"] if "overlaps" in x[7]],
                          "cycles_per_byte": [x[0][0] for x in view["rows"] if "overlaps" in x[8]]}
                self.assertEqual(marked, r["overlaps"], r["name"])
        # with weights the score column too
        args = {"board": "nucleo-h723zg", "cache": "off", "weights": {"cycles": 5, "cycles_per_byte": 5}}
        out = self.tool("compare_crc", args)
        st = server.crc_state_from_args(self.C, args)
        for r in out["rows"][:-1]:
            st["row"] = next(c["adapter"] for c in self.C["configurations"] if c["name"] == r["name"])
            view = cq.page_view(self.C, st)
            self.assertEqual([x[0][0] for x in view["rows"] if "overlaps" in x[1]], r["overlaps"]["score"], r["name"])

    def test_length_one_has_its_note(self):
        out = self.tool("compare_crc", {"length": 1})
        self.assertIsNone(out["same_view_on_the_site"])
        self.assertIn("Length 1 is not on the page", out["notes"][0])

    def test_list_and_errors(self):
        lst = self.tool("list_crc_configurations")
        hw = [c for c in self.C["configurations"] if c["role"] == "hardware"]
        self.assertEqual(lst["count"], len(self.C["configurations"]) - len(hw))
        self.assertEqual(len(lst["configurations"]), lst["count"])
        self.assertEqual([h["name"] for h in lst["hardware"]["rows"]], [c["name"] for c in hw])
        self.assertEqual(sorted(lst["hardware"]["rows"][2]["boards"]), ["nucleo-g0b1re", "nucleo-g474re", "nucleo-h723zg"])
        for bad in ({"crc": "CRC-64"}, {"length": 17}, {"offset": True}, {"class": "table of 16", "crc": "CRC-8/SMBUS",
                    "board": "pico2", "sort": "cycles"}, {"x": 1}):
            with self.assertRaises(server.ToolError, msg=bad):
                self.tool("compare_crc", bad)

    def test_hardware_row_in_the_table(self):
        """The board's CRC unit (decided 2026-11-26): after the libraries, before the reference, labelled, with a
        score like any row and the smallest value the scores are taken against where it is lowest; kind 'library'
        gives the scores without it; none where the board has no unit."""
        args = {"crc": "CRC-8/SMBUS", "board": "nucleo-g474re", "weights": {"cycles_per_byte": 10}}
        out = self.tool("compare_crc", args)
        hw = [r for r in out["rows"] if r.get("hardware_not_a_library")]
        self.assertEqual([r["name"] for r in hw], ["the board's CRC unit, CRC-8 (our code)"])
        self.assertEqual(hw[0]["note"], "The board's CRC unit, driven by our code; not a library")
        self.assertIsNone(hw[0]["library"])
        self.assertTrue(out["rows"][-1]["reference_baseline_not_a_library"])
        self.assertTrue(all("score" in r for r in out["rows"][:-1]))
        # the unit's 2.2 cycles per byte is the lowest: its score is 100 and the libraries' are relative to it
        self.assertEqual(out["rows"][0], hw[0])
        self.assertGreaterEqual(hw[0]["score"]["max"], 99.99)
        libs = self.tool("compare_crc", dict(args, kind="library"))
        self.assertFalse([r for r in libs["rows"] if r.get("hardware_not_a_library")])
        self.assertGreaterEqual(max(r["score"]["max"] for r in libs["rows"][:-1]), 99.99)
        self.assertLess(max(r["score"]["max"] for r in out["rows"][1:-1]), 50)
        only = self.tool("compare_crc", dict(args, kind="hardware_unit"))
        self.assertEqual([r["name"] for r in only["rows"][:-1]], [hw[0]["name"]])
        # without weights: in list order, after the libraries
        plain = self.tool("compare_crc", {"crc": "CRC-8/SMBUS", "board": "nucleo-g474re"})
        self.assertEqual(plain["rows"][-2]["name"], hw[0]["name"])
        for board, crc in (("nrf5340dk", "CRC-32/ISO-HDLC"), ("sam-d20-xpro", "CRC-16/IBM-3740"), ("pico2", "CRC-8/SMBUS")):
            out = self.tool("compare_crc", {"crc": crc, "board": board})
            self.assertFalse([r for r in out["rows"] if r.get("hardware_not_a_library")], board)
            self.assertTrue(any("libraries only" in n for n in out["notes"]), board)

    def test_ring_buffer_tools_name_the_crc_tools(self):
        tools = {t["name"]: t for t in server.tool_list(self.D)}
        self.assertIn("list_crc_configurations", tools["list_ring_buffers"]["description"])
        self.assertIn("compare_crc", tools["compare_ring_buffers"]["description"])
        self.assertIn("compare_crc", self.tool("about")["project"])


if __name__ == "__main__":
    unittest.main()
