#!/usr/bin/env python3
"""The ring buffers' comparison data, site/data/libs.json, made by looping over the configurations' own files
(the reviewer's design, 2026-12-09): one row = one measured configuration = one directory on its library's branch,
libs/<lib>/rb/<unit>/configs/<slug>/, with
  use.json            its declared use from the library's documentation (vl-use/1): producer/consumer modes, cores,
                      interrupt use, zero-copy, whether it states anything on concurrency, each with file:line;
                      the boards it is shown on; the owner's mark; note and finding ids
  results/*.json      one file per result (vl-result/1): test, board, mode, cores, the counts or numbers, date, tools,
                      source; of one (test, board, mode, cores) the newest date counts, and of one date the exact
                      SPMC order check before the earlier one
A row carries its use and its results keyed "test|board|mode|cores"; the page decides each cell by one rule: a
result file, its value; a declared test without one, "not tested"; a test the use file does not declare, "not
applicable". Nothing here names a library. Licence, version, repository and commit: site/data/libs-meta.json
(the units' meta fragments) and the lock files; the boards: benchmark version 2's records (records/bench-v2).

Usage: site/gen_libdata.py [--out FILE]   (reads the repository only; the output is committed)"""
import argparse, glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import series_info   # noqa: E402
import published   # noqa: E402
import measure   # noqa: E402
import tools_version   # noqa: E402
from embargo_strip import strip_embargo   # noqa: E402
import config_files   # noqa: E402
import config_records   # noqa: E402

BOARD_ORDER = ["nrf5340dk", "nucleo-g0b1re", "nucleo-g474re", "nucleo-h723zg", "sam-d20-xpro", "pico2"]
# the boards with two cores a configuration can use (the nRF5340's application and network cores, the RP2350's two
# Cortex-M33); every other board has one: the page shows a two-core use on a board only where it has two
BOARD_CORES = {"nrf5340dk": 2, "pico2": 2}

# lab board name -> firmware board (the prefix of the record file names)
FW = {"nrf5340dk": "nrf5340", "nucleo-g0b1re": "stm32g0b1", "nucleo-g474re": "stm32g474",
      "nucleo-h723zg": "stm32h723", "sam-d20-xpro": "samd20", "pico2": "rp2350"}


def mean(res, scenario, side):
    v = (res.get(scenario + "/cache_on") or {}).get(side)
    return v["mean"] if v else None


def speed_v2(rec):
    """The page's numbers of one version 2 record: placement 0 (first pass), and the range over all
    placements and passes."""
    def numbers(res):
        p64, q64 = mean(res, "block64", "push"), mean(res, "block64", "pop")
        return {"push": mean(res, "single", "push"), "pop": mean(res, "single", "pop"),
                "block": round((p64 + q64) / 128, 2) if p64 and q64 else None,
                "dma_w": mean(res, "dma64", "push"), "dma_r": mean(res, "dma64", "pop")}
    runs = [(im["place"], r["pass"], numbers(r["results"])) for im in rec["images"] for r in im["runs"]]
    out = dict(min(runs, key=lambda x: x[:2])[2])
    if out["push"] is None:   # not available on this core
        return None
    out["range"] = {k: [min(v), max(v)] for k in ("push", "pop", "block", "dma_w", "dma_r")
                    for v in [[n[k] for _, _, n in runs if n[k] is not None]] if v and out[k] is not None}
    return out


