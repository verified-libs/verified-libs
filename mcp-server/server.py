#!/usr/bin/env python3
"""MCP server for the verified-libs comparisons: embedded ring buffers, CRC
calculation, fixed-block memory pools, software timers, Protocol Buffers
encoders and decoders and cryptographic primitives.

Gives an AI agent the comparisons a person gets on
https://verified-libs.org/compare.html (ring buffers),
https://verified-libs.org/compare-crc.html (CRC) and
https://verified-libs.org/compare-pools.html (memory pools) and
https://verified-libs.org/compare-timers.html (software timers) and
https://verified-libs.org/compare-protobuf.html (Protocol Buffers) and
https://verified-libs.org/compare-crypto.html (cryptographic primitives): the same data
(site/data/libs.json, site/data/crc.json, site/data/pools.json,
site/data/timers.json, site/data/protobuf.json and site/data/crypto.json,
fetched as the README's "Install" says), the same filters and the same
order, computed by vlquery.py, crcquery.py, poolsquery.py, timersquery.py and protobufquery.py, ports of the pages' own scripts that are
tested against them. The pools tools are in poolstools.py, the timers tools in
timerstools.py, the Protocol Buffers tools in protobuftools.py, the cryptographic
primitives' in cryptotools.py.

A client gets the short form of an answer (answer(), shortform.py): the full one, which call_tool() computes and the
parity tests compare with the pages, with fields left out.

Transport: stdio (one JSON-RPC 2.0 message per line), as the Model Context
Protocol defines it. Read-only: the server reads the six JSON files at start,
and opens no network connection and no other file.

    python3 mcp-server/server.py                    serve on stdin/stdout
    python3 mcp-server/server.py --data FILE        another libs.json
    python3 mcp-server/server.py --crc-data FILE    another crc.json
    python3 mcp-server/server.py --pools-data FILE  another pools.json
    python3 mcp-server/server.py --timers-data FILE another timers.json
    python3 mcp-server/server.py --protobuf-data FILE another protobuf.json
    python3 mcp-server/server.py --crypto-data FILE another crypto.json
    python3 mcp-server/server.py --call TOOL [JSON] one tool call, result on stdout (no MCP client needed)
    python3 mcp-server/server.py --tools            the tool list as JSON

Python 3.9 or newer, standard library only.
"""
import importlib
import json
import os
import re
import sys
import traceback

import crcquery as cq
import shortform as sf
import vlquery as q

# The kinds whose tools are a module of their own (site/kinds.json "mcp": module, its data loader, the option that
# names another data file, and its tools with the server's helpers each takes), in the registry's order.
KIND_MCP = [k["mcp"] for k in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "site",
                                                          "kinds.json"), encoding="utf-8"))["kinds"]
            if k.get("mcp", {}).get("module")]
KIND_MODULES = [importlib.import_module(m["module"]) for m in KIND_MCP]

SERVER_NAME = "verified-libs"
SERVER_VERSION = "0.36.0"
# What code_bytes holds of a zero-copy interface, in the words of the comparison page ("Code and RAM").
CODE_BYTES_ZERO_COPY = ("Where a row has zero-copy numbers, the code of its zero-copy calls is in these figures too. "
                        "micoring is the exception: its zero-copy interface is a ring type of its own, and its figures "
                        "are of the copy calls alone.")
# Protocol revisions this server answers in. It uses only what all of them
# have (tools over stdio), plus the optional fields each one added.
PROTOCOL_VERSIONS = ["2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05"]

SITE = q.SITE_URL
REPO = "https://github.com/verified-libs/verified-libs/blob/main/"
COI_URL = SITE + "/method.html#conflict-of-interest"
OWNER_NOTE = ("pxq RingBuffer_PackedState is written by Erik Nørskov (pxq.dk), who runs this project. "
              "Say so whenever you mention or recommend it. How the project handles that: " + COI_URL)

INSTRUCTIONS = (
    "Measured results from verified-libs.org for embedded libraries on six Cortex-M boards: cycles, bytes, and tests on the "
    "boards. Six kinds, never compared with each other; each has a list_* and a compare_* tool: ring buffers (FIFO, "
    "circular queue), CRC calculation, fixed-block memory pools, software timers, Protocol Buffers without a heap, "
    "cryptographic primitives (SHA-256, ChaCha20-Poly1305, AES-GCM, AES-CCM).\n"
    "For every kind:\n"
    "1. Turn the user's hard requirements into filters, and pass the board closest to the user's core. Set weights only from "
    "what the user says matters. Without weights there is no ranking: the order is by name, do not present it as one.\n"
    "2. A number is a range over eight placements of the code (ring buffers: a mean, with placement_range where it moves); two "
    "rows differ only where their ranges do not overlap.\n"
    "3. Name the board, the library version and the link to the same view, so the user can check. The numbers hold for "
    "the versions, boards, compiler and flags they name.\n"
    "4. A result is in the class the library's own documentation gives it: never call a library used outside its "
    "documentation failing. 'not tested' is not a result.\n"
    "5. The short answers have every number, range and verdict; 'configuration' gives every field of one library. If you show only some of "
    "the rows, say how many fit. Say that a library states nothing only where an answer says so.\n"
    "Ring buffers: correctness is not part of the score. Answers are in groups: 'clean' (0 errors in the stress tests on "
    "every board tested), 'untested', 'na' (no interrupt use documented: no stress test applies), 'errors', 'supported' (no "
    "result yet): say which group a library is in. A row with 'from_the_tests' has notes or a published finding: read them "
    "with get_ring_buffer before you recommend it. One library, pxq, is written by the project owner "
    "(written_by_project_owner: true): say so whenever you mention it. Call 'about' once for the limits.\n"
    "CRC and pools: the board's CRC unit and our own rows are not libraries. Pool cycles are of one context; use from "
    "interrupts is a series of its own, beside them.\n"
    "Timers: the time is virtual, so nothing says how accurate a timer is.\n"
    "Protocol Buffers: a library is compared only on the messages it claims; give the licence with any recommendation.\n"
    "Cryptographic primitives: known answers, cycles and bytes only. Say that whether the time depends on the data or the "
    "key is not measured, and that the results are not a review of a library's security. Quote a library's words on its "
    "timing as its own. For the ciphers give the direction (seal or open), and say who compares the tag where it is not the "
    "library; for AES, where the tables are and which key length the cycles are for.")

REQUIRE = {   # tool word -> the page's filter
    "zero_stress_errors": ("clean", "0 errors in the stress tests on every board tested"),
    "permissive_license": ("permissive", "MIT, BSD-2-Clause, BSD-3-Clause, Apache-2.0 or CC0-1.0 (one choice of a dual licence is enough)"),
    "block_api": ("block", "a call that moves a block of bytes, measured on the board"),
    "zero_copy_api": ("zc", "has a zero-copy API (what a DMA needs)"),
    "genmc_pass": ("genmc", "passes model checking with GenMC under the C11 memory model (C and C++ libraries built on atomics only)"),
    "contract_pass": ("contract", "passes the one-core contract check"),
}
WEIGHTS = {"push": "push", "pop": "pop", "block": "block", "zero_copy": "dma"}
SORTS = {"name": "name", "score": "score", "license": "license", "language": "lang", "push": "push", "pop": "pop",
         "block": "block", "zero_copy": "dma", "code_size": "size", "stress_errors": "stress"}
CORES = {"any": "", "one": "1", "two": "2"}
MAX_DETAIL = 4
CRC_LENGTHS = [1, 4, 16, 64, 256, 1024]
CRC_SORTS = {"list": "", "name": "name", "flash_bytes": "flash", "ram_bytes": "ram"}
CRC_WEIGHTS = {"cycles": "cyc", "cycles_per_byte": "pb", "bytes": "bytes"}
CRC_KINDS = {"library": "library", "hardware_unit": "hardware"}
CRC_NOTES = [
    "Every number is the range (min, max) over eight placements of the code, first pass. Two rows differ only where "
    "their ranges do not overlap; 'overlaps' names, per number, the rows whose range overlaps this row's (as the page "
    "shows the numbers: whole cycles, cycles per byte to one decimal).",
    "cycles: the mean of 256 calls of one CRC over a message of the given length, in CPU cycles, the first call "
    "included. cycles_per_byte: (mean at 1024 bytes - mean at 256 bytes) / 768 at the given offset.",
    "The rows are the libraries by name, then the board's CRC unit (or sorted by name, flash or RAM bytes): this is not a ranking.",
    "flash_bytes: the table in flash and the code at -O2 for the board's core; ram_bytes: the table in RAM. A table "
    "'RAM (copied at start by the image)' is a library's table moved to RAM by our build: it counts in both.",
    "A row with hardware_not_a_library is the board's CRC unit, driven by our code: it is not a library. It is a row of "
    "the same table, after the libraries; with weights it is scored like any row, and where its value is the lowest the "
    "scores are relative to it. kind 'library' leaves it out. Its bytes are our adapter code only (no table). On the "
    "Pico 2 the unit is a DMA transfer with the sniffer, and the CPU waits for it; for CRC-32 on the STM32 unit the "
    "final XOR is in our code. Boards without such a unit (nRF5340 DK, SAM D20; Pico 2 for CRC-8) have no such row.",
    "The reference (baseline) is the bitwise algorithm from the catalogue's parameters, timed in the same images; it "
    "is not a library.",
    "The second pass and the minimum, maximum and first call of each scenario are in the record of each row.",
]
_CRC = {}


