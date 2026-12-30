#!/usr/bin/env python3
"""The data of the timers comparison page (site/data/timers.json), its results page's tables (site/timers_tables.py)
and the MCP server, from each configuration's own files (site/config_files.py): libs/<lib>/timers/<unit>/configs/<id>/
and our own rows' kinds/timers/ours/configs/<id>/ (use.json and results/*.json, written from the records by the
tools). Every number is a result file's; of the records the result files name, only the series' facts are read (the
measure id), as site/gen_libdata.py reads the ring buffers' boards. The texts are those of the results page's tables
(site/timers_tables.py): per board and configuration, each scenario of the interrupt sweep (S1, S2: its class and what
was found or observed; "not applicable" with its use file's reason where the configuration has no result of it: a
library is tested only in the use its documentation covers), the longest wait of an interrupt (where the
configuration takes interrupts off as built: its use file's masks), the coverage and the record; the bytes of the
one-context series (flash, static RAM, RAM per alarm, the kernel stubs counted apart); its cycles (per board,
configuration and operation the six cells: 1, 10 and 100 pending alarms, cache on and off; the reference timed in the
same images; the configurations not timed, with why). Beside the texts, the numbers the page's weights score: the
bytes, and each cycle cell's range [lo, hi] before rounding.
Usage: python3 -I site/timers_data.py [--write|--check]      (default: print it)
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import config_files   # noqa: E402
import kindgen        # noqa: E402
import lock_pin       # noqa: E402  (a library's version: its pin in the kind's libs.lock)
import timers_tables as t   # noqa: E402
import measure   # noqa: E402
import tools_version   # noqa: E402

OUT = os.path.join(HERE, "data/timers.json")


def result(res, test, board, mode=None):
    return res.get(f"{test}|{board}|{mode or ''}|1")


def load(root=ROOT):
    """[(id, use, {key: result}, ours)]: the libraries' configurations by name, then our own rows by name"""
    return kindgen.load(root, "timers", ("baseline", "row", "control"),
                        each=lambda d, use: dict(use, _lib=d.split(os.sep)[1]))   # the library: its directory under libs/


def series(path, cache={}):
    """the measure id of a record a result names (site/measure.py)"""
    if path not in cache:
        cache[path] = measure.measure_id(kindgen.record(path))
    return cache[path]


def calls(rec):
    """how many calls each number of a cycles record is the mean of, as (cache off, cache on): its calls_per_case
    (records since tools-v1.21.51), else its runs"""
    n = rec.get("calls_per_case") or {"off": rec["runs"], "on": rec["runs"]}
    return n["off"], n["on"]


def reading(v):
    """a declared reading of a use file ({quote, where}, or {class, quote?, where?, note?}) as the data carries it"""
    if not isinstance(v, dict):
        return None
    if v.get("text"):   # our words alone ({text, where}): a note
        return {"note": {"text": v["text"], "where": v.get("where")}}
    out = {k: v[k] for k in ("class", "quote", "where") if v.get(k)}
    if isinstance(v.get("note"), dict):
        out["note"] = {"text": v["note"]["text"], "where": v["note"].get("where")}
    return out or None


def why(v):
    """the reason a reading gives, in the words of whoever wrote them: the library's own in quotes, ours as they are"""
    v = v or {}
    if v.get("text"):
        return v["text"]
    if v.get("note"):
        return v["note"]["text"]
    return f"“{v['quote']}”" if v.get("quote") else None


def scen_na(use, scen):
    """a scenario the configuration has no result of: its use file's reason ("not applicable", the reviewer's ruling
    of 2026-12-12), or "not tested" where the use file gives none"""
    r = why((use.get("scenarios") or {}).get(scen))
    if not r:
        return {"class": "na", "text": "not tested", "tone": "", "badge": None, "short": "not tested", "short_badge": None}
    # "not applicable" is the cell's status, a neutral badge (tone "na"): a phone's compact table shows it alone
    text, b = f"not applicable ({r})", [0, len("not applicable")]
    return {"class": "na", "text": text, "tone": "na", "badge": b, "short": text, "short_badge": b}


