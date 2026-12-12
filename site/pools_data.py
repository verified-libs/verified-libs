#!/usr/bin/env python3
"""Write site/data/pools.json, the data of the pools kind for the comparison
page, its results page and the MCP server, from each configuration's own files
(site/config_files.py): libs/<lib>/pools/<unit>/configs/<id>/ and our own rows'
kinds/pools/ours/configs/<id>/ (use.json and results/*.json, written from the
records by the tools), so that it cannot drift from them: site/build.py
refuses to build if the file is not what this program writes. Every number is
a result file's; of the records the result files name, only the series' facts
are read (the commit measured at, the toolchain image, the measure id, the
method version), as site/gen_libdata.py reads the ring buffers' boards.

Usage: python3 -I site/pools_data.py [--write | --check]
         (no argument: print the file; --write: write it; --check: exit 1 if
         it is not up to date)

Where each field comes from is in ABOUT below, which the file carries.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import config_files   # noqa: E402
import crc_data      # noqa: E402  (the board ids of the site)
import crc_tables    # noqa: E402  (the board order, the sentence above a board's cache-off numbers)
import pools_isr     # noqa: E402
import pools_tables as t   # noqa: E402  (the kind's texts: scenarios, labels)
import measure   # noqa: E402
import series_info   # noqa: E402
import tools_version   # noqa: E402

OUT = os.path.join(ROOT, "site/data/pools.json")
ABOUT = {
    "published": "false while there is no cycles result: the first board series is not published yet",
    "boards": "per board with a cycles result: id (the board's id on the site's other kinds), records_dir, and the "
              "result's run: board, board_decoded, core and clock_hz; note_cache_off: the sentence the CRC results page "
              "puts above the board's cache-off numbers (site/crc_tables.py, before_off), or null; measure and "
              "method_version: of the records its results name (one each, or the data is refused)",
    "scenarios": "the scenarios of kinds/pools/README.md (\"The image\"), with what is timed, in one line each; "
                 "'init' is one call",
    "configurations": "per configuration (libs/<lib>/pools/<unit>/configs/<id>/use.json; our row of role 'row' from "
                      "kinds/pools/ours/configs/), the libraries by name, then our row: adapter, id, its name (full_name), "
                      "language, library, pin, licence and the lock as built; role: 'library', or 'ours' for our "
                      "reference free list with interrupts off (not a library, labelled in its name cell every time; "
                      "scored like any row; a filter on the kind of row leaves it out); documented_interrupts: what the "
                      "library documents about use from interrupts and threads (its use file's 'documented'), with its "
                      "source: shown as documented, NOT tested (the series is one context), and used in no filter and "
                      "no score; use: its use file's readings, each {quote, where} (documented, interrupts, concurrent, "
                      "masks with masks_boards: the boards it takes interrupts off on, null for every board) and the "
                      "boards it declares (a board with a why: not applicable there); notes: its use file's notes, text "
                      "as one line, md as written, where",
    "baseline_documented": "the baseline's (our row of role 'baseline') 'documented', shown in the baseline's row",
    "rows": "per board and configuration with a cycles result there: flash_bytes and ram_bytes (its size result: code "
            "and constant data; RAM beyond the 1056 bytes of blocks and canaries; kinds/pools/README.md, \"Sizes\"), "
            "the record its cycles result names, and cycles (the result's values)",
    "cycles": "cycles[cache][key]: [min, max] over the eight placements, first pass, of the mean of the scenario's calls "
              "(the first call included), in cycles, the counter-read overhead subtracted; key 'init' (one call) or "
              "'<scenario>/<alloc|free>'; null where the scenario has no such call (empty/free)",
    "baseline": "per board: the reference free list (ours, not a library; our row of role 'baseline'), timed in the "
                "same images, cycles over all images of the board's library configurations (its cycles result)",
    "ranges": "a difference between two rows is a difference only where their ranges do not overlap "
              "(method-crc.html#log-2026-11-25-ranges); the rows are the libraries by name, then our row, not ranked",
    "not_here": "the second pass and the minimum, maximum and first call of each scenario: in the records",
}


ISR_ABOUT = {
    "configurations": ABOUT["configurations"].replace(
        "shown as documented, NOT tested (the series is one context), and used in no filter and no score",
        "shown as documented (the timing series is one context; whether it holds is tested by the concurrency series, "
        "each row's 'isr'), and used in no score; a filter keeps the libraries whose 'interrupts' is declared"),
    "isr": "per row: the concurrency series (its isr result, from records/pools-isr, "
           "method-pools.html#log-2026-11-27-isr): class "
           "('within' its documentation, 'ours', 'outside' its documentation, 'control'); result: for 'within' and "
           "'ours' passed or what was observed, for 'outside' only what was observed (never a verdict: the library was "
           "used in a way it does not document), for a control caught or not; trials; observed (kinds); "
           "irq_wait_cycles {off, on}, where the configuration takes interrupts off as built: the longest time an "
           "interrupt waited; coverage [instructions reached, instructions]; record. Used in no score; the comparison "
           "page offers a filter on it. null where the row has no isr result: a library is tested only in the use its "
           "documentation covers, so one that declares no use from interrupts has none (\"not applicable\", "
           "method-pools.html#log-2026-12-12-not-applicable)",
    "isr_variants": "per row, where the series has one: another build of the same library, a configuration of its "
                    "own in the concurrency series and not the build the row's numbers come from (C_Allocator with its "
                    "lock option ALLOC_LOCK_CMSIS_RTOS2; a configuration whose use file names its base in variant_of): "
                    "adapter, name, documented_interrupts, and its result in the form of 'isr'",
    "variants": "those configurations: adapter, id, variant_of, name, and their notes (why they are there)",
    "baseline_isr": "per board: the reference free list without a lock, which the concurrency series runs as a "
                    "control (it must be caught), in the form of 'isr'",
    "isr_controls": "per board: our two broken interrupts-off builds of the reference, the series' other controls",
}


def normal(raw, root, path):
    """a pools result file as the data reads it: its keys, its values as they are, its file and its records"""
    out = {k: raw.get(k) for k in ("test", "board", "mode", "cores", "date", "tools", "records_in_release", "run")}
    out.update(file=os.path.relpath(path, root), source=list(raw.get("source") or []), values=raw.get("values"))
    return out


def reading(v):
    """a declared field of a use file ({quote, where}) as the data carries it, or None"""
    return {"quote": v.get("quote"), "where": v.get("where")} if isinstance(v, dict) and v.get("where") else None


def documented(use):
    """what the library documents about use from interrupts and threads, in the form the pages had it: text, source"""
    d = use.get("documented")
    return {"text": d["quote"], "source": None if d.get("where") in (None, "", "-", "–") else d["where"]} \
        if isinstance(d, dict) and d.get("quote") else None


def notes(use):
    """a configuration's notes (its use file's): the text as one line (the comparison page), the markdown (the results
    page, whose relative links it keeps) and where it comes from"""
    return [{"text": config_files.plain(n["text"], "site/content", ROOT)[0], "md": n["text"], "where": n["where"]}
            for n in use.get("notes") or []]


def load(root=ROOT):
    """[(id, use, {key: result}, ours)]: the libraries' configurations by name, then our own rows by name"""
    def by_name(cs):
        return sorted(cs, key=lambda x: (x[1].get("full_name") or x[1]["name"]).lower())
    libs = by_name(config_files.configs(root, "pools", normal))
    mine = by_name(config_files.ours(root, "pools", normal))
    out = []
    for d, use, res in libs:
        if use.get("role"):
            sys.exit(f"{d}: a library's configuration has no role")
        out.append((use["id"], use, res, False))
    for d, use, res in mine:
        if use.get("role") not in ("baseline", "row", "control"):
            sys.exit(f"{d}: our own row's role must be baseline, row or control")
        out.append((use["id"], use, res, True))
    return out