def crc_data(path=None):
    """The CRC data (site/data/crc.json), read once: (data, provenance)."""
    if "data" not in _CRC or path:
        _CRC["data"] = cq.load(path)
    return _CRC["data"]


class ToolError(Exception):
    """A problem with the arguments: goes back to the model as text it can act on."""


# --- Tool definitions ---------------------------------------------------------

def tool_list(D, version=PROTOCOL_VERSIONS[0]):
    C = crc_data()[0]
    tools = [
        {
            "name": "about",
            "title": "About the comparison",
            "description": "What verified-libs measures and how to read it: the tests, the boards, the limits, the conflict of interest, the "
                           "licence of the data. Call it once before you draw conclusions.",
            "inputSchema": {"type": "object", "additionalProperties": False},
        },
        {
            "name": "list_ring_buffers",
            "title": "List the ring buffers",
            "description": f"The {len(D['libs'])} tested ring buffer configurations by name: language, licence, documented "
                           "producer/consumer modes, group in the interrupt stress test. No speeds. For CRC: "
                           "list_crc_configurations.",
            "inputSchema": {"type": "object", "additionalProperties": False},
        },
        {
            "name": "compare_ring_buffers",
            "title": "Compare ring buffers",
            "description": "Ring buffers on one board (verified-libs.org/compare.html): every configuration that meets the "
                           "requirements, in groups by its stress test, with speeds in CPU cycles, code size, stress, "
                           "model-checking and contract-check results. Weights rank by speed only: 100 x sum(weight x "
                           "fastest / value) / sum(weights). For CRC: compare_crc.",
            "inputSchema": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "board": {"type": "string"},
                    "topology": {"type": "string", "enum": ["any"] + q.TOPOS, "default": "any",
                                 "description": "'any' and 'SPSC' show one-producer-one-consumer speeds; MPSC, SPMC and MPMC keep the "
                                                "libraries that document the mode, with its speeds (timed without contention)."},
                    "cores": {"type": "string", "enum": list(CORES), "default": "any",
                              "description": "'two' keeps the configurations documented for two cores at the same time (nRF5340 and Pico 2 "
                                             "only; none on a one-core board). 'one' hides nothing."},
                    "language": {"type": "string", "enum": ["any"] + q.LANGS, "default": "any"},
                    "require": {"type": "array", "uniqueItems": True, "items": {"type": "string", "enum": list(REQUIRE)},
                                "description": "A configuration that fails one is left out. "
                                               + "; ".join(f"{k}: {v[1]}" for k, v in REQUIRE.items()) + "."},
                    "include_single_context": {"type": "boolean", "default": False,
                                               "description": "Also the variants for a single context (no interrupt on the other side)."},
                    "weights": {"type": "object", "additionalProperties": False,
                                "properties": {k: {"type": "integer", "minimum": 0, "maximum": 10} for k in WEIGHTS},
                                "description": "0 (ignore) to 10: push and pop of one byte, a 64-byte block, a zero-copy (DMA) transfer. "
                                               "Leave out for no ranking."},
                    "sort": {"type": "string", "enum": list(SORTS),
                             "description": "Inside each group. Default: score with weights, else name."},
                    "reverse": {"type": "boolean", "default": False,
                                "description": "The default is ascending; for score, highest first."},
                },
            },
        },
        {
            "name": "get_ring_buffer",
            "title": "One ring buffer on every board",
            "description": "Everything of one ring buffer configuration: speeds, code size and stress results on each board and in each "
                           "documented mode, model checking, the contract check, notes and published findings, and what its "
                           "documentation offers (two cores, several producers or consumers, overwrite when full, blocking or async "
                           "calls, element types, zero-copy), with file and line. "
                           f"Any case; a part of the name is enough (up to {MAX_DETAIL} matches).",
            "inputSchema": {
                "type": "object", "additionalProperties": False, "required": ["name"],
                "properties": {"name": {"type": "string", "description": "A name from list_ring_buffers, or a part of one, e.g. 'lwrb' or 'micoring'."}},
            },
        },
        {
            "name": "ring_buffer_capabilities",
            "title": "What each ring buffer library documents",
            "description": "What each ring buffer library's documentation offers (two cores, several producers or consumers, "
                           "overwrite when full, blocking or async calls, element types beyond bytes, zero-copy), and whether it is tested "
                           "and timed here, tested only, not measured, only with the application's own lock, no, or not stated. For file and "
                           "line: get_ring_buffer.",
            "inputSchema": {"type": "object", "additionalProperties": False},
        },
        {
            "name": "list_findings",
            "title": "Published findings",
            "description": "The defects the tests found, as published on verified-libs.org/findings.html: what was wrong, versions "
                           "affected, where fixed, the version compared here. Findings still under the notice period are not listed.",
            "inputSchema": {"type": "object", "additionalProperties": False},
        },
        {
            "name": "list_crc_configurations",
            "title": "List the CRC configurations",
            "description": f"The {sum(1 for c in C['configurations'] if c.get('role') != 'hardware')} tested "
                           "CRC configurations (one library, one CRC, one way of computing it): language, CRC, class (bitwise, table of 16 "
                           "or 256, slicing by 4, ...), where the table lies; and the boards' CRC units (not libraries). No numbers.",
            "inputSchema": {"type": "object", "additionalProperties": False},
        },
        {
            "name": "compare_crc",
            "title": "Compare CRC configurations",
            "description": "One CRC on one board (verified-libs.org/compare-crc.html): cycles of one call and per byte, flash and RAM "
                           "bytes, by library name; then the board's CRC unit where it was measured (our code, not a library) and our "
                           "bitwise reference. 'overlaps' names the rows not told apart.",
            "inputSchema": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "crc": {"type": "string", "enum": C["crcs"], "description": f"Default: {C['crcs'][0]}."},
                    "board": {"type": "string"},
                    "length": {"type": "integer", "enum": CRC_LENGTHS, "default": 16,
                               "description": "Message length in bytes."},
                    "offset": {"type": "integer", "enum": [0, 1], "default": 0,
                               "description": "The message starts at an 8-byte boundary (0) or one byte after it (1)."},
                    "cache": {"type": "string", "enum": ["on", "off"], "default": "on"},
                    "language": {"type": "string", "enum": ["any"] + cq.LANGS, "default": "any"},
                    "class": {"type": "string", "enum": ["any"] + sorted({c["class"] for c in C["configurations"]}),
                              "default": "any"},
                    "table": {"type": "string", "enum": ["any"] + cq.TABLES, "default": "any",
                              "description": "Where the table lies."},
                    "kind": {"type": "string", "enum": ["any"] + list(CRC_KINDS), "default": "any",
                             "description": "'hardware_unit': the board's CRC unit, not a library; 'library' leaves it out, also of the scores."},
                    "weights": {"type": "object", "additionalProperties": False,
                                "properties": {k: {"type": "integer", "minimum": 0, "maximum": 10} for k in CRC_WEIGHTS},
                                "description": "0 (ignore) to 10; bytes: flash and RAM together. Rows then get a score range and are "
                                               "ordered by its highest end. Leave out for no ranking."},
                    "sort": {"type": "string", "enum": list(CRC_SORTS), "default": "list",
                             "description": "'list': by name, or with weights by score; the others override the score order. Cycles are "
                                            "ranges and not sorted."},
                    "reverse": {"type": "boolean", "default": False},
                },
            },
        },
    ] + [d for m in KIND_MODULES for d in m.tool_defs()]
    # the board argument in one text for every tool: no enum, since a client that checks one would refuse the other spelling
    cores = [re.search(r"Cortex-[^)]*", b["core"]) for b in D["boards"]]
    board_text = ("One of " + ", ".join(b["id"] + (f" ({c[0]})" if c else "") for b, c in zip(D["boards"], cores)) + ", or its full name, any case. Default: "
                  + D["boards"][0]["id"] + ".")
    for t in tools:
        p = t["inputSchema"].setdefault("properties", {}) if t["name"] in sf.KEEP else t["inputSchema"].get("properties", {})
        if "board" in p and "description" not in p["board"]:
            p["board"]["description"] = board_text + p["board"].pop("more", "")
        if t["name"] in sf.KEEP:
            p["configuration"] = {"type": "string", "description": "Only this one, in full: a name or a part of one."
                                  + p.get("configuration", {}).get("more", "")}
            p["detail"] = {"type": "string", "enum": ["short", "full"], "default": "short",
                           "description": "'short' has every number, range and verdict. 'full' adds the records, dates, quotes and test sets "
                                          "of every row, up to 240,000 characters: name a 'configuration' instead."}
    for t in tools:
        if version < "2025-06-18":
            del t["title"]
        if version >= "2025-03-26":
            t["annotations"] = {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False}
    return tools


