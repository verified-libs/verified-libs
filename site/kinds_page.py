#!/usr/bin/env python3
"""The overview of the kinds of library (site/content/kinds.md, the page
kinds.html, "Results" in the menu), written from the data, so that its
counts cannot drift: site/build.py refuses to build if the file is not what
this program writes.

One block per kind, the same fields in the same order, no ranking. The counts:
  - ring buffers: site/data/libs.json, the data of the comparison page
    (site/gen_libdata.py): configurations = its rows ("libs"), libraries =
    the distinct repositories ("url") of those rows, boards = "boards";
  - CRC: site/crc_data.py's data (each configuration's own files):
    configurations = the libraries' rows, libraries = their use files'
    "library", CRCs = the distinct "crc", boards = the boards of their
    rows; the board's CRC unit (our rows) is not a library and is counted
    apart, by the boards that have one;
  - software timers: site/timers_data.py's data (each configuration's own
    files): configurations = the libraries' rows, libraries = their
    directories under libs/, boards = the boards of the interrupt sweep;
    our rows are not counted;
  - fixed-block memory pools: site/pools_data.py's data (each
    configuration's own files): configurations = the libraries' rows,
    libraries = the distinct libraries of those (their use files'
    "library"), boards = the boards with results; our row with interrupts
    off is not a library and is not counted. With no results the block says
    the first series is not published yet.

  - Protocol Buffers: site/data/protobuf.json (site/protobuf_data.py, from
    records/protobuf, the held configurations left out): configurations =
    "configs", libraries = the same (one configuration each), boards = the
    boards with records; our reference and the controls are not counted.

Usage: python3 -I site/kinds_page.py [--write | --check]
  (no argument: print the page; --write: write site/content/kinds.md and
  the kinds blocks of the hand-written pages (below); --check: exit 1 if one
  is not up to date, or on another of problems())
"""
import glob
import json
import os
import re
import textwrap

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# The kinds of library and their pages: site/kinds.json (site/kinds_registry.py), the one list a new kind is added to
# (name, its key in the overview's address, comparison, results and method page). site/build.py takes it (its KINDS,
# and what each part of the site makes of it, is described there); this program writes what the hand-written pages
# say about the kinds from it. TEXT: what the pages say about each kind, by its key (the registry's "text"):
#   link:   a link's text (the front page's method links, the MCP line)
#   phrase: the kind in a list of kinds (the front page, the method pages, descriptions)
#   title:  the kind in the front page's browser title
#   search: the kind in the front page's description for search engines
#   front:  its item in the front page's list of kinds
#   readme: its item in the repository's README.md (after the kind's name; the links follow)
#   mcp:    what the MCP line says of its comparison
#   data:   its item in the front page's list of data files
import sys   # noqa: E402
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kinds_registry   # noqa: E402
KINDS = [(k["name"], k["key"], k["compare"], k["results"], k["method"]) for k in kinds_registry.KINDS]
TEXT = {k["key"]: k["text"] for k in kinds_registry.KINDS}
WORDS = "zero one two three four five six seven eight nine ten eleven twelve".split()


def count_word():
    return WORDS[len(KINDS)]


def listed(items):
    """a, b and c"""
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


# The hand-written pages' text about the kinds, written by this program between two markers (the markers stay;
# site/build.py drops them from the page): the front page's list of kinds, its "What you find here", its MCP line and
# data files, the repository's README.md, and the opening line of each method page. --write writes them; site/build.py
# refuses to build if one is not what this program writes, if a page or site/build.py counts the kinds by hand ("four
# kinds of library"), or if a paragraph of the front page outside these blocks names two kinds or more.
BLOCK = re.compile(r"(<!-- written by site/kinds_page\.py: ([a-z-]+) -->\n)(.*?)(<!-- end of \2 -->)", re.S)
COUNTED = re.compile(r"\b(?:%s|\d+)\s+kinds\s+(?:of\s+librar\w*|so\s+far|are\s+tested)" % "|".join(WORDS[1:]), re.I)
SCANNED = ["README.md", "RESULTS.md", "site/build.py"]   # and every page source in site/content


def wrap(text, first="", rest=""):
    return textwrap.fill(text, width=78, initial_indent=first, subsequent_indent=rest,
                         break_long_words=False, break_on_hyphens=False) + "\n"