def bench_v2(root):
    """lab board -> ({record name: speed}, what the series is), from the board's records (site/config_records.py: the
    archive's records/bench-v2, each replaced by its configuration's newest own copy)."""
    out = {}
    for b, fw in FW.items():
        speeds, info = {}, None
        for f in config_records.files(root, "bench-v2", fw):
            rec = json.load(open(f))
            if rec.get("schema") not in ("rb-bench/2", "rb-bench/3"):   # /3: with option registers (method version 3)
                sys.exit(f"{f}: not a record of benchmark version 2")
            sp = speed_v2(rec)
            if sp:
                speeds[rec["name"]] = sp
            times = [r["time"] for im in rec["images"] for r in im["runs"]]
            one = {"records": f"records/bench-v2/{fw}", "commit": rec["bench_commit"], "passes": rec["passes"],
                   "placements": [im["place"] for im in rec["images"]], "toolchain_image": rec["toolchain_image"],
                   # -O2 is the Makefile's default, which onebuild.sh builds with; the compilers are the image's
                   "opt": "-O2", "far_bytes": rec.get("far_bytes"),
                   # how the numbers were made (site/measure.py): one per board's column, or the series check stops
                   "measure": measure.measure_id(rec),
                   "compiler": "arm-none-eabi-gcc " + rec["toolchain"]["arm_none_eabi_gcc"].split(") ")[1].split()[0],
                   "rustc": rec["toolchain"]["rustc"].split(" (")[0],
                   # the method version of the records and the clock they ran at (site/series_info.py)
                   "clock_mhz": round(rec["clock_hz"] / 1e6), "method_version": series_info.method_version(rec["schema"]),
                   "board_name": rec["board"], "core": rec["core"]}
            # One series per board; after a change of a library its records are measured again at a
            # later commit (lab/tools/bench2-changed.py), so the commits are listed, the oldest first.
            # A board whose records stand under method version 2 (method version 3 changed nothing there) may
            # hold records of method version 3 too: configurations measured again after a library update.
            if info and any(info[k] != one[k] for k in one if k not in ("commit", "method_version")):
                sys.exit(f"{f}: not of the same series as the other records of {fw} ({one})")
            commits = (info["commits"] if info else []) + [(min(times), one["commit"])]
            versions = (info["versions"] if info else {}) | {rec["name"]: one["method_version"]}
            info = dict(one, time=min(times + ([info["time"]] if info else [])), commits=commits, versions=versions)
        if info:
            seen = []
            for _, c in sorted(info.pop("commits")):
                if c not in seen:
                    seen.append(c)
            info["commit"] = ", ".join(seen)
            # the series archived before method version 3 that this board's records replaced, and the sentence
            # the comparison page and the results page put under the board's numbers
            prefix = f"bench-v2/{fw}/"
            info["archived"] = series_info.archived_for(prefix, seen)
            versions = info.pop("versions")
            info["method_version"] = min(versions.values())
            newer = sorted((n for n, v in versions.items() if v > info["method_version"]), key=str.lower)
            unchanged = series_info.unchanged_under_3(prefix)
            if newer and not (info["method_version"] == 2 and unchanged):
                sys.exit(f"records/bench-v2/{fw}: records of method versions 2 and 3 on a board method version 3 changed")
            info["method_text"] = series_info.method_text(info["method_version"], info["clock_mhz"] * 1e6, info["archived"],
                                                          unchanged, newer=newer)
            if newer:
                info["method_3_records"] = newer
        if speeds:
            out[b] = (speeds, info)
    return out


def lock_entries():
    out = {}
    for line in open(os.path.join(ROOT, "firmware/nrf5340-rb-bench/libs.lock")):
        f = line.split()
        if len(f) >= 3 and not line.startswith("#"):
            out[f[0]] = (re.sub(r"\.git$", "", f[1]), f[2])
    return out


def nrf5_lock():
    """The nRF5 SDK (nrf5-sdk.lock): a zip pinned by SHA-256, not a git commit."""
    f = {}
    for line in open(os.path.join(ROOT, "firmware/nrf5340-rb-bench/nrf5-sdk.lock")):
        w = line.split()
        if len(w) == 2 and not line.startswith("#"):
            f[w[0]] = w[1]
    return "https://www.nordicsemi.com/Products/Development-software/nRF5-SDK", "sha256:" + f["sha256"]


def _read(path):
    with open(path) as fh:
        return fh.read()


def plain(md, base):
    """A piece of markdown as one line of text, and its links (site/config_files.py)."""
    return config_files.plain(md, base, ROOT)


