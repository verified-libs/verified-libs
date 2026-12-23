#!/usr/bin/env python3
"""Write the speed table of RESULTS.md from the records the comparison page
uses, so the two cannot drift apart.

Usage: python3 site/results_tables.py [--check]

Reads the records of benchmark version 2 (records/bench-v2/<board>/, one
record per configuration, each replaced by its configuration's newest own copy:
site/config_records.py; site/gen_libdata.py reads the same files for the
comparison page and its speed_v2() gives the numbers here too): the value
with the image at placement 0, first pass. Unlike the comparison page it
lists every SPSC configuration of those records, also the ones held off the
page: the Results page keeps them. The modes for more than one producer or
consumer and Nordic's nrf_ringbuf (one board, pinned by nrf5-sdk.lock) are
on the comparison page only. The second column is the tested
version: the release from site/data/libs-meta.json, where the library has
one, and the pinned commit from firmware/nrf5340-rb-bench/libs.lock.
Replaces the text between <!-- table:speed --> and <!-- /table:speed --> in
RESULTS.md. --check: exit 1 if RESULTS.md is not up to date.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "firmware/nrf5340-rb-stress"))
from decode import UNSAFE_BY_OWN_DOCS   # noqa: E402
META = json.load(open(os.path.join(HERE, "data/libs-meta.json")))
sys.path.insert(0, HERE)
import gen_libdata   # noqa: E402
import kindgen   # noqa: E402  (F0, F1: how a number is rounded)
import tools_version   # noqa: E402
import series_info   # noqa: E402
import config_records   # noqa: E402

SHORT = {"nrf5340dk": "nRF5340", "pico2": "Pico 2", "nucleo-g474re": "G474", "nucleo-h723zg": "H723",
         "nucleo-g0b1re": "G0B1", "sam-d20-xpro": "SAM D20"}
ORDER = ["nrf5340dk", "pico2", "nucleo-g474re", "nucleo-h723zg", "nucleo-g0b1re", "sam-d20-xpro"]
SKIP = re.compile(r"^(baseline|mutant|control|broken)|\(broken\)|negative control", re.I)


# not in the table: the adapters of the modes for more than one producer or consumer, and Nordic's nrf_ringbuf
MODES = re.compile(r"_(mpsc|spmc|mpmc)$|^adapter_nrf_ringbuf$")
# nor a configuration that is a producer/consumer mode of a row (libs-meta "mp" speed_from, or a row's "two_cores_form"),
# as on the comparison page (gen_libdata.py): its speeds are that row's mode, by its name rather than its adapter's
# (lwrb + PRIMASK lock, the FreeRTOS stream buffer in critical sections; the reviewer, 2026-12-09)
MODE_NAMES = {v for m in META.values() if isinstance(m, dict) for v in
              list((m.get("mp") or {}).get("speed_from", {}).values()) + [(m.get("two_cores_form") or {}).get("speed_from")]
              if v}


def cell(sp):
    if not sp or sp.get("push") is None or sp.get("pop") is None:
        return "–"
    s = f"{kindgen.F0(sp['push'])} / {kindgen.F0(sp['pop'])}"
    if sp.get("block") is not None:
        s += f" · {kindgen.F1(sp['block'])}"
    return s


def versions():
    """Tested version of each configuration: the release, where the library
    has one (site/data/libs-meta.json), and the first eight digits of the
    commit it is pinned to (libs.lock)."""
    lock = {}
    for line in open(os.path.join(ROOT, "firmware/nrf5340-rb-bench/libs.lock")):
        f = line.split()
        if len(f) >= 3 and not line.startswith("#"):
            lock[f[0]] = f[2]
    out = {}
    for name, m in json.load(open(os.path.join(HERE, "data/libs-meta.json"))).items():
        if not isinstance(m, dict) or m.get("lock") not in lock:
            continue
        pin = f"`{lock[m['lock']][:8]}`"
        out[name] = f"{m['version']} · {pin}" if m.get("version") else pin
    return out


SPAN = {}   # filled by table(): every 1-byte push and pop, and every block number, of the table


def summary():
    """The fold-out's summary line of the speed table: what is inside and the span of its numbers (no order)."""
    n = len(TABLE_ROWS)
    return (f"<strong>Speed on six boards</strong>: {n} configurations, one byte {kindgen.F0(min(SPAN['push']))} to "
            f"{kindgen.F0(max(SPAN['push']))} cycles per push or pop, 64-byte blocks {kindgen.F1(min(SPAN['block']))} to "
            f"{kindgen.F1(max(SPAN['block']))} cycles per byte (code in flash, cache on)")


TABLE_ROWS = []