def series(path, cache={}):
    """the series' facts of a record a result names: (commit, toolchain image, measure id, method version)"""
    if path not in cache:
        r = json.load(open(os.path.join(ROOT, path), encoding="utf-8"))
        cache[path] = (r["bench_commit"], r.get("toolchain_image"), measure.measure_id(r),
                       series_info.method_version(r["schema"]) if r.get("schema", "").startswith("pools-bench") else None)
    return cache[path]


def result(res, test, board):
    return res.get(f"{test}|{board}||1")


def build(root=ROOT):
    cs = load(root)
    site_dir = {v: k for k, v in crc_data.SITE_ID.items()}   # board id -> records directory
    rel, lmap = tools_version.release(ROOT), tools_version.library_map(ROOT)
    cyc_results = [r for _, _, res, _ in cs for r in res.values() if r["test"] == "cycles"]
    # the boards: those with a cycles result, in the order of the other kinds' pages; their facts from the result
    # files' "run", their measure id from the records named (one per board, so a table never holds two)
    bfacts = {}
    for r in cyc_results:
        run = r["run"]
        b = bfacts.setdefault(r["board"], {"id": r["board"], "records_dir": site_dir.get(r["board"], r["board"]),
                                           "name": run["board"], "board_decoded": run["board_decoded"],
                                           "core": run["core"], "clock_hz": run["clock_hz"],
                                           "note_cache_off": crc_tables.before_off(run["board"], run["clock_hz"]),
                                           "ids": set(), "versions": set()})
        for src in r["source"]:
            _, _, mid, ver = series(src)
            b["ids"].add(mid)
            b["versions"].add(ver)
    boards = []
    for bid in sorted(bfacts, key=lambda x: (crc_tables.PAGE_ORDER.index(bfacts[x]["name"])
                                             if bfacts[x]["name"] in crc_tables.PAGE_ORDER else 99, x)):
        b = bfacts[bid]
        ids, versions = sorted(b.pop("ids")), sorted(b.pop("versions"))
        if len(ids) != 1:
            sys.exit(f"pools, board {bid}: records of {len(ids)} measure ids: one table cannot hold them")
        if len(versions) != 1:
            sys.exit(f"pools, board {bid}: records of more than one method version")
        b["measure"], b["method_version"] = ids[0], versions[0]
        boards.append(b)
    bids = [b["id"] for b in boards]
    by_id = {i: (use, res, mine) for i, use, res, mine in cs}
    configs, variants = [], {}
    for i, use, res, mine in cs:
        if use.get("variant_of"):
            if use["variant_of"] not in by_id:
                sys.exit(f"pools: {i} is a variant of {use['variant_of']}, which has no configuration")
            variants.setdefault(use["variant_of"], []).append(i)
            continue
        if mine and use["role"] != "row":
            continue
        c = {"adapter": use["config"], "id": i, "name": use["full_name"], "lang": use.get("lang"),
             "library": use.get("library"), "pin": use.get("pin"), "licence": use.get("licence"), "lock": use.get("lock"),
             "role": "ours" if mine else "library", "documented_interrupts": documented(use),
             "tools": tools_version.tools_of(rel, lmap, "pools", use["config"])}
        if mine:
            c["note"] = t.OURS_LABEL
        c["use"] = {"documented": reading(use.get("documented")), "interrupts": reading(use.get("interrupts")),
                    "concurrent": reading(use.get("concurrent_contexts")), "masks": reading(use.get("masks")),
                    "masks_boards": (use.get("masks") or {}).get("boards") or None,
                    "boards": [{"id": b["id"], "why": b.get("why")} for b in use.get("boards") or []]}
        c["notes"] = notes(use)
        configs.append(c)
    rows, baseline, baseline_isr, isr_controls = [], [], [], []
    isr_any = any(r["test"] == "isr" for _, _, res, _ in cs for r in res.values())

    def isr_of(use, res, bid):
        r = result(res, "isr", bid)
        return pools_isr.summary(r["values"], r["source"][0], pools_isr.masks(use, bid)) if r else None
    for bid in bids:
        for c in configs:
            use, res, _ = by_id[c["id"]]
            cy, sz = result(res, "cycles", bid), result(res, "size", bid)
            if not cy:
                continue
            row = {"board": bid, "adapter": c["adapter"], "flash_bytes": (sz or {}).get("values", {}).get("flash_bytes"),
                   "ram_bytes": (sz or {}).get("values", {}).get("ram_bytes"), "record": cy["source"][0],
                   "cycles": cy["values"]}
            if isr_any:
                row["isr"] = isr_of(use, res, bid)
                var = [dict({"adapter": by_id[v][0]["config"], "name": by_id[v][0]["full_name"],
                             "documented_interrupts": documented(by_id[v][0])}, **isr_of(by_id[v][0], by_id[v][1], bid))
                       for v in variants.get(c["id"], []) if result(by_id[v][1], "isr", bid)]
                if var:
                    row["isr_variants"] = var
            rows.append(row)
        for i, use, res, mine in cs:
            if not mine:
                continue
            if use["role"] == "baseline":
                cy = result(res, "cycles", bid)
                if cy:
                    baseline.append({"board": bid, "cycles": cy["values"]})
                s = isr_of(use, res, bid)
                if s:
                    baseline_isr.append(dict({"board": bid}, **s))
            elif use["role"] == "control":
                s = isr_of(use, res, bid)
                if s:
                    isr_controls.append(dict({"board": bid, "adapter": use["config"], "name": use["full_name"]}, **s))
    base_use = next((use for _, use, _, mine in cs if mine and use["role"] == "baseline"), None)
    commits = sorted({series(src)[0] for r in cyc_results for src in r["source"]})
    images = sorted({series(src)[1] for r in cyc_results for src in r["source"]})
    out = {"schema": "pools-data/2"}
    out.update({"about": ABOUT, "published": bool(cyc_results),
                "source": {"records": "records/pools", "commits": commits, "toolchain_image": images},
                "blocks": 32, "block_size": 32,
                "scenarios": [{"key": "init", "text": t.INIT_TEXT}] + [{"key": k, "text": x} for k, x in t.SCENARIOS],
                "boards": boards, "configurations": configs, "rows": rows, "baseline": baseline,
                "baseline_documented": documented(base_use) if base_use and cyc_results else None})
    if isr_any:   # only with results of the concurrency series: without them the file is as before
        out["about"] = dict(ABOUT, **{k: v for k, v in ISR_ABOUT.items()
                                      if k != "isr_variants" or any(r.get("isr_variants") for r in rows)})
        isr_srcs = [src for _, _, res, _ in cs for r in res.values() if r["test"] == "isr" for src in r["source"]]
        out["isr_source"] = {"records": "records/pools-isr", "commits": sorted({series(src)[0] for src in isr_srcs}),
                             "board_notes": {b["id"]: pools_isr.BOARD_NOTE[b["records_dir"]] for b in boards
                                             if b["records_dir"] in pools_isr.BOARD_NOTE
                                             and any(r["test"] == "isr" and r["board"] == b["id"]
                                                     for _, _, res, _ in cs for r in res.values())}}
        if variants:   # another build of a library, shown in its base's row: its notes say why it is there
            out["variants"] = [{"adapter": by_id[v][0]["config"], "id": v, "variant_of": base, "name": by_id[v][0]["full_name"],
                                "notes": notes(by_id[v][0])} for base, vs in variants.items() for v in vs]
        out["baseline_isr"] = baseline_isr
        out["isr_controls"] = isr_controls
    return out


def text(root=ROOT):
    return json.dumps(build(root), indent=1, ensure_ascii=False) + "\n"


def main():
    a = sys.argv[1:]
    if a == ["--write"]:
        open(OUT, "w").write(text())
    elif a == ["--check"]:
        ok = os.path.exists(OUT) and open(OUT).read() == text()
        print(f"site/data/pools.json: {'up to date' if ok else 'not up to date (python3 -I site/pools_data.py --write)'}")
        return 0 if ok else 1
    elif not a:
        print(text(), end="")
    else:
        sys.exit(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main())
