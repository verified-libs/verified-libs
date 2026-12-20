#!/usr/bin/env python3
"""Write site/data/crc.json, the data of the CRC kind for the comparison page, its results page and the MCP
server, from each configuration's own files (site/config_files.py): libs/<lib>/crc/<unit>/configs/<id>/ and our own
rows' kinds/crc/ours/configs/<id>/ (use.json and results/*.json, written from the records by the tools), so that it
cannot drift from them: site/build.py refuses to build if the file is not what this program writes. Every number is a
result file's; of the records the result files name, only the series' facts are read (the method version and the
series archived before it, the measure id), as site/gen_libdata.py reads the ring buffers' boards.

Usage: python3 -I site/crc_data.py [--write | --check]
  (no argument: print the file; --write: write it; --check: exit 1 if it
  is not up to date)

Where each field comes from is in ABOUT below, which the file carries as
its "about". The second pass and the minimum, maximum and first call of each
scenario are in the records only.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import config_files   # noqa: E402
import crc_tables   # noqa: E402
import series_info   # noqa: E402
import measure   # noqa: E402
import tools_version   # noqa: E402
import ref_rows   # noqa: E402  (our reference's range, from the records in this tree)

OUT = os.path.join(ROOT, "site/data/crc.json")
LENS = (1, 4, 16, 64, 256, 1024)
LANG = {"c": "C", "cpp": "C++", "rust": "Rust"}
# The board ids of the ring buffers' data and the repeat scripts (kinds/crc/repeat.sh), by records directory.
SITE_ID = {"nrf5340": "nrf5340dk", "rp2350": "pico2", "stm32g474": "nucleo-g474re", "stm32h723": "nucleo-h723zg",
           "stm32g0b1": "nucleo-g0b1re", "samd20": "sam-d20-xpro"}   # configs.txt's language column, as the ring buffers' data names it
SITE_DIR = {v: k for k, v in SITE_ID.items()}   # board id -> records directory
ABOUT = {
    "boards": "per board with a cycles result (records_dir: its records' directory under records/crc): id (the board's "
              "id in libs.json and in kinds/crc/repeat.sh), and the result's run: board, board_decoded, core and "
              "clock_hz; of the records the results name: method_version (3 for "
              "the records of crc-bench/2, with the board's option registers; 2 for crc-bench/1; 2 for a board that "
              "method version 3 changed nothing on and whose table holds both versions; method_text then names the "
              "libraries whose rows are of version 3), archived (the "
              "series of records/archived.json that held this board's records before method version 3, where the "
              "present records replaced them; with its public commit), method_text (the sentence the pages put "
              "under the board's numbers; site/series_info.py); "
              "note_cache_off: the sentence the results page puts above the board's cache-off tables "
              "(site/crc_tables.py, before_off: by the board and the clock its records ran at), or null; "
              "note_hw_unit: the sentence about the board's CRC unit that the pages show where its row is shown "
              "(site/crc_tables.py, hw_unit_note: by the board and the clock), or null",
    "crcs": "the CRCs of the configurations, the widest first",
    "configurations": "per configuration (libs/<lib>/crc/<unit>/configs/<id>/use.json; the board's CRC units, our rows "
                      "of role 'row', from kinds/crc/ours/configs/), the libraries by name, then the board's CRC units: "
                      "adapter, id, variant_of (the configuration whose table this one copies to RAM), its name "
                      "(full_name), language, library, its CRC, class and table place (the use file's, from steps 2 and "
                      "11 of kinds/crc/README.md), notes (text as one line, md as written, where), boards; role: "
                      "'library', or 'hardware' for the board's CRC unit, driven by "
                      "our code and not a library (its library is null and its note says so, in its name cell every time); "
                      "a hardware row is a row of the same table, after the libraries of its CRC, and with weights it is "
                      "scored like any row (method-crc.html#log-2026-11-25-series-2); a filter on the kind of row "
                      "leaves it out. table 'RAM (copied at start by the image)': a library's table moved from flash to RAM "
                      "by our build (step 11), told apart from libraries that build their table in RAM themselves",
    "rows": "per board and configuration with a cycles result: flash_bytes (the table in flash plus the code at -O2 for "
            "the board's core) and ram_bytes (its size result, from the configuration's crc-sizes record; a table copied to RAM counts in both), "
            "the record its cycles result names, cycles and per_byte (its values); hardware rows only on the boards "
            "that have the unit",
    "baseline": "per board and CRC: the reference of that CRC (our row of role 'baseline'), timed in the same images, "
                "cycles and per_byte over all images of the board's configurations of that CRC (its cycles result)",
    "cycles": "cycles[cache][offset][length]: [min, max] over the eight placements, first pass, of the mean of the "
              "scenario's 256 calls (the first call included), in cycles; cache on/off, offset 0 (an 8-byte boundary) "
              "or 1, length 1 to 1024 bytes (the record's results, len<N>/offset<K>/cache_<off|on>)",
    "per_byte": "per_byte[cache][offset]: [min, max] over the eight placements, first pass, of (mean at 1024 bytes - "
                "mean at 256 bytes) / 768",
    "ranges": "a difference between two rows is a difference only where their ranges do not overlap "
              "(method-crc.html#log-2026-11-25-ranges); the rows are the libraries by name, then the board's CRC "
              "unit, not ranked",
    "not_here": "the second pass and the minimum, maximum and first call of each scenario: in the records",
}


def load(root=ROOT):
    """[(id, use, {key: result}, ours)]: the libraries' configurations by name, then our own rows by name"""
    def by_name(cs):
        return sorted(cs, key=lambda x: x[1]["full_name"].lower())
    out = []
    for d, use, res in by_name(config_files.configs(root, "crc", config_files.as_written)):
        if use.get("role"):
            sys.exit(f"{d}: a library's configuration has no role")
        out.append((use["id"], use, res, False))
    for d, use, res in by_name(config_files.ours(root, "crc", config_files.as_written)):
        if use.get("role") not in ("baseline", "row"):
            sys.exit(f"{d}: our own CRC row's role must be baseline or row")
        out.append((use["id"], use, res, True))
    return ref_rows.remake(out, "crc", root)   # our reference: its range from the records in this tree