# --- Tool results -------------------------------------------------------------

def _cycles(s):
    """Speeds of one configuration on one board, absent metrics left out."""
    names = [("push", "push", q.num), ("pop", "pop", q.num), ("block", "block_per_byte", q.dec1),
             ("dma_w", "zero_copy_write", q.num), ("dma_r", "zero_copy_read", q.num)]
    out = {new: s[old] for old, new, _ in names if s.get(old)}
    rng = {}
    for old, new, fmt in names:
        r = (s.get("range") or {}).get(old)
        # As the page: the range is given where it moves the number at the precision shown.
        if s.get(old) and r and fmt(r[0]) != fmt(r[1]):
            rng[new] = r
    if rng:
        out["placement_range"] = rng
    return out or None


def _reading(r):
    """A reading of site/data/capabilities.json as an answer: what the documentation offers, and where."""
    if not r:
        return None
    o = {"value": r["value"], "where": r["where"]}
    if r["value"] == "no" and r.get("by") == "calls":   # our reading of its calls, not a sentence of its documentation
        o["means"] = "our reading of its calls: " + r["text"]
        return o
    if r["value"] == "with the application's lock":   # not a form of the library
        o["means"] = "no: its documentation gives it only with the application's own lock around the calls"
        o["the_application_s_lock"] = r["config"]
        return o
    for k in ("config", "row", "quote", "text", "tested"):
        if r.get(k):
            o[{"config": "configuration", "row": "measured_as_row"}.get(k, k)] = r[k]
    if r.get("modes"):
        o["measured_in"] = "the producer/consumer modes of this row (other_modes)"
    if r.get("timed"):
        o["timed"] = True
    if r.get("form"):
        o["timed_as"] = ("a configuration of its own (" + r["form"] + ", benchmark version 2): compare_ring_buffers with "
                         "cores '2' shows its numbers in this library's row")
    if r.get("result"):
        o["result"] = dict(r["result"], speed="see timed_as" if r.get("form") else "not measured")
    if r["value"] == "another configuration" and not r.get("row") and not r.get("modes") and not r.get("result"):
        o["measured"] = False
    return o


def _capabilities(lib):
    c = lib.get("capabilities") or {}
    return {"two_cores": _reading(c.get("two_cores")),
            "more_than_one_producer_or_consumer": _reading(c.get("several")),
            "overwrite_when_full": _reading(c.get("overwrite")),
            "blocking_or_async_calls": _reading(c.get("blocking")),
            "element_types_beyond_bytes": _reading(c.get("element_types")),
            "zero_copy": _reading(c.get("zero_copy"))}


CAP_NAMES = {"two_cores": "two_cores", "several": "more_than_one_producer_or_consumer", "overwrite": "overwrite_when_full",
             "blocking": "blocking_or_async_calls", "element_types": "element_types_beyond_bytes", "zero_copy": "zero_copy"}


def tool_capabilities(D, prov, args):
    _check_args(args, [])
    libs = []
    for name, confs, cells in q.cap_matrix(D):
        o = {"library": name, "configurations": [l["name"] for l in confs], "page": SITE + "/" + q.cap_slug(name),
             "written_by_project_owner": any(l.get("own") for l in confs)}
        for k, _, _ in q.CAP_COLS:
            key, words, frm = cells[k]
            o[CAP_NAMES[k]] = dict({"reading": words}, **({"from": frm} if len(confs) > 1 else {}))
        libs.append(o)
    return {
        "what": "The capability matrix of " + SITE + "/capabilities.html: for each ring buffer library, what its own "
                "documentation offers, read at the version tested, and how much of it was tested or timed here. One "
                "entry per library, in name order; there is no ranking. A library with more than one configuration "
                "shows the furthest any of them goes ('from' names that configuration); get_ring_buffer has every "
                "configuration's readings with file and line.",
        "questions": {CAP_NAMES[k]: t for k, _, t in q.CAP_COLS},
        "readings": [q.CAP_MEANING[k] for k in q.CAP_ORDER] + [
            "a 'no' that is our reading of the calls, not a sentence of the documentation, says what the calls do "
            "(e.g. 'its calls take bytes only', 'its calls return at once')"],
        "libraries": libs,
        "method": SITE + "/method.html#capabilities",
        "conflict_of_interest": OWNER_NOTE,
        "data": prov,
    }


def _url(path, D):
    """A file of the repository as the address to give a reader: its page on the website where it
    has one (site/build.py: every report, every published finding), or else the file in the repository."""
    m = re.match(r"^reports/([^/]+)\.md$", path)
    if m:
        return SITE + "/report-" + m.group(1) + ".html"
    m = re.match(r"^verify/findings/([^/]+)/README\.md$", path)
    if m and any(f["id"] == m.group(1) for f in D.get("findings", [])):
        return SITE + "/finding-" + m.group(1) + ".html"
    return REPO + path


def _more(lib):
    """One line in a table row when the tests have something to say that is not a number."""
    n, f = len(lib.get("notes") or []), len(lib.get("findings") or [])
    parts = ([f"{f} published finding" + ("s" if f > 1 else "")] if f else []) + ([f"{n} note" + ("s" if n > 1 else "")] if n else [])
    return " and ".join(parts) + ": call get_ring_buffer for the text" if parts else None


def _finding(D, f):
    o = {k: v for k, v in f.items() if k not in ("id", "path", "configurations", "in_the_comparison")}
    o["version_in_the_comparison"] = {
        lib["name"]: " ".join(x for x in (lib.get("version"), "commit " + lib["commit"]) if x)
        for lib in D["libs"] if lib["name"] in f["configurations"]}
    o["version_in_the_comparison"].update(f.get("in_the_comparison", {}))   # a finding of another kind (its "kind")
    o["report"] = _url(f["path"], D)
    return o


def _result_notes(D, lib):
    out = []
    for n in lib.get("notes") or []:
        if not n.get("id"):   # the configuration's own note: _detail gives it as notes_of_this_configuration
            continue
        o = {"text": n["text"]}
        if n["links"]:
            o["links"] = {x["text"]: x.get("url") or _url(x["path"], D) for x in n["links"]}
        out.append(o)
    return out


def _cell(D, lib, test, board, mode, cores):
    """One cell of the page as an answer, by the page's one rule: the configuration's result file (its numbers, date,
    tools and file), "not tested" where its use file declares the test and there is no result, "not applicable"
    where it does not declare it."""
    if not q.declared(lib, test, mode, cores):
        return "not applicable"
    r = q.result(lib, test, board, mode, cores)
    if not r:
        return "not tested"
    o = {k: r[k] for k in ("runs", "errors", "runs_with_errors", "starved", "verdict", "trials", "executions", "block",
                           "order_check") if r.get(k) is not None}
    o.update({"date": r.get("date"), "tools": r.get("tools"), "file": REPO + r["file"]})
    if r.get("joined"):   # an ISR cell of campaigns of one date: the others' result files, as the page names them
        o["joined"] = [{"date": j["date"], "tools": j["tools"], "file": REPO + j["file"]} for j in r["joined"]]
    if r.get("records_in_release") is False:
        o["records"] = "the runs' records are not in this release"
    return o