def board_facts(root=ROOT):
    """{board id: run}: our reference's stored cycles results, which hold the board's facts (name, description, clock)
    whether or not its row is shown (site/ref_rows.py drops the row on a board where no configuration's record is)"""
    out = {}
    for _, use, res in config_files.ours(root, "timers", config_files.as_written):
        if use.get("role") == "baseline":
            for r in res.values():
                if r["test"] == "cycles":
                    out.setdefault(r["board"], r["run"])
    return out


def board_of(run):
    return t.board_name({"board": run["board"], "board_decoded": run.get("board_decoded")})[0]


def data(root=ROOT):
    cs = load(root)
    rel, lmap = tools_version.release(ROOT), tools_version.library_map(ROOT)
    allres = [(i, use, r, mine) for i, use, res, mine in cs for r in res.values()]
    # the boards: their facts from the cycles results' run (name, description, clock), else from our reference's
    # stored result; the sweep's from its results
    runs = {}
    for _, _, r, _ in allres:
        if r["test"] == "cycles":
            runs.setdefault(r["board"], r["run"])
    for b, run in board_facts(root).items():
        runs.setdefault(b, run)
    bname = {bid: board_of(run) for bid, run in runs.items()}
    boards = {}
    for _, _, r, _ in allres:
        if r["test"] != "isr":
            continue
        run, v = runs[r["board"]], r["values"]
        b = bname[r["board"]]
        bd = boards.setdefault(b, {"name": b, "desc": run["board_decoded"], "mhz": round(run["clock_hz"] / 1e6),
                                   "sweep": None, "sweep_more": "", "bundle": v["bundle"], "preview": False})
        bd["preview"] = bd["preview"] or v.get("run_mode") == "smoke"
    order = sorted(boards, key=lambda b: kindgen.page_key(b, b))   # the pages' order, others after them by name
    shown = [(i, use, res, mine) for i, use, res, mine in cs]
    cells = {}
    for bid, b in bname.items():
        if b not in boards:
            continue
        sweeps = {}   # {configuration: what its sweep on this board was}
        for i, use, res, mine in shown:
            if not any(x["id"] == bid and not x.get("why") for x in use.get("boards") or []):
                continue
            rs = {sc: result(res, "isr", bid, sc) for sc in ("S1", "S2")}
            if not any(rs.values()) and not use.get("scenarios"):
                continue
            cell = {}
            for sc, r in rs.items():
                if not r:
                    cell[sc] = scen_na(use, sc)
                    continue
                v = r["values"]
                text, tone, short = t.scen_cell(v, sc, None, use), t.scen_tone(v), t.scen_short(v, use)
                cell[sc] = {"class": v["class"], "text": text, "tone": tone, "badge": t.verdicts.badge(text, tone),
                            "short": short, "short_badge": t.verdicts.badge(short, tone)}
            got = [r for r in rs.values() if r]
            if got:
                cell["wait"] = t.wait_cell([r["values"] for r in got]) if use.get("masks") else "–"
                cell["coverage"] = t.cover_cell(got[0]["values"])
                cell["record"] = got[0]["source"][0]
                sweeps[use["config"]] = t.swept(got[0]["values"])
            else:   # neither scenario applies: nothing of the sweep is shown for it
                cell.update(wait="not applicable", coverage="not applicable", record=None)
            cells.setdefault(b, {})[use["config"]] = cell
        # what each row's sweep was: the board's line, and the row's own note where it is not the whole sweep; marked:
        # the board's rows differ, so each row's note stands in the board's table too
        boards[b]["sweep"], boards[b]["sweep_more"], differ = t.board_sweep(sweeps.values())
        for a, cell in cells[b].items():
            sw = sweeps.get(a)
            cell.update(sweep=t.sweep_note(sw) if sw else None, marked=bool(sw) and differ, thinned=bool(sw) and t._thinned(sw))
    configs, claims = [], []
    for i, use, res, mine in shown:
        if mine and use["role"] == "baseline" and not any(r["test"] == "isr" for r in res.values()):
            continue
        c = {"adapter": use["config"], "id": i, "name": use["full_name"], "library": None if mine else use["_lib"],
             "licence": None if mine else use.get("licence"), "ours": mine, "masks": bool(use.get("masks")),
             "version": None if mine else lock_pin.version(root, "timers", use),
             "tools": tools_version.tools_of(rel, lmap, "timers", use["config"])}
        c["use"] = {k: reading(use.get(k)) for k in ("interrupts", "concurrent_contexts", "masks", "not_timed")}
        c["use"]["contract"] = {k: reading(v) for k, v in (use.get("contract") or {}).items()}
        c["use"]["scenarios"] = {k: reading(v) for k, v in (use.get("scenarios") or {}).items()}
        c["use"]["boards"] = [{"id": x["id"], "why": x.get("why")} for x in use.get("boards") or []]
        c["notes"] = [{"text": config_files.note_text(n["text"], ROOT), "md": n["text"], "where": n["where"]}
                      for n in use.get("notes") or []]
        if use["config"] in t.FLASH_NOTE:   # in the row's "more", on the comparison page and in the MCP server
            c["notes"].append({"text": t.FLASH_NOTE[use["config"]], "md": t.FLASH_NOTE[use["config"]], "where": ""})
        configs.append(c)
        if not mine:   # what each library documents of each point: the results page's table
            for k, v in list((use.get("contract") or {}).items()) + list((use.get("scenarios") or {}).items()):
                note = v.get("note") or {}
                claims.append({"adapter": use["config"], "point": t.POINT_TEXT.get(k, k),
                               "documented": note.get("text") or (f"“{v['quote']}”" if v.get("quote") else ""),
                               "source": note.get("where") or v.get("where") or "", "class": v.get("class", "")})
    return {"kind": "timers", "series": "the interrupt sweep (S1, S2), bundle 400",
            "boards": [boards[b] for b in order], "configs": configs, "cells": cells, "claims": claims,
            "sizes": sizes(cs, bname), "ops": [{"op": o, "name": n} for o, n in t.OPS], "ns": t.CYCLE_NS,
            "ref_name": t.COST_REF_NAME, "cycles": cycles(cs, bname)}