def md(page):
    """a site page's Markdown source by its .html name"""
    return page[:-5] + ".md"


def blocks(path):
    """the blocks of one file, by name"""
    n = count_word()
    if path == "site/content/index.md":
        return {
            "kinds": f"{n.capitalize()} kinds of library so far:\n\n"
                     + "".join(wrap(TEXT[k]["front"], "- ", "  ") for _, k, _, _, _ in KINDS),
            "find": wrap("**[Results](kinds.html)**: the results of each kind, "
                         + listed([TEXT[k]["phrase"] for _, k, _, _, _ in KINDS])
                         + ", each with the exact versions, compiler flags and boards.", "- ", "  ")
                    + wrap("**Library pages**: one page per library with what was measured of it, its version and the "
                           "records: " + listed([f"[{TEXT[k['key']]['link']}]({k['results']}#library-pages)"
                                                  for k in kinds_registry.KINDS if k.get("library_page")]) + ".", "- ", "  ")
                    + wrap("**Method**: how each number is produced, and the rules that decide whether a run "
                           "counts: " + listed([f"[{TEXT[k]['link']}]({m})" for _, k, _, _, m in KINDS]) + ".",
                           "- ", "  "),
            "agents": wrap("**[MCP server](../../mcp-server/README.md)**: the comparisons as tools for an AI agent "
                           "(Model Context Protocol). It gives the same rows in the same order as the comparison "
                           "pages for " + listed([f"[{TEXT[k]['link']}]({c}) {TEXT[k]['mcp']}"
                                                  for _, k, c, _, _ in KINDS])
                           + ". It runs on your own machine from a copy of the repository; there is no hosted "
                           "server.", "- ", "  ")
                      + "".join(wrap(TEXT[k]["data"], "- ", "  ") for _, k, _, _, _ in KINDS),
        }
    if path == "README.md":
        site = "https://verified-libs.org/"
        items = [wrap(f"{TEXT[k]['readme']} ([results]({site}{r}) · [method]({site}{m}) · "
                      f"[compare the libraries]({site}{c})){'.' if i == len(KINDS) - 1 else ';'}", "- ", "  ")
                 for i, (_, k, c, r, m) in enumerate(KINDS)]
        return {"kinds": wrap(f"{n.capitalize()} kinds of library so far, {'both' if len(KINDS) == 2 else 'all'} "
                              "for microcontrollers on six boards:") + "\n" + "".join(items)}
    for _, k, _, _, m in KINDS:
        if path == "site/content/" + md(m):
            others = [f"[{TEXT[o]['phrase']}]({md(om)})" for _, o, _, _, om in KINDS if o != k]
            return {"opening": wrap(f"The method of one of the {n} kinds of library so far ([all kinds](kinds.md)); "
                                    f"the other kinds': {listed(others)}.")}
    return {}


def written():
    """the files with blocks: path -> (its text now, its text as this program writes it)"""
    out = {}
    for path in ["site/content/index.md", "README.md"] + ["site/content/" + md(m) for _, _, _, _, m in KINDS]:
        text = open(os.path.join(ROOT, path)).read()
        want = blocks(path)
        names = [b.group(2) for b in BLOCK.finditer(text)]
        assert sorted(names) == sorted(want), f"{path}: its blocks are {names}, this program writes {sorted(want)}"
        out[path] = (text, BLOCK.sub(lambda b: b.group(1) + want[b.group(2)] + b.group(4), text))
    return out


def problems():
    """what keeps the site from being built: a block not up to date, a count of the kinds by hand, a paragraph of
    the front page that names two kinds or more by hand"""
    out = [f"{p}: its kinds blocks are not up to date (python3 -I site/kinds_page.py --write)"
           for p, (now, want) in written().items() if now != want]
    pages = sorted(os.path.relpath(f, ROOT) for f in glob.glob(os.path.join(ROOT, "site/content/*")))
    for p in pages + SCANNED:
        if p == "site/content/kinds.md":   # written by this program from count_word()
            continue
        text = BLOCK.sub("", open(os.path.join(ROOT, p)).read())
        for m in COUNTED.finditer(text):
            out.append(f"{p}: line {text.count(chr(10), 0, m.start()) + 1}: \"{m.group(0)}\" counts the kinds by "
                       "hand (a block of site/kinds_page.py, or no count)")
    front = BLOCK.sub("", open(os.path.join(ROOT, "site/content/index.md")).read())
    for para in re.split(r"\n\s*\n", front):
        named = [k for _, k, _, _, _ in KINDS
                 if any(re.search(re.escape(TEXT[k][f]), para, re.I) for f in ("phrase", "title"))]
        if len(named) >= 2:
            out.append(f"site/content/index.md: a paragraph names the kinds {named} by hand: \"{para[:60]}...\"")
    return out