def _use(lib):
    u = lib["use"]
    return {"modes": [m for m in q.TOPOS if q.declares_mode(lib, m)], "cores": [int(c) for c in ("1", "2") if (u.get("cores") or {}).get(c)],
            "interrupt_use": bool(u.get("interrupts")), "concurrent_use": bool(u.get("concurrent")),
            "zero_copy": bool(u.get("zero_copy")),
            "where": {k: v for k, v in (("modes", u.get("modes")), ("cores", u.get("cores")), ("interrupts", u.get("interrupts")),
                                        ("concurrent", u.get("concurrent")), ("not_for_interrupts", u.get("interrupts_not")))
                      if v},
            "quote": u.get("quotes") or {}}


def _cells(D, lib, board, topo=""):
    """the row's cells on one board, as the page has them: each declared mode (with a mode chosen (topo), that mode
    only); the two-core cell on a board with two cores only"""
    st = {"board": board, "topo": topo, "cores": ""}
    two = (q.stress_items(lib, st, ["isr", "two-irq"], 2) if q.board_cores(D, st) >= 2 else [])
    return {"isr_stress_this_board": _cell(D, lib, "isr", board, "SPSC", 1),
            "two_interrupts_this_board": {m: _cell(D, lib, t, board, m, 1) for t, _, m, _, _ in q.stress_items(lib, st, ["two-irq"], 1)}
            or "not applicable",
            "two_cores_this_board": {m: _cell(D, lib, t, board, m, 2) for t, _, m, _, _ in two} or "not applicable",
            "genmc": {m: _cell(D, lib, "genmc", None, m, 1) for m in q.TOPOS if q.declares_mode(lib, m)} or "not applicable",
            "one_core_contract": _cell(D, lib, "contract", None, None, 1)}


def _row(D, st, r):
    lib = r["lib"]
    o = {"name": lib["name"], "version": lib.get("version"), "commit": lib["commit"], "url": lib["url"],
         "language": lib["lang"], "license": lib["license"],
         "written_by_project_owner": bool(lib.get("own")),
         "stress_group": r["state"]}
    if q.weighted(st):
        o["score"] = round(r["score"], 1)
        if r["missing"]:
            o["score_counts_zero_for"] = r["missing"]
    o["cycles"] = _cycles(r["s"])
    o["code_bytes"] = {k: r["z"][k] for k in ("flash", "ram", "heap") if k in r["z"]} if r["z"] else None
    o["declared_use"] = _use(lib)
    o.update(_cells(D, lib, st["board"], st["topo"]))
    more = _more(lib)
    if more:
        o["from_the_tests"] = more
    return o


def _board(b, series="2"):
    """A board as the answers name it. The speeds of benchmark version 2 (the site's) carry the clock of their records
    and their method version (site/series_info.py, through libs.json); version 1's the clock of its record."""
    b2 = b.get("bench2") if series == "2" else None
    o = {"id": b["id"], "name": b["name"], "core": b["core"], "clock_mhz": b2["clock_mhz"] if b2 and "clock_mhz" in b2 else b["clock_mhz"]}
    if b2 and "method_version" in b2:
        o["method"] = {"version": b2["method_version"], "text": b2["method_text"],
                       "archived_series": [{"name": a["name"], "public_commit": a["public_commit"], "url": a["url"]}
                                           for a in b2["archived"]]}
    return o


def _check_args(args, allowed):
    unknown = sorted(set(args) - set(allowed))
    if unknown:
        raise ToolError(f"Unknown argument(s): {', '.join(unknown)}. Allowed: {', '.join(allowed) or 'none'}.")


def _choice(args, key, choices, default):
    v = args.get(key, default)
    if not isinstance(v, str) or v not in choices:
        raise ToolError(f"'{key}' must be one of: {', '.join(choices)}. Got {json.dumps(v)}.")
    return v


def _flag(args, key):
    v = args.get(key, False)
    if not isinstance(v, bool):
        raise ToolError(f"'{key}' must be true or false. Got {json.dumps(v)}.")
    return v


def state_from_args(D, args):
    """The page's state for a compare_ring_buffers call. Raises ToolError on a bad argument."""
    _check_args(args, ["board", "topology", "cores", "language", "require", "include_single_context", "weights", "sort", "reverse"])
    st = q.default_state(D)
    boards = [b["id"] for b in D["boards"]]
    st["board"] = _choice(args, "board", boards, boards[0])
    topo = _choice(args, "topology", ["any"] + q.TOPOS, "any")
    st["topo"] = "" if topo == "any" else topo
    st["cores"] = CORES[_choice(args, "cores", list(CORES), "any")]
    lang = _choice(args, "language", ["any"] + q.LANGS, "any")
    st["lang"] = "" if lang == "any" else lang
    req = args.get("require", [])
    if not isinstance(req, list) or any(not isinstance(x, str) or x not in REQUIRE for x in req):
        raise ToolError(f"'require' must be a list of: {', '.join(REQUIRE)}. Got {json.dumps(req)}.")
    for x in req:
        st["f"][REQUIRE[x][0]] = True
    st["f"]["nosingle"] = not _flag(args, "include_single_context")
    w = args.get("weights", {})
    if not isinstance(w, dict):
        raise ToolError("'weights' must be an object, e.g. {\"push\": 5, \"pop\": 5}.")
    _check_args(w, list(WEIGHTS))
    for k, v in w.items():
        if isinstance(v, bool) or not isinstance(v, int) or not 0 <= v <= 10:
            raise ToolError(f"Weight '{k}' must be a whole number from 0 to 10. Got {json.dumps(v)}.")
        st["w"][WEIGHTS[k]] = v
    sort = _choice(args, "sort", list(SORTS), "score" if q.weighted(st) else "name")
    if sort == "score" and not q.weighted(st):
        raise ToolError("Sorting by score needs weights: there is no score, and no ranking, without them. "
                        "Give 'weights', or sort by another column.")
    st["sort"] = SORTS[sort]
    st["dir"] = -1 if _flag(args, "reverse") else 1
    return st


def shown_text(D, st, n):
    """how many configurations a view shows and what became of the others, with the argument that brings some of them back
    (the page's own line names its box: vlquery.py count_text)"""
    if st["cores"] and q.board_cores(D, st) < int(st["cores"]):
        return "This board has one core: cores 'two' keeps nothing."
    off = sum(1 for lib in D["libs"] if not q.on_board(lib, st))
    single = sum(1 for lib in D["libs"] if q.keep(D, lib, dict(st, f=dict(st["f"], nosingle=False)))) - n if st["f"].get("nosingle") else 0
    rest = len(D["libs"]) - n - off - single
    out = ([f"{single} for a single context, no interrupt use documented (include_single_context: true shows them)"] if single else []) + (
        [f"{off} not declared for this board"] if off else []) + ([f"{rest} by the filters given"] if rest else [])
    return f"{n} of {len(D['libs'])} configurations shown" + (". Left out: " + "; ".join(out) if out else "") + "."


def tool_compare(D, prov, args):
    st = state_from_args(D, args)
    rs = q.compare(D, st)
    mode, w = q.mp_mode(st), q.weighted(st)
    out = {"board": _board(q.board_of(D, st), st.get("series", "2"))}
    if "board" not in args:
        out["board_note"] = ("No board was given, so these are the numbers of the first board. Speeds and even the "
                             "order differ between cores: pass the board closest to the user's. Boards: " +
                             ", ".join(f"{b['id']} ({b['core']})" for b in D["boards"]) + ".")
    out["shown"] = shown_text(D, st, len(rs))
    if w:
        best = q.fastest(D, st)
        used = {k: st["w"][m] for k, m in WEIGHTS.items() if st["w"][m]}
        out["ranking"] = {
            "by": "the caller's weights, speed only" if st["sort"] == "score" else
                  "none: weights were given but the rows are sorted by another column",
            "weights": used,
            "score": "100 x sum(weight x fastest / value) / sum(weights). 'fastest' is the lowest value among the "
                     "configurations shown on this board. A speed the configuration does not have counts as 0. The score "
                     "says nothing about correctness, code size or licence.",
            "fastest_cycles": {k: best.get(m) for k, m in WEIGHTS.items() if st["w"][m]},
        }
    else:
        out["ranking"] = "none: no weights were given. The order inside each group is the sort column, not a recommendation."
    out["groups"] = {g: sum(1 for r in rs if r["state"] == g) for g in q.GROUP}
    out["group_meaning"] = dict({g: q.group_text(st, g) for g in q.GROUP},
                                order="always " + ", then ".join(q.GROUP) + ", whatever the sort")
    out["cell_meaning"] = ("every cell is the configuration's own result file of that test, board and mode (its numbers, "
                           "date, tools and file); 'not tested' where its documentation declares the use and there is no "
                           "result yet; 'not applicable' where its documentation does not declare it")
    out["rows"] = [_row(D, st, r) for r in rs]
    if any(r["lib"].get("own") for r in rs):
        out["conflict_of_interest"] = OWNER_NOTE
    if not rs:
        out["no_rows"] = "No configuration meets all the requirements. Drop one, or call list_ring_buffers to see what exists."
    out["units"] = ("cycles: CPU cycles per call on this board, lower is faster; block_per_byte: cycles per byte of a "
                    "64-byte block; zero_copy_*: cycles per transfer, whatever its length. A speed that is absent was not "
                    "measured: the library has no such call. placement_range: lowest and highest mean with the code at "
                    "eight positions in memory; differences inside it mean nothing. code_bytes: flash and RAM the "
                    "configuration adds. " + CODE_BYTES_ZERO_COPY)
    out["sources"] = q.source_text(D, st)
    out["same_view_on_the_site"] = q.view_url(st)
    out["data"] = prov
    return out