def result_notes():
    """[N..] label -> the note of RESULTS.md ("Notes per library"), public text."""
    text = strip_embargo(_read(os.path.join(ROOT, "RESULTS.md")))
    # the section is a fold-out of its own (<details id="notes-per-library">), or, before, a heading
    sec = (re.search(r'^<details id="notes-per-library"[^>]*>\n<summary>.*?</summary>\n(.*?)^</details>', text, re.S | re.M)
           or re.search(r"^### Notes per library\n(.*?)^#{1,3} ", text, re.S | re.M))
    if not sec:
        sys.exit('RESULTS.md has no "Notes per library" section')
    notes = {}
    for m in re.finditer(r"^- \*\*\[(N\d+)\]\*\* (.*?)(?=^- \*\*\[N\d+\]\*\* |\Z)", sec.group(1), re.S | re.M):
        t, links = plain(m.group(2), "")
        notes[m.group(1)] = {"id": m.group(1), "text": t, "links": links}
    return notes


# A published finding of another kind: its configuration is in that kind's data file (the held ones left out), not in
# libs-meta.json. Finding -> (the kind's name, its data file under site/, the configuration's adapter there).
# (the units' fragments page/kind-findings.json, joined by site/gate/join_pages.py)
OTHER_KIND_FINDINGS = {k: tuple(v) for k, v in
                       json.load(open(os.path.join(HERE, "data/kind-findings.json"), encoding="utf-8")).items()}


# one fixed set of fields for a findings entry, whatever its table's row says (the reviewer, 2026-12-15): library,
# affected, fixed_in, defect, found_by (and kind, in_the_comparison for another kind's finding)
FINDING_LABELS = {"defects": "defect", "what": "defect"}


def published_findings():
    """Name -> the published finding: heading, the facts of the table at its top, path; for a finding of another
    kind (OTHER_KIND_FINDINGS) also the kind and its configuration in that kind's comparison, with its commit."""
    def records_commit(f, data, adapter):
        # a kind whose data carries no commit per configuration (the timers' data): the library's pin in the
        # records the configuration's shown cycles results name (the data's "cycles": per board, rows[adapter]
        # ["record"]; a fixed records/<kind>/... path or a dated one under libs/, whichever is shown; never a sizes
        # record, which holds its own pins), where "libs_pinned" holds "name commit" of every library of the image;
        # the name is the lock's (kinds/<kind>/libs.lock) for the repository of the unit that lists the configuration
        # (its unit.tsv). The records must agree; 8 hex, as the ring buffers' commits.
        k = os.path.basename(data)[:-len(".json")]
        urls = set()
        for p in glob.glob(os.path.join(ROOT, "libs", "*", k, "*", "unit.tsv")):
            for l in open(p, encoding="utf-8"):
                v = l.rstrip("\n").split("\t")
                if not l.startswith("#") and len(v) > 3 and adapter in v[3].split(";"):
                    urls.add(v[2])
        names = {l.split()[0] for l in open(os.path.join(ROOT, "kinds", k, "libs.lock"), encoding="utf-8")
                 if l.strip() and not l.startswith("#") and l.split()[1] in urls}
        if len(names) != 1:
            sys.exit(f"finding {f}: {adapter}: its library in kinds/{k}/libs.lock is not one: {sorted(names)}")
        name = names.pop()
        cyc = json.load(open(os.path.join(HERE, data), encoding="utf-8")).get("cycles") or {}
        recs = sorted({b["rows"][adapter]["record"] for b in cyc.values() if adapter in b.get("rows", {})})
        if not recs:
            sys.exit(f"finding {f}: {adapter}: no shown cycles record in site/{data}")
        shas = {e.split()[1] for p in recs
                for e in json.load(open(os.path.join(ROOT, p), encoding="utf-8")).get("libs_pinned") or [] if e.split()[0] == name}
        if len(shas) != 1:
            sys.exit(f"finding {f}: {adapter}: the records do not name one commit of {name}: {sorted(shas)}")
        return shas.pop()[:8]

    out = {}
    for f in published.finding_ids(ROOT):
        rel = f"verify/findings/{f}/README.md"
        text = strip_embargo(_read(os.path.join(ROOT, rel)))
        title = re.search(r"^# (.+)$", text, re.M).group(1).strip()
        o = {"id": f, "title": re.sub(r"^Finding:\s*", "", title), "path": rel}
        for row in re.finditer(r"^\| ([^|\n]+?) \| (.+?) \|$", text.split("\n## ")[0], re.M):
            label = row.group(1).strip().lower().replace(" ", "_")
            o[FINDING_LABELS.get(label, label)] = plain(row.group(2), os.path.dirname(rel))[0]
        if f in OTHER_KIND_FINDINGS:
            kind, data, adapter = OTHER_KIND_FINDINGS[f]
            cfgs = [c for c in json.load(open(os.path.join(HERE, data), encoding="utf-8"))["configs"] if c["adapter"] == adapter]
            if not cfgs:
                sys.exit(f"finding {f}: {adapter} is not in site/{data} (held, or no records)")
            o["kind"] = kind
            o["in_the_comparison"] = {c["name"]: "commit " + (c["commit"] if "commit" in c else records_commit(f, data, adapter))
                                      for c in cfgs}
        out[f] = o
    return out