def ring_counts():
    d = json.load(open(os.path.join(ROOT, "site/data/libs.json")))
    return {"libraries": len({l["url"] for l in d["libs"]}), "configurations": len(d["libs"]),
            "boards": len(d["boards"])}


def crc_counts():
    import sys
    sys.path.insert(0, os.path.join(ROOT, "site"))
    import crc_data
    D = crc_data.build()
    cfg = {c["adapter"]: c for c in D["configurations"]}
    libs = [c for c in D["configurations"] if c["role"] == "library"]
    boards = {r["board"] for r in D["rows"] if cfg[r["adapter"]]["role"] == "library"}
    hw_boards = {r["board"] for r in D["rows"] if cfg[r["adapter"]]["role"] == "hardware"}
    return {"libraries": len({c["library"] for c in libs}), "configurations": len(libs),
            "crcs": len({c["crc"] for c in libs}), "boards": len(boards), "hw_boards": len(hw_boards)}


def pools_counts():
    import sys
    sys.path.insert(0, os.path.join(ROOT, "site"))
    import pools_data
    D = pools_data.build()
    libs = [c for c in D["configurations"] if c["role"] == "library"]
    return {"records": len(D["rows"]), "configurations": len(libs),
            "libraries": len({c["library"] or c["adapter"] for c in libs}),
            "boards": len(D["boards"])}


def pools_block(p):
    if not p["records"]:
        counts = ("- **Status:** the first board series is not published yet; the pages below fill from its\n"
                  "  records when it is.\n")
    else:
        counts = (f"- **Libraries:** {p['libraries']}, in {p['configurations']} configurations, and a row of ours "
                  f"(not a library).\n- **Boards:** {p['boards']}.\n")
    return f"""## Fixed-block memory pools

- **What is measured:** cycles of alloc and free of one block size (32
  blocks of 32 bytes) in six scenarios and of creating the pool, with the
  cache off and on, and the bytes of flash and RAM it takes; every call is
  checked on the board. Measured in one context. Use from interrupts is
  tested in a series of its own, the concurrency series: an interrupt at
  every cycle of a call, with controls that must be caught.
{counts}- **Results:** [results page](results-pools.md)
- **Method:** [method page](method-pools.md)
- **Comparison page:** [Compare](compare-pools.html)
- **Records:** [`records/pools`](../../records/README.md)
- **How to repeat:** [Reproduce, "The pools records"](reproduce.md#the-pools-records)
"""


def timers_counts():
    import sys
    sys.path.insert(0, os.path.join(ROOT, "site"))
    import timers_data
    D = timers_data.data()
    libs = [c for c in D["configs"] if not c["ours"]]
    return {"records": sum(len(v) for v in D["cells"].values()), "configurations": len(libs),
            "libraries": len({c["library"] for c in libs}), "boards": len(D["boards"])}


def timers_block(t):
    if not t["records"]:
        counts = ("- **Status:** the first board series is not published yet; the pages below fill from its\n"
                  "  records when it is.\n")
    else:
        counts = (f"- **Libraries:** {t['libraries']}, in {t['configurations']} configurations, and rows of ours "
                  f"(not libraries).\n- **Boards:** {t['boards']}.\n")
    return f"""## Software timers

- **What is checked:** whether a library that keeps many one-shot alarms
  on one hardware timer keeps its documented promises when an interrupt
  comes at every cycle of a start or a stop (the timer interrupt running
  the expiry, or starting and stopping alarms itself), and what it does
  where it promises nothing; every point is classed from the library's
  own documentation. Virtual time: nothing here says how accurate a timer
  is.
{counts}- **Results:** [results page](results-timers.md)
- **Method:** [method page](method-timers.md)
- **Comparison page:** [Compare](compare-timers.html)
- **Records:** [`records/timers-isr`](../../records/README.md)
- **How to repeat:** [Reproduce, "The timers records"](reproduce.md#the-timers-records)
"""