def _find(D, name):
    key = name.strip().lower()
    if not key:
        raise ToolError("'name' is empty. Call list_ring_buffers for the names.")
    exact = [lib for lib in D["libs"] if key in (lib["name"].lower(), lib["record_name"].lower())]
    return exact or [lib for lib in D["libs"] if key in lib["name"].lower()]


def _detail(D, lib):
    o = {"name": lib["name"], "version": lib.get("version"), "commit": lib["commit"], "url": lib["url"],
         "language": lib["lang"], "license": lib["license"],
         "permissive_license": any(q.PERMISSIVE.match(x) for x in lib["license"].split(" OR ")),
         "written_by_project_owner": bool(lib.get("own"))}
    if lib.get("own"):
        o["conflict_of_interest"] = OWNER_NOTE
    o["declared_use"] = _use(lib)
    found = [_finding(D, f) for f in D.get("findings", []) if f["id"] in (lib.get("findings") or [])]
    if found:
        o["published_findings"] = found
    said = _result_notes(D, lib)
    if said:
        o["notes_from_the_results_page"] = said
    own = [{"text": n["text"], "source": n["where"]} for n in lib.get("notes") or [] if not n.get("id")]
    if own:
        o["notes_of_this_configuration"] = own
    o["stress_group"] = q.state_of(lib)
    if lib.get("capabilities"):
        o["capabilities"] = _capabilities(lib)
        o["also_offers_not_measured"] = lib.get("also_offers") or []
    boards = [b["id"] for b in D["boards"] if any(x["id"] == b["id"] for x in lib["use"].get("boards") or [])]
    o["per_board"] = {b: dict({"cycles": _cycles(q.result(lib, "speed", b, None, 1) or {}),
                               "code_bytes": {k: v for k, v in (q.result(lib, "size", b, None, 1) or {}).items()
                                              if k in ("flash", "ram", "heap")} or None},
                              **{k: v for k, v in _cells(D, lib, b).items() if k not in ("genmc", "one_core_contract")})
                      for b in boards}
    c = _cells(D, lib, boards[0] if boards else "")
    o["genmc"], o["one_core_contract"] = c["genmc"], c["one_core_contract"]
    return o


def tool_get(D, prov, args):
    _check_args(args, ["name"])
    name = args.get("name")
    if not isinstance(name, str):
        raise ToolError("'name' is required: a name from list_ring_buffers, or a part of one.")
    found = _find(D, name)
    if not found:
        raise ToolError(f"No configuration matches {json.dumps(name)}. The names: " + "; ".join(lib["name"] for lib in D["libs"]) + ".")
    if len(found) > MAX_DETAIL:
        raise ToolError(f"{len(found)} configurations match {json.dumps(name)}; be more specific: " + "; ".join(lib["name"] for lib in found) + ".")
    return {
        "configurations": [_detail(D, lib) for lib in found],
        "boards": [_board(b) for b in D["boards"]],
        "units": "cycles: CPU cycles per call, lower is faster; block_per_byte: per byte of a 64-byte block; zero_copy_*: per "
                 "transfer. placement_range: lowest and highest mean with the code at eight positions in memory. code bytes: "
                 "flash and RAM added. " + CODE_BYTES_ZERO_COPY + " A board or speed that is absent was not measured.",
        "more": {"results": SITE + "/results.html", "method": SITE + "/method.html",
                 "notes_per_library": SITE + "/results.html#notes-per-library", "findings": SITE + "/findings.html"},
        "data": prov,
    }


def tool_list_libs(D, prov, args):
    _check_args(args, [])
    libs = []
    for lib in D["libs"]:
        o = {"name": lib["name"], "language": lib["lang"], "license": lib["license"],
             "modes": [m for m in q.TOPOS if q.declares_mode(lib, m)],
             "cores": [int(c) for c in ("1", "2") if q.declares_cores(lib, c)],
             "interrupt_use": q.interrupts(lib),
             "stress_group": q.state_of(lib),
             "written_by_project_owner": bool(lib.get("own"))}
        o["boards"] = [b["id"] for b in lib["use"].get("boards") or []]
        more = _more(lib)
        if more:
            o["from_the_tests"] = more
        libs.append(o)
    return {
        "count": len(libs),
        "what": "Configurations, not libraries: a library tested in two set-ups has two rows. In name order; this is not a ranking.",
        "group_meaning": dict(q.GROUP_TEXT),
        "configurations": libs,
        "conflict_of_interest": OWNER_NOTE,
        "data": prov,
    }


def tool_findings(D, prov, args):
    _check_args(args, [])
    found = [_finding(D, f) for f in D.get("findings", [])]
    return {
        "count": len(found),
        "what": "Defects found in libraries by the tests, as published on " + SITE + "/findings.html. Each was reported "
                "to the maintainer first; details are published after 90 days or when the maintainer agrees. Findings "
                "still under that notice period are not listed.",
        "reading": "A finding names the versions affected. Compare 'affected' and 'fixed_in' with "
                   "'version_in_the_comparison' before you hold a finding against a library: the numbers of the "
                   "comparison are those of the version named there.",
        "findings": found,
        "data": prov,
    }