def table():
    SPAN.clear()
    TABLE_ROWS.clear()
    data = json.load(open(os.path.join(HERE, "data/libs.json")))
    ver = versions()
    own = {l["record_name"] for l in data["libs"] if l.get("own")} | {n for n, m in META.items() if isinstance(m, dict) and m.get("own")}
    rows, commits, method = {}, set(), {}
    for bid in ORDER:
        # the board's records as the comparison page reads them (site/config_records.py): a configuration's newest
        # own copy in place of the archive's record
        for f in config_records.files(ROOT, "bench-v2", gen_libdata.FW[bid]):
            r = json.load(open(f))
            m = method.setdefault(bid, {"v": {}, "clock": set(), "commits": set(), "name": r["board"]})
            m["v"][r["name"]] = series_info.method_version(r["schema"]); m["clock"].add(r["clock_hz"]); m["commits"].add(r["bench_commit"])
            if MODES.search(r["adapter"]) or SKIP.search(r["name"]) or r["name"] in MODE_NAMES:
                continue
            commits.add(r["bench_commit"])
            sp = gen_libdata.speed_v2(r)
            rows.setdefault(r["name"], {})[bid] = cell(sp)
            if sp and sp.get("push") is not None:
                SPAN.setdefault("push", []).extend([sp["push"], sp["pop"]])
                if sp.get("block") is not None:
                    SPAN.setdefault("block", []).append(sp["block"])
    core = {"nrf5340dk": "M33", "pico2": "M33", "nucleo-g474re": "M4", "nucleo-h723zg": "M7",
            "nucleo-g0b1re": "M0+", "sam-d20-xpro": "M0+"}
    # the tools version of each row (RELEASE, site/tools_version.py): a column when the tree has a RELEASE
    rel, lmap = tools_version.release(ROOT), tools_version.library_map(ROOT)
    tcol = bool(rel["tools"])
    head = ("| Library | Version · commit | " + ("Tools | " if tcol else "")
            + " | ".join(f"{SHORT[b]} {core[b]}" for b in ORDER) + " |")
    out = [head, "|---|---|" + ("---|" if tcol else "") + "---|" * len(ORDER)]
    TABLE_ROWS.extend(rows)
    for n in sorted(rows, key=str.lower):
        label = n + (" ⚠" if n in own else "")
        if (META.get(n) or {}).get("concurrency_claim"):   # no statement on concurrency (libs-meta): observed
            label = f"*{label}* ²"
        elif n in UNSAFE_BY_OWN_DOCS:
            label = f"*{label}* ¹"
        if n not in ver:
            # a configuration without its own meta entry (declared before it was measured): its row in libs.json,
            # whose version and commit site/gen_libdata.py took from another configuration of the same unit
            row = next((l for l in data["libs"] if l["record_name"] == n), None)
            if row is None or not row.get("commit"):
                sys.exit(f"no pinned commit found for {n!r} (site/data/libs-meta.json, libs.lock, site/data/libs.json)")
            ver[n] = (f"{row['version']} · " if row.get("version") else "") + f"`{row['commit'][:8]}`"
        tv = (tools_version.shown(tools_version.tools_of(rel, lmap, "rb", n)) or "–") + " | " if tcol else ""
        out.append(f"| {label} | {ver[n]} | {tv}" + " | ".join(rows[n].get(b, "–") for b in ORDER) + " |")
    out.append("")
    out.append("¹ Not interrupt-safe by its own documentation or maintainers; measured for comparison only.")
    out.append("² Its documentation makes no statement on concurrency; the stress and contract results are")
    out.append("observed, not verdicts.")
    out.append("")
    out.append("Records: one per board and configuration in [`records/bench-v2/`](records/README.md), made at commit "
               + ", ".join(f"`{c}`" for c in sorted(commits)) + ".")
    out.append("")
    out.append("The method version and the clock of each board's records ([method version 3](site/content/method.md#method-version-3), 2026-11-26):")
    out.append("")
    for bid in ORDER:
        m = method[bid]
        prefix = f"bench-v2/{gen_libdata.FW[bid]}/"
        low, unchanged = min(m["v"].values()), series_info.unchanged_under_3(prefix)
        newer = sorted((n for n, v in m["v"].items() if v > low), key=str.lower)
        # one method version per board, but for configurations measured again under method version 3 after a
        # library update on a board method version 3 changed nothing on (site/gen_libdata.py, bench_v2)
        if len(m["clock"]) != 1 or (newer and not (low == 2 and unchanged)):
            sys.exit(f"records/bench-v2/{gen_libdata.FW[bid]}: records of more than one method version or clock")
        out.append(f"- {m['name']}: " + series_info.method_text(
            low, min(m["clock"]), series_info.archived_for(prefix, sorted(m["commits"])),
            unchanged, link=True, newer=newer))
    return "\n".join(out)


def main():
    p = os.path.join(ROOT, "RESULTS.md")
    s = open(p).read()
    m = re.search(r"(<!-- table:speed -->\n)(.*?)(\n<!-- /table:speed -->)", s, re.S)
    if not m:
        sys.exit("RESULTS.md has no <!-- table:speed --> ... <!-- /table:speed --> block")
    new = s[:m.start(2)] + table() + s[m.end(2):]
    # the summary line of the speed table's fold-out (the line after its <details>), from the same records
    new, k = re.subn(r'(<details id="speed-on-six-boards" markdown="1">\n)<summary>.*?</summary>',
                     lambda x: x.group(1) + "<summary>" + summary() + "</summary>", new)
    if k != 1:
        sys.exit('RESULTS.md has no <details id="speed-on-six-boards" markdown="1"> with a <summary> line after it')
    if "--check" in sys.argv[1:]:
        sys.exit(0 if new == s else 1)
    open(p, "w").write(new)
    print("RESULTS.md: speed table written")


if __name__ == "__main__":
    main()