def record(path, cache={}):
    """a record a result names, for the series' facts only"""
    if path not in cache:
        cache[path] = json.load(open(os.path.join(ROOT, path), encoding="utf-8"))
    return cache[path]


def width(crc):
    """a CRC's width from its name (CRC-32/..., 32): the page's order of the CRCs, the widest first"""
    m = re.match(r"CRC-(\d+)", crc)
    return -int(m.group(1)) if m else 0


def build(root=ROOT):
    cs = load(root)
    rel, lmap = tools_version.release(ROOT), tools_version.library_map(ROOT)
    cyc = [(i, use, r, mine) for i, use, res, mine in cs for r in res.values() if r["test"] == "cycles"]
    # the boards: their facts from the cycles results' run, their method and measure from the records they name
    bfacts = {}
    for i, use, r, mine in cyc:
        d = SITE_DIR.get(r["board"], r["board"])   # its records directory, by the board id (a record's path may be dated)
        b = bfacts.setdefault(r["board"], {"d": d, "run": r["run"], "recs": {}, "libs": {}})
        for src in r["source"]:
            b["recs"][src] = record(src)
            if use.get("role") != "baseline":   # a baseline is timed in the images of the record it shares
                b["libs"][src] = use.get("library") or use.get("full_name") or use.get("name")
    boards = []
    for bid in sorted(bfacts, key=lambda x: (crc_tables.PAGE_ORDER.index(bfacts[x]["run"]["board"])
                                             if bfacts[x]["run"]["board"] in crc_tables.PAGE_ORDER else 99, x)):
        f = bfacts[bid]
        run, recs, libs = f["run"], list(f["recs"].values()), [f["libs"].get(k) for k in f["recs"]]
        b = dict({"id": bid, "records_dir": f["d"], "name": run["board"], "board_decoded": run["board_decoded"],
                  "core": run["core"], "clock_hz": run["clock_hz"],
                  "note_cache_off": crc_tables.before_off(run["board"], run["clock_hz"]),
                  "note_hw_unit": crc_tables.hw_unit_note(run["board"], run["clock_hz"])},
                 **crc_tables.method_of(f["d"], recs, libs=libs))
        ids = sorted({measure.measure_id(r) for r in recs})
        if len(ids) != 1:
            sys.exit(f"records/crc/{f['d']}: records of {len(ids)} measure ids ({', '.join(ids)}): one table cannot hold them")
        b["measure"] = ids[0]
        boards.append(b)
    configs, rows, baseline = [], [], []
    by_id = {i: (use, res, mine) for i, use, res, mine in cs}
    for i, use, res, mine in cs:
        if mine and use["role"] == "baseline":
            continue
        hw = mine
        c = {"adapter": use["config"], "id": i, "variant_of": use.get("variant_of"), "name": use["full_name"],
             "lang": use["lang"], "library": None if hw else use["library"], "crc": use["crc"], "class": use["class"],
             "table": use["table"], "role": "hardware" if hw else "library"}
        if hw:
            c["note"] = crc_tables.HW_TEXT
        c["tools"] = tools_version.tools_of(rel, lmap, "crc", use["config"])
        c["notes"] = [{"text": config_files.note_text(n["text"], ROOT), "md": n["text"], "where": n["where"]}
                      for n in use.get("notes") or [] if not (hw and n["text"] == crc_tables.HW_TEXT)]
        c["boards"] = [{"id": x["id"], "why": x.get("why")} for x in use.get("boards") or []]
        configs.append(c)
    crcs = sorted({c["crc"] for c in configs}, key=lambda x: (width(x), x))
    for b in boards:
        for c in configs:
            res = by_id[c["id"]][1]
            cy, sz = res.get(f"cycles|{b['id']}||1"), res.get(f"size|{b['id']}||1")
            if not cy:
                continue
            rows.append({"board": b["id"], "adapter": c["adapter"],
                         "flash_bytes": (sz or {}).get("values", {}).get("flash_bytes"),
                         "ram_bytes": (sz or {}).get("values", {}).get("ram_bytes"), "record": cy["source"][0],
                         "cycles": cy["values"]["cycles"], "per_byte": cy["values"]["per_byte"]})
        for i, use, res, mine in cs:   # the baseline of each CRC: our reference timed in the libraries' images
            if mine and use["role"] == "baseline":
                cy = res.get(f"cycles|{b['id']}||1")
                if cy:
                    baseline.append({"board": b["id"], "crc": use["crc"], "cycles": cy["values"]["cycles"],
                                     "per_byte": cy["values"]["per_byte"]})
    baseline.sort(key=lambda x: ([y["id"] for y in boards].index(x["board"]), crcs.index(x["crc"])))
    srcs = [record(s) for _, _, r, _ in cyc for s in r["source"]]
    return {"schema": "crc-data/3",
            "about": ABOUT,
            "source": {"records": "records/crc", "commits": sorted({r["bench_commit"] for r in srcs}),
                       "toolchain_image": sorted({r["toolchain_image"] for r in srcs})},
            "boards": boards, "crcs": crcs, "configurations": configs, "rows": rows, "baseline": baseline}


def build_refusals():
    """what site/build.py refuses to build on (site/kinds.json "module"): this kind's data or pages not as written"""
    if open(OUT).read() != text():
        return ["build refused: site/data/crc.json is not up to date (python3 -I site/crc_data.py --write)"]
    return []


def text():
    return json.dumps(build(), indent=1, ensure_ascii=False) + "\n"


if __name__ == "__main__":
    if sys.argv[1:] == ["--write"]:
        open(OUT, "w").write(text())
    elif sys.argv[1:] == ["--check"]:
        ok = os.path.exists(OUT) and open(OUT).read() == text()
        print(f"site/data/crc.json: {'up to date' if ok else 'not up to date (python3 -I site/crc_data.py --write)'}")
        sys.exit(0 if ok else 1)
    elif not sys.argv[1:]:
        print(text(), end="")
    else:
        sys.exit(__doc__)