def tool_about(D, prov, args):
    _check_args(args, [])
    langs = sorted({lib["lang"] for lib in D["libs"]})
    boards = []
    for b in D["boards"]:
        o = _board(b)
        o["speed_records"] = b["bench2"]["records"]
        o["compiler"] = b["bench2"]["compiler"] + " " + b["bench2"]["opt"]
        boards.append(o)
    c = D.get("contract") or {}
    return {
        "project": "verified-libs (" + SITE + "): an open registry of specialist libraries, measured on real hardware, "
                   "stress-tested with a negative control that must be caught, and model-checked where the library promises "
                   "lock-free concurrency. Everything can be reproduced from the repository. Six kinds of library so "
                   "far: embedded ring buffers (interrupt or DMA to main loop on Cortex-M; the tools *_ring_buffer*), "
                   "CRC calculation (the tools list_crc_configurations and compare_crc), fixed-block memory pools "
                   "(the tools list_pool_configurations and compare_pools; cycles measured in one context, use from "
                   "interrupts tested in a series of its own), software timers (the tools list_timer_configurations "
                   "and compare_timers; an interrupt at every cycle of a start or a stop, each point classed from the "
                   "library's own documentation), Protocol Buffers encoders and decoders (the tools "
                   "list_protobuf_configurations and compare_protobuf) and cryptographic primitives (software SHA-256, ChaCha20-Poly1305, AES-GCM and AES-CCM; the "
                   "tools list_crypto_configurations and compare_crypto). The rest of this answer is about the ring buffers; for CRC see " + SITE +
                   "/method-crc.html, for the memory pools " + SITE + "/method-pools.html, for the software timers "
                   + SITE + "/method-timers.html, for Protocol Buffers " + SITE + "/method-protobuf.html, for the "
                   "cryptographic primitives " + SITE + "/method-crypto.html.",
        "compared": f"{len(D['libs'])} configurations of ring buffer libraries in {', '.join(langs)}, on {len(D['boards'])} boards. "
                    "A configuration is a library set up one way; some libraries have two or more.",
        "tests": {
            "speed": "CPU cycles per call on each board, code in flash: push and pop of one byte, a 64-byte block (per byte), "
                     "and the zero-copy calls a DMA would use (per transfer). Built at eight code placements; where that moves "
                     "a number, the range is given. " + SITE + "/method.html#benchmark",
            "isr_stress": "One side in an interrupt, the other in the main loop, hours per board. A run counts only if "
                          "a deliberately broken buffer (the negative control) is caught in it. " + SITE + "/method.html#isr-stress-test",
            "two_cores": "The same tests with the two sides on a board's two cores (the nRF5340, the Pico 2), shown on that board. A verdict only where the "
                         "library's documentation names threads or cores; a configuration built on atomics whose "
                         "documentation is silent or names one core shows its result as observed, and a single-core "
                         "design is shown as such, not as failing.",
            "genmc": "Model checking with GenMC under the C11 memory model, for C and C++ libraries built on atomics. Not "
                     "applicable to Rust or to libraries that rely on one core. " + SITE + "/method.html#model-checking",
            "one_core_contract": "The library's calls run on the lab host with the interrupt's call made at every instruction of "
                                 "the main loop's call, and in a second pass at every pair of instructions" + (f" (up to {c['interrupts_per_call']} interrupts per call, {c['trials']} trials, run of {c['date']})" if c else "") +
                                 ". The same for every board. " + SITE + "/method.html#one-core-contract-check",
            "other_modes": "A configuration for several producers or consumers (MPSC, SPMC, MPMC) is a row of its own, timed "
                           "one caller at a time (the cost of its protection, not throughput under contention), and "
                           "stress-tested with two interrupts at different priorities in the modes its documentation "
                           "declares: two_interrupts_this_board.",
        },
        "how_to_read": [
            "There is no ranking by the project. A ranking exists only when the caller gives weights, and it is about speed only.",
            "Correctness is not a weight: every table is in groups, first the configurations with 0 errors in the stress "
            "tests on every board tested, then those not stress-tested yet, those without documented interrupt use (no "
            "stress test applies), those with errors, and those supported but not tested.",
            "Every cell is the configuration's own result file; 'not tested' where its documentation declares the use and "
            "there is no result; 'not applicable' where its documentation does not declare it.",
            "Lower cycles are faster. Differences inside the placement range mean nothing.",
        ],
        "limits": [
            "A result holds for the library version, board, core, clock, compiler and flags it names. Another compiler, "
            "optimisation level or core can change the speeds and their order.",
            "0 errors in a stress test is not a proof of correctness: it says that the runs made did not catch a defect.",
            "The contract check does not judge two cores or what a compiler for the target makes of the code; GenMC judges "
            "only code built on C11 or C++ atomics.",
            "No result has been repeated outside the project yet. " + SITE + "/repeats.html shows how to repeat one.",
            "Not every ring buffer library is here, and some things are not covered yet: " + SITE + "/results.html#not-covered-yet",
        ],
        "conflict_of_interest": OWNER_NOTE + " It is licensed GPL-3.0 or commercially. It goes through every test the "
                                "others do, and no test is changed to suit it. No result has been repeated outside the project "
                                "yet, pxq's included; because the owner has both a library and this comparison, pxq needs more "
                                "outside repetitions than the others before its results count as equally certain.",
        "boards": boards,
        "links": {"compare": SITE + "/compare.html", "results": SITE + "/results.html", "method": SITE + "/method.html",
                  "findings": SITE + "/findings.html", "repository": "https://github.com/verified-libs/verified-libs"},
        "licence": "Code MIT; texts and results CC BY 4.0. Name verified-libs.org as the source when you quote a number.",
        "corrections": "A wrong fact, or an adapter that does not use a library as intended: contact@verified-libs.org. "
                       "Every maintainer has the same offer: a new version is tested the same way.",
        "data": prov,
    }


def tool_list_crc(D, prov, args):
    _check_args(args, [])
    C, cprov = crc_data()
    libs = [c for c in C["configurations"] if c.get("role") != "hardware"]
    hw = [c for c in C["configurations"] if c.get("role") == "hardware"]
    return {
        "count": len(libs),
        "what": "Configurations of libraries that compute a CRC in software: one library, one CRC and one way of computing it. The "
                "libraries by name; this is not a ranking.",
        "crcs": C["crcs"],
        "configurations": [{"name": c["name"], "library": c["library"], "version": c.get("version"), "language": c["lang"],
                            "licence": c.get("licence"), "crc": c["crc"],
                            "class": c["class"], "table": c["table"],
                            **({"table_in_ram_build_of": next(y["name"] for y in libs if y["id"] == c["variant_of"])}
                               if c.get("variant_of") else {}),
                            "notes": [{"text": n["text"], "where": n["where"]} for n in c.get("notes") or []]} for c in libs],
        "hardware": {"what": "The board's CRC unit, driven by our code; not a library. Measured as the configurations are "
                             "and shown in the same table, after the libraries of its CRC, labelled, and scored like any "
                             "row; only on the boards where it was measured.",
                     "rows": [{"name": c["name"], "crc": c["crc"],
                               "boards": [r["board"] for r in C["rows"] if r["adapter"] == c["adapter"]]} for c in hw]},
        "boards": [{"id": b["id"], "name": b["name"], "core": b["core"], "clock_mhz": round(b["clock_hz"] / 1e6)}
                   for b in C["boards"]],
        "more": {"compare": SITE + "/compare-crc.html", "results": SITE + "/results-crc.html",
                 "method": SITE + "/method-crc.html"},
        "data": cprov,
    }


def crc_state_from_args(C, args):
    """The CRC page's state for a compare_crc call (length 1 is allowed here, not on the page)."""
    _check_args(args, ["crc", "board", "length", "offset", "cache", "language", "class", "table", "kind", "weights", "sort",
                       "reverse"])
    st = cq.default_state(C)
    st["crc"] = _choice(args, "crc", C["crcs"], C["crcs"][0])
    boards = [b["id"] for b in C["boards"]]
    st["board"] = _choice(args, "board", boards, boards[0])
    for key, choices, default, field in (("length", CRC_LENGTHS, 16, "len"), ("offset", [0, 1], 0, "off")):
        v = args.get(key, default)
        if isinstance(v, bool) or v not in choices:
            raise ToolError(f"'{key}' must be one of: {', '.join(map(str, choices))}. Got {json.dumps(v)}.")
        st[field] = str(v)
    st["cache"] = _choice(args, "cache", ["on", "off"], "on")
    lang = _choice(args, "language", ["any"] + cq.LANGS, "any")
    st["lang"] = "" if lang == "any" else lang
    classes = cq.classes_of(C, st["crc"])
    cls = _choice(args, "class", ["any"] + sorted({c["class"] for c in C["configurations"]}), "any")
    if cls != "any" and cls not in classes:
        raise ToolError(f"No configuration of {st['crc']} is of the class {json.dumps(cls)}. Its classes: {', '.join(classes)}.")
    st["cls"] = "" if cls == "any" else cls
    tbl = _choice(args, "table", ["any"] + cq.TABLES, "any")
    st["tbl"] = "" if tbl == "any" else tbl
    kind = _choice(args, "kind", ["any"] + list(CRC_KINDS), "any")
    st["kind"] = "" if kind == "any" else CRC_KINDS[kind]
    w = args.get("weights", {})
    if not isinstance(w, dict):
        raise ToolError("'weights' must be an object, e.g. {\"cycles\": 5, \"bytes\": 5}.")
    _check_args(w, list(CRC_WEIGHTS))
    for k, v in w.items():
        if isinstance(v, bool) or not isinstance(v, int) or not 0 <= v <= 10:
            raise ToolError(f"Weight '{k}' must be a whole number from 0 to 10. Got {json.dumps(v)}.")
        st["w"][CRC_WEIGHTS[k]] = v
    st["sort"] = CRC_SORTS[_choice(args, "sort", list(CRC_SORTS), "list")]
    st["dir"] = -1 if _flag(args, "reverse") else 1
    return st


def _rng(r):
    return {"min": r[0], "max": r[1]} if r else None


def _shown(st, r, x=None):
    """The numbers as the page shows them (whole cycles, cycles per byte and the score to one decimal)."""
    out = {"cycles": cq.range_text(cq.cycles_of(st, r), q.num), "cycles_per_byte": cq.range_text(cq.per_byte_of(st, r), q.dec1)}
    if x is not None:
        out["score"] = cq.score_text(x["score"])
    return out