def sizes(cs, bname):
    """{board: {cpu, opt, timer_n, preview, rows: {adapter: texts, their values and the record}}} of the size results:
    the libraries, our row, then the reference; each row's record is the one its size result names"""
    out = {}
    order = [x for x in cs if not x[3]] + [x for x in cs if x[3] and x[1]["role"] == "row"] + \
            [x for x in cs if x[3] and x[1]["role"] == "baseline"]
    for i, use, res, mine in order:
        for r in res.values():
            if r["test"] != "size":
                continue
            b = bname[r["board"]]
            z = out.setdefault(b, {"cpu": r["run"]["cpu"], "opt": r["run"]["opt"], "timer_n": r["run"]["timer_n"],
                                   "preview": False, "rows": {}})
            # one header per board: with size records per configuration, each result carries its own build facts
            head = {k: r["run"][k] for k in ("cpu", "opt", "timer_n")}
            if head != {k: z[k] for k in head}:
                sys.exit(f"timers, board {b}: the size result of {use['config']} is built for {head}, the board's "
                         f"others for {({k: z[k] for k in head})}: one table header cannot hold both")
            z["rows"][use["config"]] = dict(t.size_cells(r["values"]), values=size_values(r["values"]),
                                            record=r["source"][0])
    return {b: out[b] for b in t.crc_tables.PAGE_ORDER if b in out}


def size_values(z):
    """the bytes the comparison page's weights score (compare-timers.js): flash, static RAM, and RAM per alarm with
    our adapter's own storage per alarm, as the cell shows them together (and that storage alone, for the RAM at N
    the page writes out); the kernel stubs counted apart are not in it"""
    return {"flash": z["flash_bytes"], "ram_static": z["ram_static_bytes"],
            "ram_per_alarm": z["ram_per_alarm_bytes"] + (z.get("adapter_per_alarm_bytes") or 0),
            "adapter_per_alarm": z.get("adapter_per_alarm_bytes") or 0}