def where(v):
    """a declared field of use.json ({quote, where}) as the page shows it: its file and line"""
    return (v.get("where") or v.get("quote")) if isinstance(v, dict) else v


def quote(v):
    """a declared field's own sentence from the library's documentation, when it has one beside its where"""
    return v["quote"] if isinstance(v, dict) and v.get("quote") and v.get("where") else None


def normal_use(use):
    """the declared use as the page reads it: each declared field's file:line, or nothing where it is not declared;
    "quotes": the library's own sentence of a mode, core, concurrent or interrupt reading, where it has one"""
    q = {"modes": {m: quote(v) for m, v in (use.get("modes") or {}).items() if quote(v)},
         "cores": {c: quote(v) for c, v in (use.get("cores") or {}).items() if quote(v)},
         "interrupts": quote(use.get("interrupts")), "concurrent": quote(use.get("concurrent_contexts"))}
    return {"modes": {m: where(v) for m, v in (use.get("modes") or {}).items()},
            "cores": {c: where(v) for c, v in (use.get("cores") or {}).items()},
            "interrupts": where(use.get("interrupts")), "concurrent": where(use.get("concurrent_contexts")),
            "interrupts_not": where(use.get("interrupts_not")), "zero_copy": where(use.get("zero_copy")),
            "boards": use.get("boards") or [], "quotes": {k: v for k, v in q.items() if v}}


def normal_result(r, root, path):
    """a result file as the page reads it: its keys and its values on one level; a stress test's counted runs (the
    ISR test: the valid runs less those not counted, starved or not finished without an error; two interrupts: the
    valid runs, a starved run being not valid)"""
    v = dict(r.get("values") or {})
    out = {k: r.get(k) for k in ("test", "board", "mode", "cores", "date", "tools", "records_in_release")}
    out["file"] = os.path.relpath(path, root)
    if r["test"] == "isr":
        nc = v.get("not_counted", 0)
        out.update(runs=v["runs"] - nc, errors=v["errors"], runs_with_errors=v["runs_with_errors"],
                   **({"starved": nc, "starved_how": "not counted"} if nc else {}))
    elif r["test"] == "two-irq":
        out.update(runs=v["runs"], errors=v["errors"], runs_with_errors=v["runs_with_errors"],
                   **({"starved": v["starved"], "starved_how": "not valid"} if v.get("starved") else {}),
                   **({"order_check": v["order_check"]} if v.get("order_check") else {}))
    elif r["test"] == "genmc":
        out.update(verdict=v["verdict"], executions=v["executions"],
                   scenarios=[{"scenario": v.get("scenario"), "verdict": v["verdict"], "executions": v["executions"],
                               "file": out["file"]}])
        out["file"] = os.path.dirname(out["file"])
    else:
        out.update({k: x for k, x in v.items() if k not in ("modes",)})
    return out