def tool_compare_crc(D, prov, args):
    C, cprov = crc_data()
    st = crc_state_from_args(C, args)
    every, rs = cq.shown(C, st)
    base = cq.baseline_of(C, st)
    view = cq.page_view(C, st)
    bd = cq.board_of(C, st)
    rows = []
    wd, by_score = cq.weighted(st), cq.weighted(st) and not st["sort"]
    for j, x in enumerate(rs):
        c, r = x["c"], x["r"]
        ov = cq.overlaps(st, rs, base, x)
        o = {"name": c["name"]}
        if cq.is_hardware(c):
            o.update({"hardware_not_a_library": True, "note": c.get("note")})
        o.update({"library": c["library"], "version": c.get("version"), "language": c["lang"],
                  "licence": c.get("licence"), "class": c["class"],
                  "table": c["table"], "flash_bytes": r["flash_bytes"], "ram_bytes": r["ram_bytes"]})
        if wd:
            o["score"] = {"min": round(x["score"][0], 2), "max": round(x["score"][1], 2)}
        o.update({"cycles": _rng(cq.cycles_of(st, r)), "cycles_per_byte": _rng(cq.per_byte_of(st, r)),
                  "as_on_the_page": _shown(st, r, x if wd else None),
                  "overlaps": {"cycles": ov["cycles"], "cycles_per_byte": ov["per_byte"]}})
        if wd:
            o["overlaps"]["score"] = ov["score"]
        if by_score and j > 0:
            o["score_not_told_apart_from_the_row_above"] = cq.score_overlap(rs[j - 1]["score"], x["score"])
        o["record"] = cq.REPO + r["record"]
        rows.append(o)
    if base:
        brows = [{"c": {"name": "reference, bitwise"}, "r": base}] + rs
        ov = cq.overlaps(st, brows, None, brows[0])
        rows.append({"name": "reference, bitwise", "reference_baseline_not_a_library": True, "class": "bitwise",
                     "table": "none", "cycles": _rng(cq.cycles_of(st, base)), "cycles_per_byte": _rng(cq.per_byte_of(st, base)),
                     "as_on_the_page": _shown(st, base),
                     "overlaps": {"cycles": ov["cycles"], "cycles_per_byte": ov["per_byte"]}})
    out = {"crc": st["crc"],
           "board": dict({"id": bd["id"], "name": bd["name"], "core": bd["core"], "clock_mhz": round(bd["clock_hz"] / 1e6)},
                         **({"method": {"version": bd["method_version"], "text": bd["method_text"],
                                        "archived_series": [{"name": a["name"], "public_commit": a["public_commit"],
                                                             "url": a["url"]} for a in bd["archived"]]}}
                            if "method_version" in bd else {})),
           "message": {"length_bytes": int(st["len"]), "offset": int(st["off"]),
                       "start": "at an 8-byte boundary" if st["off"] == "0" else "one byte after an 8-byte boundary",
                       "cache": st["cache"]}}
    if "board" not in args:
        out["board_note"] = ("No board was given, so these are the numbers of the first board. Pass the board closest to "
                             "the user's core: " + ", ".join(f"{b['id']} ({b['core']})" for b in C["boards"]) + ".")
    out["shown"] = view["count"]
    out["rows"] = rows
    notes = list(CRC_NOTES)
    if wd:
        notes.insert(0, "Ordered by the score of the caller's weights (" + ", ".join(f"{k} {st['w'][m]}" for k, m in CRC_WEIGHTS.items())
                     + "), its highest end first" + (" (but sorted by an exact column, as asked)" if st["sort"] else "") +
                     ". The score is a range: per weighted value the smallest lower end among the rows shown divided by the "
                     "row's own value, the weighted mean times 100; its lowest end uses the row's upper ends, its highest end "
                     "the lower ends; bytes are exact. 'score_not_told_apart_from_the_row_above' marks a score whose range "
                     "overlaps the one above, judged on the score before rounding (the page shows one decimal); the "
                     "cycles and per-byte overlaps are judged as the page shows those numbers. The score does not judge correctness (every row was "
                     "checked against the reference on every call), language, licence or API.")
    if view["note"]:
        notes.insert(0, view["note"])
    if st["len"] == "1":
        notes.insert(0, "Length 1 is not on the page: at offset 0 with the cache on, that scenario is the first one "
                        "after the cache is switched on, so its first calls are the first with the cache on.")
    out["notes"] = notes
    out["source"] = view["src"]
    out["same_view_on_the_site"] = cq.view_url(st) if st["len"] != "1" else None
    out["data"] = cprov
    return out


def kind_tool(module, fn, extras):
    """a kind module's tool as the server calls it: its arguments, the server's helpers it takes, its errors as ours"""
    helpers = {"choice": _choice, "flag": _flag}

    def run(D, prov, args):
        try:
            return getattr(module, fn)(args, _check_args, *[helpers[x] for x in extras])
        except module.ToolError as e:
            raise ToolError(str(e))
    return run


TOOLS = {"about": tool_about, "list_ring_buffers": tool_list_libs,
         "compare_ring_buffers": tool_compare, "get_ring_buffer": tool_get, "ring_buffer_capabilities": tool_capabilities,
         "list_findings": tool_findings,
         "list_crc_configurations": tool_list_crc, "compare_crc": tool_compare_crc,
         **{name: kind_tool(mod, fn, extras) for m, mod in zip(KIND_MCP, KIND_MODULES) for name, fn, extras in m["tools"]}}


def call_tool(D, prov, name, args):
    """Run one tool: its full answer. Raises KeyError (unknown tool) or ToolError (bad arguments)."""
    return TOOLS[name](D, prov, args)


BY_BOARD_NAME = ("compare_timers", "compare_protobuf")   # their data names a board by its name, the others by its id
FORM = ("short: fields are left out, also those that are empty or false. 'detail': 'full' gives every field of every row "
        "(long), 'configuration': a name (or a part of one) every field of that one.")


def board_arg(D, name, v):
    """a board as the tool's data names it, from its id or its name in any case, or from a part (four characters or more) that
    fits one board only"""
    key = re.sub(r"[^a-z0-9]", "", v.lower()) if isinstance(v, str) else ""
    of = [(b, [re.sub(r"[^a-z0-9]", "", x.lower()) for x in (b["id"], b["name"])]) for b in D["boards"]]
    found = [b for b, ks in of if key in ks] or [b for b, ks in of if len(key) > 3 and any(key in k for k in ks)]
    return found[0]["name" if name in BY_BOARD_NAME else "id"] if len(found) == 1 else v


def config_names(D, name):
    """[(id, name)] of the configurations a tool's rows can have"""
    if "ring_buffers" in name:
        return [(lib["record_name"], lib["name"]) for lib in D["libs"]]
    if "crc" in name:
        return [(c["id"], c["name"]) for c in crc_data()[0]["configurations"]]
    for m, mod in zip(KIND_MCP, KIND_MODULES):
        if name in [t[0] for t in m["tools"]]:
            return [(c.get("adapter") or c["id"], c["name"]) for c in getattr(mod, m["load"])()[0][m["configurations"]]]


def fixed_notes(name):
    if name == "compare_crc":
        return CRC_NOTES
    mod = next((mod for m, mod in zip(KIND_MCP, KIND_MODULES) if name in [t[0] for t in m["tools"]]), None)
    return list(getattr(mod, "NOTES", [])) + [x for x in (getattr(mod, "ISR_CONTEXT", None),) if x]