def six(v, op):
    """the six [lo, hi] of one operation (N = 1, 10, 100 with the cache on, then off), None where there is none"""
    return [((v.get(op) or {}).get(c) or {}).get(str(n)) for c in ("on", "off") for n in t.CYCLE_NS]


def cycles(cs, bname):
    """{board: {desc, mhz, measure, preview, rows: {adapter: {record, ops: {op: six texts}, values: {op: six [lo, hi]}}},
    reference: {op: six texts}, not_timed: {adapter: why}}} of the cycles results; the reference gives its row's numbers
    only (its stored run holds the board's facts alone): the code location and preview come from the configurations' own
    results, the code location from the first of them"""
    out = {}
    for i, use, res, mine in cs:
        ref = mine and use["role"] == "baseline"
        for r in res.values():
            if r["test"] != "cycles":
                continue
            b = bname[r["board"]]
            cb = out.setdefault(b, {"desc": r["run"]["board_decoded"], "mhz": round(r["run"]["clock_hz"] / 1e6),
                                    "ids": {}, "preview": False, "rows": {}, "reference": {}, "not_timed": {}})
            for s in r["source"]:
                cb["ids"].setdefault(calls(kindgen.record(s)), set()).add(series(s))
            if not ref:
                cb.setdefault("code", r["run"].get("code_location"))
                cb["preview"] = cb["preview"] or r["run"].get("mode") != "series"
            v = r["values"]
            if ref:
                cb["reference"] = {op: c for op, _ in t.OPS for c in [[t.range_text(x) for x in six(v, op)]]
                                   if any(x != "–" for x in c)}
            else:
                cb["rows"][use["config"]] = {"record": r["source"][0],
                                             "ops": {op: [t.range_text(x) for x in six(v, op)] for op in v},
                                             "values": {op: six(v, op) for op in v}}
    for i, use, res, mine in cs:   # a configuration declared on a board and not timed there, with why
        if use.get("not_timed"):
            for x in use.get("boards") or []:
                b = bname.get(x["id"])
                if b in out:
                    out[b]["not_timed"][use["config"]] = why(use["not_timed"]) or ""
    for b, cb in out.items():
        # one measure id per number of calls timed (the Raspberry Pi Pico 2's records since tools-v1.21.51 time fewer with
        # the cache off, method-timers.md); two among records with the same number stop the build, as in every kind
        ids = cb.pop("ids")
        cb["measure"] = ", ".join(kindgen.one_measure(ids[k], f"timers, board {b}, {k} calls") for k in sorted(ids, reverse=True))
        cb.setdefault("code", None)
    return {b: {k: out[b][k] for k in ("desc", "mhz", "code", "measure", "preview", "rows", "reference", "not_timed")}
            for b in t.crc_tables.PAGE_ORDER if b in out}


def build_refusals():
    """what site/build.py refuses to build on (site/kinds.json "module"): this kind's data or pages not as written"""
    if open(OUT).read() != text():
        return ["build refused: site/data/timers.json is not up to date (python3 -I site/timers_data.py --write)"]
    if len(set(t.page_text(os.path.join(ROOT, t.PAGE)))) != 1:
        return [f"build refused: {t.PAGE} is not up to date (python3 -I site/timers_tables.py --write {t.PAGE})"]
    return []


def text(root=ROOT):
    return json.dumps(data(root), indent=1, ensure_ascii=False) + "\n"


def main():
    a = sys.argv[1:]
    if a == ["--write"]:
        open(OUT, "w").write(text())
        return 0
    if a == ["--check"]:
        ok = os.path.exists(OUT) and open(OUT).read() == text()
        print(f"{OUT}: " + ("up to date" if ok else "not up to date (python3 -I site/timers_data.py --write)"))
        return 0 if ok else 1
    if a:
        sys.exit(__doc__)
    print(text(), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