def protobuf_counts():
    d = json.load(open(os.path.join(ROOT, "site/data/protobuf.json")))
    return {"libraries": len(d["configs"]), "boards": len(d["boards"])}


def protobuf_block(p):
    if not p["boards"]:
        counts = ("- **Status:** the first board series is not published yet; the pages below fill from its\n"
                  "  records when it is.\n")
    else:
        counts = (f"- **Libraries:** {p['libraries']}, and a reference of ours (not a library).\n"
                  f"- **Boards:** {p['boards']}.\n")
    return f"""## Protocol Buffers encoders and decoders

- **What is measured:** for five messages a device would use, the flash,
  RAM and stack of libraries that encode and decode Protocol Buffers
  without a heap, and the cycles of an encode and of a decode followed by
  a read of every field, with the cache off and on; on the boards, the
  host tests' cases, guard words around every buffer and a read check,
  with two broken controls that must be caught.
{counts}- **Results:** [results page](results-protobuf.md)
- **Method:** [method page](method-protobuf.md)
- **Comparison page:** [Compare](compare-protobuf.html)
- **Records:** [`records/protobuf`](../../records/README.md)
- **How to repeat:** [Reproduce, "The Protocol Buffers records"](reproduce.md#the-protocol-buffers-records)
"""


def _hook(spec):
    """a registry hook; this program's own functions from this module as it runs (as a script or imported)"""
    mod, fn = spec.rsplit(".", 1)
    return globals()[fn] if mod == "kinds_page" else kinds_registry.hook(spec)


def ring_block(rb):
    return f"""## Embedded ring buffers

- **What is measured:** cycles per push and pop and per block, code size, an
  interrupt stress test in which a deliberately broken buffer must be
  caught, and model checks where a library promises lock-free concurrency.
- **Libraries:** {rb['libraries']} (counted by repository), in {rb['configurations']} configurations.
- **Boards:** {rb['boards']}.
- **Results:** [results page](../../RESULTS.md)
- **Method:** [method page](method.md)
- **Comparison page:** [Compare](compare.html)
- **Records:** [`records/`](../../records/README.md)
- **How to repeat:** [Reproduce](reproduce.md)
"""


def crc_block(crc):
    return f"""## CRC calculation

- **What is measured:** cycles of one call that computes a CRC, for messages
  of 1 to 1024 bytes, with the cache off and on, and the bytes of flash and
  RAM it takes; by libraries that compute the CRC in software and, on the
  boards that have one, by the board's CRC unit as a row beside them. Every
  call's result is checked against a reference.
- **Libraries:** {crc['libraries']}, in {crc['configurations']} configurations, for {crc['crcs']} CRCs.
- **The board's CRC unit:** on {crc['hw_boards']} boards, driven by our code (not a library), a row beside the libraries.
- **Boards:** {crc['boards']}.
- **Results:** [results page](results-crc.md)
- **Method:** [method page](method-crc.md)
- **Comparison page:** [Compare](compare-crc.html)
- **Records:** [`records/crc`](../../records/README.md)
- **How to repeat:** [Reproduce, "The CRC records"](reproduce.md#the-crc-records)
"""


def markdown():
    blocks = [_hook(k["block"])(_hook(k["counts"])()) for k in kinds_registry.KINDS]
    return f"""# Results

{count_word().capitalize()} kinds of library are tested so far. Each has its own results, method
and records; the numbers of one kind are not compared with another's.
The kinds are in the order they were added.

""" + "\n".join(blocks) + """\nThe counts are written from the data by
[`site/kinds_page.py`](../kinds_page.py); the site is not built if this
page and the data disagree.
"""


if __name__ == "__main__":
    import sys
    page = os.path.join(ROOT, "site/content/kinds.md")
    if sys.argv[1:] == ["--write"]:
        open(page, "w").write(markdown())
        for path, (now, want) in written().items():
            if now != want:
                open(os.path.join(ROOT, path), "w").write(want)
                print(f"{path}: written")
    elif sys.argv[1:] == ["--check"]:
        ok = os.path.exists(page) and open(page).read() == markdown()
        print(f"site/content/kinds.md: {'up to date' if ok else 'not up to date (--write)'}")
        bad = problems()
        for b in bad:
            print(b)
        sys.exit(0 if ok and not bad else 1)
    else:
        print(markdown(), end="")