def answer(D, prov, name, args):
    """What a client gets: the tool's answer in the short form (shortform.py), or in full where 'detail' says so or a
    'configuration' is named. The rows, their order, their overlaps and scores are those of the whole table."""
    args = dict(args)
    if "board" in args and args["board"] != "every":
        args["board"] = board_arg(D, name, args["board"])
    if name not in sf.KEEP:
        return call_tool(D, prov, name, args)
    detail = _choice(args, "detail", ["short", "full"], "short") if "detail" in args else None
    args.pop("detail", None)
    if "configuration" not in args:
        out = call_tool(D, prov, name, args)
        return out if detail == "full" else sf.short(name, out, FORM, fixed_notes(name))
    wanted, every = args.pop("configuration"), config_names(D, name)
    if not isinstance(wanted, str) or not wanted.strip():
        raise ToolError("'configuration' must be a name, or a part of one.")
    hit = [i for i, _ in every if i.lower() == wanted.strip().lower()]
    names = [n for i, n in every if i in hit] or sf.matching([n for _, n in every], wanted)
    if not names:
        raise ToolError(f"No configuration matches {json.dumps(wanted)}. The names: " + "; ".join(dict.fromkeys(n for _, n in every)) + ".")
    key = sf.KEEP[name][0]
    if name == "compare_timers" and args.get("board") == "every":   # one configuration on every board
        if len(names) > 1:
            raise ToolError(f"With board 'every' name one configuration. {json.dumps(wanted)} matches: " + "; ".join(names) + ".")
        out = call_tool(D, prov, name, dict(args, configuration=names[0]))
    elif name == "list_crypto_configurations" and len(names) <= sf.FEW:   # with one named, its notes are in the answer too
        ids = [i for i, n in every if n in names and (not hit or i in hit)]
        parts = [call_tool(D, prov, name, dict(args, configuration=i)) for i in ids]
        out = dict(parts[0], configurations=[c for p in parts for c in p["configurations"]])
    else:
        out = call_tool(D, prov, name, args)
        out[key] = [r for r in out[key] if sf.row_name(r) in names]
        if not out[key]:
            raise ToolError("Not in this view: " + "; ".join(names[:12]) + ". Change the board, the job or the filters.")
        out["only"] = f"the rows whose name matches {json.dumps(wanted, ensure_ascii=False)}; overlaps and scores are those of the whole table"
    few = len(set(sf.row_name(r) for r in out[key])) <= sf.FEW and args.get("board") != "every"
    return out if detail == "full" or (detail is None and few) else sf.short(name, out, FORM, fixed_notes(name))


# --- The protocol -------------------------------------------------------------

class Session:
    def __init__(self, D, prov, log=sys.stderr):
        self.D, self.prov, self.log = D, prov, log
        self.version = PROTOCOL_VERSIONS[0]

    @staticmethod
    def _error(mid, code, message, data=None):
        err = {"code": code, "message": message}
        if data is not None:
            err["data"] = data
        return {"jsonrpc": "2.0", "id": mid, "error": err}

    def handle(self, msg):
        """One JSON-RPC message in; the response out, or None where none is due."""
        if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0":
            return self._error(None, -32600, "Invalid Request: not a JSON-RPC 2.0 message")
        method = msg.get("method")
        if not isinstance(method, str):
            if "result" in msg or "error" in msg:
                return None                     # a response; this server sends no requests, so nothing waits for it
            return self._error(None, -32600, "Invalid Request: no method")
        if "id" not in msg:
            return None                         # a notification (initialized, cancelled, ...): nothing to answer
        mid = msg["id"]
        if isinstance(mid, bool) or not isinstance(mid, (str, int)):
            return self._error(None, -32600, "Invalid Request: the id must be a string or a whole number")
        params = msg.get("params", {})
        if not isinstance(params, dict):
            return self._error(mid, -32602, "Invalid params: an object is expected")
        try:
            if method == "initialize":
                result = self._initialize(params)
            elif method == "ping":
                result = {}
            elif method == "tools/list":
                result = {"tools": tool_list(self.D, self.version)}
            elif method == "tools/call":
                result = self._call(params)
            else:
                return self._error(mid, -32601, f"Method not found: {method}")
        except _Invalid as e:
            return self._error(mid, -32602, str(e))
        except Exception:                       # a defect in this server: say so, keep serving
            traceback.print_exc(file=self.log)
            return self._error(mid, -32603, "Internal error")
        return {"jsonrpc": "2.0", "id": mid, "result": result}

    def _initialize(self, params):
        asked = params.get("protocolVersion")
        if not isinstance(asked, str):
            raise _Invalid("Invalid params: protocolVersion is missing")
        # The version asked for if this server has it, otherwise the latest it has (the client decides whether to go on).
        self.version = asked if asked in PROTOCOL_VERSIONS else PROTOCOL_VERSIONS[0]
        info = {"name": SERVER_NAME, "version": SERVER_VERSION}
        if self.version >= "2025-06-18":
            info["title"] = "verified-libs: embedded ring buffers and CRC, measured"
        if self.version >= "2025-11-25":
            info["websiteUrl"] = SITE
        return {"protocolVersion": self.version, "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": info, "instructions": INSTRUCTIONS}

    def _call(self, params):
        name, args = params.get("name"), params.get("arguments", {})
        if not isinstance(name, str) or name not in TOOLS:
            raise _Invalid(f"Unknown tool: {name}")
        if args is None:
            args = {}
        if not isinstance(args, dict):
            raise _Invalid("Invalid params: arguments must be an object")
        try:
            out = answer(self.D, self.prov, name, args)
        except ToolError as e:
            return {"content": [{"type": "text", "text": str(e)}], "isError": True}
        result = {"content": [{"type": "text", "text": json.dumps(out, ensure_ascii=False, separators=(",", ":"))}], "isError": False}
        if self.version >= "2025-06-18":
            result["structuredContent"] = out
        return result


class _Invalid(Exception):
    """A request this server cannot act on: JSON-RPC error -32602."""


def serve(session, fin, fout):
    """Read messages line by line until the input closes. Only protocol messages go to fout."""
    def send(obj):
        fout.write(json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode("utf-8") + b"\n")
        fout.flush()

    for raw in fin:
        if not raw.strip():
            continue
        try:
            msg = json.loads(raw.decode("utf-8"))
        except ValueError:                       # includes text that is not UTF-8
            send(Session._error(None, -32700, "Parse error"))
            continue
        if isinstance(msg, list):                # a batch (protocol 2025-03-26 had them)
            out = [r for r in (session.handle(m) for m in msg) if r is not None] if msg else \
                  Session._error(None, -32600, "Invalid Request: empty batch")
            if out:
                send(out)
        else:
            r = session.handle(msg)
            if r is not None:
                send(r)


def _counted(cs):
    """the configurations as the site counts them, and the rows that are not a library's apart"""
    own = sum(1 for c in cs if c.get("ours") or c.get("role") in ("ours", "hardware"))
    return f"{len(cs) - own} configurations" + (f" and {own} rows of our own" if own > 1 else " and a row of our own" if own else "")


def main(argv):
    data_path, crc_path, call, show_tools = None, None, None, False
    kind_paths = {m["flag"]: None for m in KIND_MCP}
    args = list(argv)
    while args:
        a = args.pop(0)
        if a == "--data" and args:
            data_path = args.pop(0)
        elif a == "--crc-data" and args:
            crc_path = args.pop(0)
        elif a in kind_paths and args:
            kind_paths[a] = args.pop(0)
        elif a == "--call" and args:
            call = (args.pop(0), args.pop(0) if args and not args[0].startswith("--") else "{}")
        elif a == "--tools":
            show_tools = True
        else:
            print(__doc__.strip(), file=sys.stderr)
            return 2
    try:
        D, prov = q.load(data_path)
        C, cprov = crc_data(crc_path)
        kinds = [(m, getattr(mod, m["load"])(kind_paths[m["flag"]])) for m, mod in zip(KIND_MCP, KIND_MODULES)]
    except (OSError, ValueError) as e:
        print(f"verified-libs MCP server: cannot read the data: {e}\n"
              "The data files are not in the repository. The command that fetches them is in mcp-server/README.md, "
              "\"Install\".", file=sys.stderr)
        return 1
    if show_tools:
        print(json.dumps(tool_list(D), ensure_ascii=False, indent=1))
        return 0
    if call:
        try:
            out = answer(D, prov, call[0], json.loads(call[1]))
        except KeyError:
            print(f"Unknown tool: {call[0]}. Tools: {', '.join(TOOLS)}.", file=sys.stderr)
            return 2
        except (ToolError, ValueError) as e:
            print(e, file=sys.stderr)
            return 2
        print(json.dumps(out, ensure_ascii=False, indent=1))
        return 0
    print(f"verified-libs MCP server {SERVER_VERSION}: ring buffers {len(D['libs'])} configurations, {len(D['boards'])} boards, "
          f"data sha256 {prov['sha256'][:12]}; CRC {_counted(C['configurations'])}, {len(C['boards'])} boards, "
          f"data sha256 {cprov['sha256'][:12]}; "
          + "".join(f"{m['label']} {_counted(X[m['configurations']])}, {len(X['boards'])} boards, "
                    f"data sha256 {xprov['sha256'][:12]}; " for m, (X, xprov) in kinds)
          + "waiting for an MCP client on stdin", file=sys.stderr)
    try:
        serve(Session(D, prov), sys.stdin.buffer, sys.stdout.buffer)
    except (BrokenPipeError, KeyboardInterrupt):
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