def merge_genmc(res, k, r):
    """GenMC: one file per scenario of a mode; the cell is all of the newest date's scenarios"""
    if r["test"] != "genmc" or res[k]["date"] != r["date"]:
        return False
    res[k]["scenarios"] += r["scenarios"]
    res[k]["executions"] += r["executions"]
    res[k]["verdict"] = "pass" if res[k]["verdict"] == r["verdict"] == "pass" else "fail"
    return True


def run_facts(root, r):
    """{(measuring commit, library pins)} of the records an ISR result names (a campaign's directory of records, or
    one record)"""
    out = set()
    for s in json.load(open(os.path.join(root, r["file"]), encoding="utf-8")).get("source") or []:
        p = os.path.join(root, s)
        for f in (sorted(glob.glob(os.path.join(p, "*.json"))) if os.path.isdir(p) else [p]):
            x = json.load(open(f, encoding="utf-8"))
            if "libs_pinned" not in x:   # not a run's record (the campaign's options.json)
                continue
            out.add((x.get("source_commit") or x.get("bench_commit"), tuple(sorted(x.get("libs_pinned") or []))))
    return out


def merge_isr(root):
    """ISR: a configuration's campaigns of one date (flash and SRAM runs, the reviewer's ruling, 2026-12-20) are one
    cell, as a night campaign's summary joins its runs: the counts summed, each campaign's result file named. Only
    campaigns of one measuring commit and one library pin join; one date with two of either stops the build."""
    def merge(res, k, r):
        a = res[k]
        if r["test"] != "isr" or a["date"] != r["date"]:
            return False
        fa, fr = run_facts(root, a), run_facts(root, r)
        if len(fa) != 1 or fa != fr or None in {c for c, _ in fa}:   # none, several, or another commit or pin
            sys.exit(f"{a['file']} and {r['file']}: ISR campaigns of one date ({r['date']}) of another measuring "
                     f"commit or library pin ({sorted(fa, key=str)} / {sorted(fr, key=str)}): they cannot be one cell")
        for x in ("runs", "errors", "runs_with_errors", "starved"):
            if x in a or x in r:
                a[x] = a.get(x, 0) + r.get(x, 0)
        if r.get("starved_how"):
            a["starved_how"] = r["starved_how"]
        a["joined"] = a.get("joined", []) + [{x: r[x] for x in ("date", "tools", "records_in_release", "file")}]
        return True
    return merge


def configs(root):
    """[(directory, use, {key: result})] of every configuration under libs/*/rb/*/configs/ (site/config_files.py)"""
    isr = merge_isr(root)
    return config_files.configs(root, "rb", normal_result, lambda res, k, r: merge_genmc(res, k, r) or isr(res, k, r))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default=os.path.join(HERE, "data/libs.json"))
    a = ap.parse_args()
    meta = json.load(open(os.path.join(HERE, "data/libs-meta.json"), encoding="utf-8"))
    caps = json.load(open(os.path.join(HERE, "data/capabilities.json"), encoding="utf-8"))["configurations"]
    off = set(json.load(open(os.path.join(HERE, "data/off-comparison.json"), encoding="utf-8")))
    rel, lmap = tools_version.release(ROOT), tools_version.library_map(ROOT)
    lock = lock_entries()
    two = bench_v2(ROOT)
    boards = []
    for b in BOARD_ORDER:
        if b in two:
            info = two[b][1]
            boards.append({"id": b, "name": info.pop("board_name"), "core": info.pop("core"), "cores": BOARD_CORES.get(b, 1), "clock_mhz": info["clock_mhz"],
                           "bench2": info})
    cs = configs(ROOT)
    by_lib, unit_lib = {}, {}
    for d, use, _ in cs:
        by_lib.setdefault(os.path.dirname(os.path.dirname(d)), []).append(use["config"])
        if isinstance(caps.get(use["config"]), dict) and caps[use["config"]].get("library"):
            unit_lib.setdefault(os.path.dirname(os.path.dirname(d)), caps[use["config"]]["library"])
    notes, findings = result_notes(), published_findings()
    for f in findings.values():
        f["configurations"] = list(f.get("in_the_comparison", {}))
    contract_run = None
    cp = os.path.join(HERE, "data/contract.json")
    if os.path.exists(cp):
        c = json.load(open(cp))
        contract_run = {k: c[k] for k in ("commit", "date", "trials", "interrupts_per_call")}
        if c.get("runs"):
            contract_run["runs"] = [{k: r[k] for k in ("date", "commit", "trials", "interrupts_per_call")} for r in c["runs"]]
    out = []
    for d, use, res in cs:
        n = use["config"]
        if n in off:
            continue
        # the configuration's meta entry, else that of another configuration of the same unit
        m = meta.get(n) or next((meta[x] for x in by_lib[os.path.dirname(os.path.dirname(d))]
                                 if isinstance(meta.get(x), dict)), None)
        if m is None:
            sys.exit(f"{n}: no meta entry for it or its library's unit (site/data/libs-meta.json)")
        url, commit = lock[m["lock"]] if m["lock"] in lock else nrf5_lock()
        # a note is an id of RESULTS.md's notes, or (tools-v1.10) the configuration's own note: {text, where}
        own_notes = []
        for k in use.get("notes", m.get("notes", [])):
            if isinstance(k, dict):
                if not (isinstance(k.get("text"), str) and k["text"].strip() and isinstance(k.get("where"), str) and k["where"].strip()):
                    sys.exit(f"{n}: a note without its text and where: {k}")
                own_notes.append({"id": None, "text": k["text"], "where": k["where"], "links": []})
            elif k not in notes:
                sys.exit(f"{n}: names note {k}, which RESULTS.md does not have")
        for k in use.get("findings", []):
            if k not in findings:
                sys.exit(f"{n}: use.json names finding {k}, which is not a published finding")
            findings[k]["configurations"].append(use["name"])
        # the library a row belongs to on the library pages: its readings', else its unit's
        row = {"name": use["name"], "record_name": n,
               "library": unit_lib.get(os.path.dirname(os.path.dirname(d)), use["library"]), "lang": use["lang"],
               "license": m["license"], "license_note": m.get("license_note"), "version": m.get("version"),
               "commit": commit[:15] if commit.startswith("sha256:") else commit[:8], "url": url,
               "own": bool(use.get("own")), "tools": tools_version.tools_of(rel, lmap, "rb", n) if res else None,
               "use": normal_use(use),
               "notes": [notes[k] for k in use.get("notes", m.get("notes", [])) if not isinstance(k, dict)] + own_notes, "findings": list(use.get("findings", [])),
               "results": res}
        cap = caps.get(n)
        if isinstance(cap, dict):   # the documentation's readings, for the capability matrix and the library pages
            row["capabilities"] = {k: {x: y for x, y in v.items() if x != "result"} for k, v in cap.items()
                                   if isinstance(v, dict) and k not in ("also_offers",)}
            row["also_offers"], row["library"] = cap.get("also_offers", []), cap.get("library", use["library"])
        out.append(row)
    out.sort(key=lambda x: x["name"].lower())
    for f in findings.values():
        if not f["configurations"]:
            sys.exit(f"finding {f['id']}: no configuration names it")
    json.dump({"boards": boards, "contract": contract_run, "findings": list(findings.values()), "libs": out},
              open(a.out, "w"), indent=1, ensure_ascii=False)
    print(f"{len(out)} configurations, {len(boards)} boards -> {a.out}")


if __name__ == "__main__":
    main()
