#!/usr/bin/env python3
"""Collect the numbers of the interactive comparison page into site/data/libs.json.

Usage (reads the repository only):
  python3 site/gen_libdata.py [--bench GLOB] [CAMPAIGN_DIR ...]

Sources:
- speed: the newest benchmark record per board matching GLOB (default
  records/bench/*-rb-bench-flash-*.json; code in flash, cache or flash
  accelerator on, the record's own compiler flags), mean cycles per call;
- ISR stress: the campaign directories given (default: those listed in
  site/data/stress-campaigns.txt, under records/stress-campaigns (each campaign's public part: its runs.tsv and
  the records with the shown libraries only, lab/site-split/split_inputs.py); with --newest: the newest
  records/stress-campaigns/overnight-<stamp>-<board> per board, together with the nights
  before it as long as the stress test is unchanged: same SAME_TEST_PATHS
  at the campaigns' commits, see same_test), valid
  runs only, by the rules of firmware/nrf5340-rb-stress/summarize.py; a run
  in which a library was starved in a direction (the record's "starved":
  the interrupt load left the other side too little time) or did not
  finish is not counted for that library unless it had errors, and is
  given as "not_counted" (method page: reported, never counted as a pass);
- placement range: site/data/placement.json (placement.py --json over the
  SHIFT=0..28 records of the same benchmark), the lowest and highest mean per
  number, only where its shift-0 record is the record shown; the same for the
  Rust set (placement-rust.json) and the multi-producer set (placement-mp.json);
- speed, version 2 of the benchmark (one image per configuration,
  method.html#log-2026-11-22-v2-bench): the records of
  firmware/nrf5340-rb-bench/onerecords.py under records/bench-v2 (--bench2),
  one per board and configuration. Shown next to version 1's numbers as
  "speed2" (and "speed2" of a mode): the mean at placement 0, and as range
  the lowest and highest mean over the record's placements and passes;
- one-core contract check: site/data/contract.json (verify/contract/summary.py
  --json over the output of verify/contract/run.sh), per configuration and
  producer/consumer mode (CONTRACT_AS: where its name there differs);
- license, version, model check: site/data/libs-meta.json (by hand);
  repository and commit: firmware/nrf5340-rb-bench/libs.lock;
- labels (zero-copy API, documented for two cores, unsafe by its own
  documentation): firmware/nrf5340-rb-stress/decode.py;
- notes: the "Notes per library" of RESULTS.md that site/data/libs-meta.json
  names for a configuration, as text (the public text: embargo markup is
  applied first), with their links as paths in the repository;
- findings: the published findings (site/published.py: the register's lines with a finding folder): the
  heading and the table at the top of verify/findings/<name>/README.md, and
  the configurations that libs-meta.json names for them; a finding of another
  kind (OTHER_KIND_FINDINGS) names its kind and its configuration in that
  kind's data file, with the commit shown there;
- capabilities and also_offers: site/data/capabilities.json (by hand, from
  each library's documentation at its pin): two readings per configuration
  (two cores; more than one producer or consumer), each "this configuration",
  "another configuration" (which, where), "with the application's lock" (no:
  only with the application's own lock), "no", "not stated" or "not read",
  and what else it offers, not measured; a reading's result from the committed
  campaign record it names.

The output is committed; site/build.py embeds it in compare.html and runs
its embargo check over it like over every page. The negative control, the
mutants and the benchmark baseline are left out.
"""
import argparse
import glob
import subprocess
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
STRESS = os.path.join(ROOT, "firmware/nrf5340-rb-stress")
# the stress campaigns' public parts; summarize.py's analyse() finds a run's record by the path runs.tsv names
# (records/stress-campaigns/<campaign>/<record>, from the repository root), so they are read from the root
CAMPAIGNS = "records/stress-campaigns"
sys.path.insert(0, STRESS)
from decode import MULTICORE_DOCUMENTED, MUTANTS, UNSAFE_BY_OWN_DOCS, ZERO_COPY   # noqa: E402
sys.path.insert(0, HERE)
import series_info   # noqa: E402
import published   # noqa: E402
import measure   # noqa: E402
import tools_version   # noqa: E402
import stress_summaries   # noqa: E402
from summarize import CONTROL, analyse, join_parts                                # noqa: E402
from summarize_all import BOARD_ORDER, board_of                      # noqa: E402
sys.path.insert(0, HERE)
from embargo_strip import strip_embargo                              # noqa: E402

# lab board name -> firmware board (the prefix of the record file names)
FW = {"nrf5340dk": "nrf5340", "nucleo-g0b1re": "stm32g0b1", "nucleo-g474re": "stm32g474",
      "nucleo-h723zg": "stm32h723", "sam-d20-xpro": "samd20", "pico2": "rp2350"}


# verify/contract name -> (record name, modes) where it is not simply the record name without its language suffix,
# in mode SPSC: the units' fragments (libs/<lib>/<kind>/<unit>/page/contract-as.json), joined by site/gate/join_pages.py
CONTRACT_AS = {k: tuple(v) for k, v in json.load(open(os.path.join(HERE, "data/contract-as.json"), encoding="utf-8")).items()}


def contract_by_record(path, names):
    """{record name: {mode: {verdict, trials}}} and the run's facts, from contract.json."""
    if not os.path.exists(path):
        return {}, None
    c = json.load(open(path))
    by_rec = {}
    for cname, v in c["configs"].items():
        rec, modes = CONTRACT_AS.get(cname, (None, ["SPSC"]))
        if rec is None:
            rec = next((n for n in names if cname in (n, re.sub(r" \((C\+\+|C|Rust)\)$", "", n))), None)
        if rec is None:
            sys.exit(f"{path}: {cname!r} matches no configuration (add it to CONTRACT_AS)")
        for mode in modes:
            by_rec.setdefault(rec, {})[mode] = v
    run = {k: c[k] for k in ("commit", "date", "trials", "interrupts_per_call")}
    if c.get("runs"):   # the stored runs (tools-v1.3.5): each with its date, commit and trials, for the line under the table
        run["runs"] = [{k: r[k] for k in ("date", "commit", "trials", "interrupts_per_call")} for r in c["runs"]]
    return by_rec, run


def mean(res, scenario, side):
    v = (res.get(scenario + "/cache_on") or {}).get(side)
    return v["mean"] if v else None


# What makes two campaigns the same test: everything the ISR stress firmware
# is built and decoded from (its directory, the board layers, the benchmark
# directory with the adapters and the pinned libraries, the Rust adapters) and
# the rotation of flags (night-all.sh). Pages, reports, other tools and the
# other test firmwares may differ.
SAME_TEST_PATHS = ["firmware/nrf5340-rb-stress", "firmware/common", "firmware/nrf5340-rb-bench",
                   "firmware/rust-adapters", "lab/tools/night-all.sh"]


def campaign_commit(d):
    """The one source commit of a campaign's records, or None (none recorded,
    several, unknown or with uncommitted changes)."""
    cs = set()
    for f in glob.glob(os.path.join(d, "*-rb-stress-*.json")):
        cs.add(json.load(open(f)).get("source_commit"))
    if len(cs) != 1:
        return None
    c = cs.pop()
    return None if not c or c == "unknown" or c.endswith("+dirty") else c


def same_test(c1, c2):
    if c1 == c2:
        return True
    r = subprocess.run(["git", "-C", ROOT, "diff", "--quiet", c1, c2, "--", *SAME_TEST_PATHS])
    return r.returncode == 0


def campaign_dirs(given):
    """Board -> list of campaign directories, newest first. Given directories
    are used as they are; otherwise the newest per board and the nights before
    it, back to the first one whose stress test differs."""
    out = {}
    if given:
        for d in given:
            out.setdefault(board_of(d), []).append(d)
        return {b: sorted(v, reverse=True) for b, v in out.items()}
    allc = {}
    for d in sorted(glob.glob(os.path.join(CAMPAIGNS, "overnight-*Z-*"))):
        if os.path.exists(os.path.join(d, "runs.tsv")):
            allc.setdefault(board_of(d), []).append(d)
    for b, ds in allc.items():
        ds = ds[::-1]
        keep, c0 = [ds[0]], campaign_commit(ds[0])
        for d in ds[1:]:
            c = campaign_commit(d)
            if not c0 or not c or not same_test(c0, c):
                break
            keep.append(d)
        out[b] = keep
    return out


def placement_range(figs):
    """Lowest and highest mean over the placement shifts, per number the page shows."""
    out = {}
    for key in ("push", "pop", "dma_w", "dma_r"):
        if key in figs:
            out[key] = [figs[key]["min"], figs[key]["max"]]
    if "block" in figs and "block_pop" in figs:   # the page's block number: mean of write and read, per byte
        w, r = figs["block"]["by_shift"], figs["block_pop"]["by_shift"]
        v = [(w[s] + r[s]) / 2 for s in w]
        out["block"] = [round(min(v), 2), round(max(v), 2)]
    return out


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


def bench_v2(d):
    """lab board -> ({record name: speed}, what the series is), from the records under d."""
    out = {}
    for b, fw in FW.items():
        speeds, info = {}, None
        for f in sorted(glob.glob(os.path.join(d, fw, "*.json"))):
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
                   "clock_mhz": round(rec["clock_hz"] / 1e6), "method_version": series_info.method_version(rec["schema"])}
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


# Two cores, by what each library's own documentation says (libs-meta.json "two_cores": "stated" - it names
# threads or cores; "restricted" - it names one core or an ISR boundary only; "not stated" - built on atomics,
# its documentation silent). Only "stated" counts as documented; the frozen firmware list MULTICORE_DOCUMENTED
# (decode.py: built on C11/C++ atomics) is the set that runs in the Pico 2's two-core mode, and every entry of it
# must be classified here (method change log, 2026-12-01).
_META = json.load(open(os.path.join(HERE, "data/libs-meta.json")))


def two_cores_docs(n):
    t = (_META.get(n) or {}).get("two_cores")
    if n in MULTICORE_DOCUMENTED and not t:
        sys.exit(f"{n}: runs in two-core mode but has no \"two_cores\" class in site/data/libs-meta.json")
    if t and t["docs"] not in ("stated", "restricted", "not stated"):
        sys.exit(f"{n}: two_cores.docs must be stated, restricted or not stated")
    return t


def two_cores_stated(n):
    t = two_cores_docs(n)
    return bool(t) and t["docs"] == "stated"


# What each shown configuration's documentation offers (site/data/capabilities.json, read at the pins; the rule:
# site/content/method.md#capabilities): two readings per configuration, two_cores and several, and what else it
# offers, not measured (also_offers). A reading's "result" is computed here from the committed campaign record it
# names (the runs and errors of the library in the modes given), never written by hand.
CAPS = json.load(open(os.path.join(HERE, "data/capabilities.json")))["configurations"]
CAP_VALUES = ("this configuration", "another configuration", "with the application's lock", "no", "not stated", "not read")


READINGS = ("two_cores", "several", "overwrite", "blocking", "element_types", "zero_copy")


def capability(n, shown_names, mp, zero_copy=False):
    c = CAPS.get(n)
    if c is None:
        sys.exit(f"{n}: no entry in site/data/capabilities.json")
    out = {}
    for k in READINGS:
        if k not in c:
            sys.exit(f"{n}: capabilities {k}: no reading in site/data/capabilities.json")
        r = dict(c[k])
        if r["value"] not in CAP_VALUES:
            sys.exit(f"{n}: capabilities {k}: value {r['value']!r}")
        if r["value"] == "another configuration" and r.get("row") and r["row"] not in shown_names:
            sys.exit(f"{n}: capabilities {k}: row {r['row']} is not a shown configuration")
        if r.get("form") and (k != "two_cores" or r["form"] != ((_META.get(n) or {}).get("two_cores_form") or {}).get("speed_from")):
            sys.exit(f"{n}: capabilities {k}: form {r['form']} is not the two_cores_form of site/data/libs-meta.json")
        res = r.get("result")
        if res and r["value"] == "another configuration":   # the owner, 2026-12-08: a count stands on its own row
            sys.exit(f"{n}: capabilities {k}: a result of another configuration; it belongs to that configuration's row")
        if res:
            camp = json.load(open(os.path.join(ROOT, res["campaign"])))
            libs_ = [camp["modes"][m]["libs"][res["library"]] for m in res["modes"]]
            r["result"] = {"runs": sum(x["runs"] for x in libs_), "errors": sum(x["errors"] for x in libs_),
                           "runs_with_errors": sum(x["runs_with_errors"] for x in libs_),
                           "did_not_finish": sum(x["did_not_finish"] for x in libs_),
                           "board": camp["board"], "records": res["records"], "note": res.get("note")}
            if k == "two_cores":   # the same campaign's one-core modes of the configuration (the reviewer, 2026-12-09:
                # not its count, two cores is its form; a plain line in the cell's "more")
                one = [camp["modes"][m]["libs"][res["library"]] for m in camp["modes"] if m not in res["modes"]
                       and m in stress_summaries.ISR_ONE_CORE and res["library"] in camp["modes"][m]["libs"]]
                if one:
                    r["result"]["one_core"] = {x: sum(o[x] for o in one) for x in ("runs", "errors", "runs_with_errors")}
        out[k] = r
    # the readings and the older fields must agree
    t = two_cores_docs(n)
    want = {"stated": "this configuration", "restricted": "no"}.get((t or {}).get("docs"))
    if want and out["two_cores"]["value"] != want:
        sys.exit(f"{n}: libs-meta two_cores {t['docs']} but capabilities two_cores {out['two_cores']['value']}")
    if out["two_cores"]["value"] == "this configuration" and not two_cores_stated(n):
        sys.exit(f"{n}: capabilities two_cores 'this configuration' but libs-meta does not say stated")
    # zero-copy is timed where the stress test's DMA mode ran (libs.json zero_copy), and only there
    zc = out["zero_copy"]
    if bool(zero_copy) != bool(zc.get("timed")) or (zero_copy and zc["value"] != "this configuration"):
        sys.exit(f"{n}: libs.json zero_copy {zero_copy} but capabilities zero_copy {zc['value']}, timed {zc.get('timed')}")
    if any(out[k].get("timed") for k in ("overwrite", "blocking", "element_types")):
        sys.exit(f"{n}: a reading is marked timed that no benchmark times")
    if bool(mp) != (out["several"]["value"] == "this configuration" or bool(out["several"].get("modes"))):
        sys.exit(f"{n}: the producer/consumer modes (libs-meta mp) and capabilities several disagree")
    return out, list(c.get("also_offers", [])), c["library"]


MODES = ("MPSC", "SPMC", "MPMC")


def check_result_fields(n, m, mp):
    """The fields that attach a result to the configuration it was measured on (the owner, 2026-12-09): genmc_of, the
    configurations a row's GenMC result is of (absent: SPSC); mp.genmc, a mode's own GenMC result; mp.two_interrupt_test,
    the modes of the row in the two-interrupt stress test (it runs MPSC and SPMC)."""
    of = m.get("genmc_of")
    if of is not None and (not m.get("genmc") or not of or any(x not in ("SPSC",) + MODES for x in of)
                           or any(x != "SPSC" and x not in ((mp or {}).get("modes") or []) for x in of)):
        sys.exit(f"{n}: libs-meta genmc_of {of!r}: needs a genmc result, and names SPSC or modes of the row")
    for k, allowed in (("genmc", MODES), ("two_interrupt_test", ("MPSC", "SPMC"))):
        v = (mp or {}).get(k)
        if v is not None and (not v or any(x not in allowed or x not in mp["modes"] for x in v)):
            sys.exit(f"{n}: libs-meta mp.{k} {v!r}: names modes of the row ({', '.join(allowed)})")
    for o in (CAPS.get(n) or {}).get("also_offers", []):
        if ("modes" in o or "cores" in o) and (not o.get("modes") or any(x not in MODES for x in o["modes"])
                                               or o.get("cores") not in (1, 2)):
            sys.exit(f"{n}: capabilities also_offers {o['what'][:40]!r}: modes (of {', '.join(MODES)}) and cores (1 or 2) together")


def not_counted(records, valid):
    """{summarize.py's key: runs} of the valid runs in which the library was
    starved in a direction or did not finish, and had no errors."""
    out = {}
    for r in valid:
        rec = records[r["record"]]
        starved = {s.rsplit(" / ", 1)[0] for s in rec.get("starved", [])}
        for lib in rec["libs"]:
            n = lib["name"]
            if n == CONTROL or lib.get("n/a") or n in MUTANTS:
                continue
            if not (n in starved or lib.get("did_not_finish")):
                continue
            if any(lib[x]["errors"] for x in ("isr_to_main", "main_to_isr")):
                continue
            tags = []   # as summarize.py's analyse
            if rec.get("sweep") is not None:
                tags.append("sweep")
            if rec.get("smp", False):
                tags.append("SMP" if n in MULTICORE_DOCUMENTED else "SMP, single-core design")   # summarize.py's key
            key = n + (f" [{', '.join(tags)}]" if tags else "")
            out[key] = out.get(key, 0) + 1
    return out


def _read(path):
    with open(path) as fh:
        return fh.read()


_LINK = re.compile(r"\[([^\]]*)\]\(([^)\s]+)\)")


def plain(md, base):
    """A piece of markdown as one line of text, and its links: a link into the repository as its
    path there (which must exist), any other as its address."""
    links = []

    def fix(m):
        text, target = " ".join(m.group(1).replace("`", "").split()), m.group(2)
        if re.match(r"^[a-z]+:", target):
            links.append({"text": text, "url": target})
        else:
            path = os.path.normpath(os.path.join(base, target.split("#")[0]))
            if not os.path.exists(os.path.join(ROOT, path)):
                sys.exit(f"link to {target}: {path} is not in the tree")
            links.append({"text": text, "path": path})
        return text
    return " ".join(_LINK.sub(fix, md).split()), links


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


def published_findings():
    """Name -> the published finding: heading, the facts of the table at its top, path; for a finding of another
    kind (OTHER_KIND_FINDINGS) also the kind and its configuration in that kind's comparison, with its commit."""
    out = {}
    for f in published.finding_ids(ROOT):
        rel = f"verify/findings/{f}/README.md"
        text = strip_embargo(_read(os.path.join(ROOT, rel)))
        title = re.search(r"^# (.+)$", text, re.M).group(1).strip()
        o = {"id": f, "title": re.sub(r"^Finding:\s*", "", title), "path": rel}
        for row in re.finditer(r"^\| ([^|\n]+?) \| (.+?) \|$", text.split("\n## ")[0], re.M):
            o[row.group(1).strip().lower().replace(" ", "_")] = plain(row.group(2), os.path.dirname(rel))[0]
        if f in OTHER_KIND_FINDINGS:
            kind, data, adapter = OTHER_KIND_FINDINGS[f]
            cfgs = [c for c in json.load(open(os.path.join(HERE, data), encoding="utf-8"))["configs"] if c["adapter"] == adapter]
            if not cfgs:
                sys.exit(f"finding {f}: {adapter} is not in site/{data} (held, or no records)")
            o["kind"] = kind
            o["in_the_comparison"] = {c["name"]: "commit " + c["commit"] for c in cfgs}
        out[f] = o
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--bench", default=os.path.join(ROOT, "records/bench/*-rb-bench-flash-*.json"))
    ap.add_argument("--mp-bench", default=os.path.join(ROOT, "records/bench/*-rb-bench-mp-flash-*.json"),
                    help="records of the SET=mp benchmark (modes for more than one producer or consumer)")
    ap.add_argument("--rust-bench", default=os.path.join(ROOT, "records/bench/*-rb-bench-rust-flash-*.json"),
                    help="records of the SET=rust benchmark (the Rust libraries, a firmware of their own)")
    ap.add_argument("--nordic-bench", default=os.path.join(ROOT, "records/bench/nrf5340-rb-bench-nordic-flash-*.json"),
                    help="records of the SET=nordic benchmark (Nordic's nrf_ringbuf, nRF5340 only, a firmware of its own)")
    ap.add_argument("--bench2", default=os.path.join(ROOT, "records/bench-v2"),
                    help="the records of benchmark version 2 (onerecords.py); shown next to version 1 where they exist")
    ap.add_argument("--placement", default=os.path.join(HERE, "data/placement.json"),
                    help="the placement experiment (firmware/nrf5340-rb-bench/placement.py --json); used for a board "
                         "only if its shift-0 record is the benchmark record shown")
    ap.add_argument("--placement-rust", default=os.path.join(HERE, "data/placement-rust.json"),
                    help="the placement experiment of the SET=rust benchmark (same rule)")
    ap.add_argument("--placement-mp", default=os.path.join(HERE, "data/placement-mp.json"),
                    help="the placement experiment of the SET=mp benchmark (same rule)")
    ap.add_argument("--size", default=os.path.join(ROOT, "records/size/*-rb-size-2*.json"),
                    help="records of firmware/nrf5340-rb-bench/size.sh (default flags): flash and RAM per configuration")
    ap.add_argument("--contract", default=os.path.join(HERE, "data/contract.json"),
                    help="the one-core contract check (verify/contract/summary.py --json)")
    ap.add_argument("--out", default=os.path.join(HERE, "data/libs.json"))
    ap.add_argument("--newest", action="store_true",
                    help="find the stress campaigns by date (the newest per board and the nights before it at the same "
                         "test) instead of reading site/data/stress-campaigns.txt")
    ap.add_argument("campaigns", nargs="*")
    a = ap.parse_args()
    # read from the repository root (CAMPAIGNS): paths given relative to where it was started are made absolute first
    for k in ("bench", "mp_bench", "rust_bench", "nordic_bench", "bench2", "placement", "placement_rust",
              "placement_mp", "size", "contract", "out"):
        setattr(a, k, os.path.abspath(getattr(a, k)))
    a.campaigns = [os.path.relpath(os.path.abspath(d), ROOT) for d in a.campaigns]
    os.chdir(ROOT)
    if not a.campaigns and not a.newest:
        listed = os.path.join(HERE, "data/stress-campaigns.txt")
        a.campaigns = [os.path.join(CAMPAIGNS, x.strip()) for x in open(listed)
                       if x.strip() and not x.startswith("#")]
        for d in a.campaigns:
            if not os.path.isdir(d):
                sys.exit(f"{d}: listed in site/data/stress-campaigns.txt, not found")
    meta = json.load(open(os.path.join(HERE, "data/libs-meta.json")))
    rel, lmap = tools_version.release(ROOT), tools_version.library_map(ROOT)
    lock = lock_entries()
    placement, pl_rust, pl_mp = (json.load(open(f)) if os.path.exists(f) else {}
                                 for f in (a.placement, a.placement_rust, a.placement_mp))
    dirs = campaign_dirs(a.campaigns)

    boards, libs, mpspeed, sizes = [], {}, {}, {}
    two = bench_v2(a.bench2) if os.path.isdir(a.bench2) else {}
    stress_pins = {}   # lock name -> commits the stress campaigns built (libs_pinned)
    for b in BOARD_ORDER:
        recs = sorted(f for f in glob.glob(a.bench) if os.path.basename(f).startswith(FW[b] + "-rb-bench-flash-2"))
        if not recs:
            print(f"note: no benchmark record for {b}", file=sys.stderr)
            continue
        r = json.load(open(recs[-1]))
        binfo = {"id": b, "name": r["board"], "core": r["core"], "clock_mhz": round(r["clock_hz"] / 1e6),
                 "bench": {"record": os.path.basename(recs[-1]), "time": r["time"], "commit": r.get("bench_commit"),
                           "opt": r["opt"], "compiler": r["compiler_libs"], "tools": rel["archive"].get("v1")}}
        for lib in r["libs"]:
            n, res = lib["name"], lib["results"]
            if n == "baseline":
                continue
            p64, q64 = mean(res, "block64", "push"), mean(res, "block64", "pop")
            libs.setdefault(n, {"speed": {}, "stress": {}, "smp": {}})["speed"][b] = {
                "push": mean(res, "single", "push"), "pop": mean(res, "single", "pop"),
                "block": round((p64 + q64) / 128, 2) if p64 and q64 else None,
                "dma_w": mean(res, "dma64", "push"), "dma_r": mean(res, "dma64", "pop")}
        pl = placement.get(r["board"])
        if pl and pl["records"].get("0") == os.path.basename(recs[-1]):
            binfo["bench"]["placement"] = {"shifts": pl["shifts"]}
            for n, figs in pl["libs"].items():
                if n in libs and b in libs[n]["speed"]:
                    libs[n]["speed"][b]["range"] = placement_range(figs)
        elif pl:
            print(f"note: {b}: the placement experiment is not from {os.path.basename(recs[-1])}, no ranges", file=sys.stderr)
        # SET=rust: the Rust libraries; baseline and pxq there are only the
        # reference against the SPSC set, whose numbers stay the ones shown
        rrecs = sorted(f for f in glob.glob(a.rust_bench) if os.path.basename(f).startswith(FW[b] + "-rb-bench-rust-flash-2"))
        if rrecs:
            rr = json.load(open(rrecs[-1]))
            binfo["rust_bench"] = {"record": os.path.basename(rrecs[-1]), "commit": rr.get("bench_commit"),
                                   "rustc": (rr.get("toolchain") or {}).get("rustc")}
            for lib in rr["libs"]:
                n, res = lib["name"], lib["results"]
                if not n.endswith("(Rust)"):
                    continue
                p64, q64 = mean(res, "block64", "push"), mean(res, "block64", "pop")
                libs.setdefault(n, {"speed": {}, "stress": {}, "smp": {}})["speed"][b] = {
                    "push": mean(res, "single", "push"), "pop": mean(res, "single", "pop"),
                    "block": round((p64 + q64) / 128, 2) if p64 and q64 else None,
                    "dma_w": mean(res, "dma64", "push"), "dma_r": mean(res, "dma64", "pop")}
            plr = pl_rust.get(rr["board"])
            if plr and plr["records"].get("0") == os.path.basename(rrecs[-1]):
                binfo["rust_bench"]["placement"] = {"shifts": plr["shifts"]}
                for n, figs in plr["libs"].items():
                    if n.endswith("(Rust)") and b in libs.get(n, {}).get("speed", {}):
                        libs[n]["speed"][b]["range"] = placement_range(figs)
            else:
                print(f"note: {b}: no placement experiment for {os.path.basename(rrecs[-1])}, no Rust ranges", file=sys.stderr)
        # SET=nordic (nRF5340 only, Nordic's licence): nrf_ringbuf; baseline
        # and pxq there are only the reference against the SPSC set
        nrecs = sorted(glob.glob(a.nordic_bench)) if b == "nrf5340dk" else []
        if nrecs:
            nr = json.load(open(nrecs[-1]))
            binfo["nordic_bench"] = {"record": os.path.basename(nrecs[-1]), "commit": nr.get("bench_commit")}
            for lib in nr["libs"]:
                n, res = lib["name"], lib["results"]
                if not n.startswith("Nordic "):
                    continue
                p64, q64 = mean(res, "block64", "push"), mean(res, "block64", "pop")
                libs.setdefault(n, {"speed": {}, "stress": {}, "smp": {}})["speed"][b] = {
                    "push": mean(res, "single", "push"), "pop": mean(res, "single", "pop"),
                    "block": round((p64 + q64) / 128, 2) if p64 and q64 else None,
                    "dma_w": mean(res, "dma64", "push"), "dma_r": mean(res, "dma64", "pop")}
        mrecs = sorted(f for f in glob.glob(a.mp_bench) if os.path.basename(f).startswith(FW[b] + "-rb-bench-mp-flash-2"))
        if mrecs:
            mr = json.load(open(mrecs[-1]))
            binfo["mp_bench"] = {"record": os.path.basename(mrecs[-1]), "commit": mr.get("bench_commit")}
            plm = pl_mp.get(mr["board"])
            if plm and plm["records"].get("0") == os.path.basename(mrecs[-1]):
                binfo["mp_bench"]["placement"] = {"shifts": plm["shifts"]}
            else:
                plm = None
                print(f"note: {b}: no placement experiment for {os.path.basename(mrecs[-1])}, no MP ranges", file=sys.stderr)
            for lib in mr["libs"]:
                res = lib["results"]
                p64, q64 = mean(res, "block64", "push"), mean(res, "block64", "pop")
                if mean(res, "single", "push") is None:   # not available on this core
                    continue
                mpspeed.setdefault(lib["name"], {})[b] = {
                    "push": mean(res, "single", "push"), "pop": mean(res, "single", "pop"),
                    "block": round((p64 + q64) / 128, 2) if p64 and q64 else None}
                if plm and lib["name"] in plm["libs"]:
                    mpspeed[lib["name"]][b]["range"] = placement_range(plm["libs"][lib["name"]])
        # size.sh: flash and RAM a configuration adds, where it exists on the core
        srecs = sorted(f for f in glob.glob(a.size) if os.path.basename(f).startswith(FW[b] + "-rb-size-2"))
        if srecs:
            sr = json.load(open(srecs[-1]))
            binfo["size"] = {"record": os.path.basename(srecs[-1]), "commit": sr.get("source_commit"),
                             "opt": sr["opt"], "compiler": sr["compiler_libs"], "tools": rel["archive"].get("size")}
            sizes[b] = {e["name"]: {"flash": e["flash"], "ram": e["ram"], "heap": e["heap"]}
                        for e in sr["libs"] if e["available"]}
            for n, e in sizes[b].items():
                if n in libs and b in libs[n]["speed"]:
                    libs[n].setdefault("size", {})[b] = e
        if b in dirs:
            commits, nvalid, aggs = set(), 0, []
            for d in dirs[b]:
                _, records, valid, invalid, unfinished, agg = analyse(d)
                commits |= {rec.get("source_commit", "?") for rec in records.values()}
                for rec in records.values():
                    for pl in rec.get("libs_pinned", []):
                        f = pl.split()
                        if len(f) >= 2:
                            stress_pins.setdefault(f[0], set()).add(f[-1])
                nvalid += len(valid)
                for key, k in not_counted(records, valid).items():
                    agg[key]["not_counted"] = k
                aggs.append(agg)
            names = [os.path.basename(os.path.normpath(d)) for d in dirs[b]]
            binfo["stress"] = {"campaign": " + ".join(names), "campaigns": names, "valid_runs": nvalid,
                               "commit": ", ".join(sorted(commits))}
            # a campaign in parts (the SAM D20 since 2026-12-01): all parts present or no page data at all;
            # valid_runs is then the sum over the parts, each run holding one part's libraries
            parts = join_parts(dirs[b])
            if parts:
                binfo["stress"]["parts"] = parts
            for key, v in ((k, v) for agg in aggs for k, v in agg.items()):
                m = re.match(r"^(.*?)(?: \[(.*)\])?$", key)
                n, tags = m.group(1), (m.group(2) or "")
                if n not in libs:
                    continue
                kind = "smp" if "SMP" in tags else "stress"
                t = libs[n][kind].setdefault(b, {"runs": 0, "errors": 0, "runs_with_errors": 0})
                t["runs"] += v["runs"] - v.get("not_counted", 0)
                if v.get("not_counted"):
                    t["not_counted"] = t.get("not_counted", 0) + v["not_counted"]
                t["errors"] += v["errors"]
                t["runs_with_errors"] += len(v["runs_with_errors"])
        if b in two:
            binfo["bench2"] = two[b][1]
        boards.append(binfo)

    # Every configuration of benchmark version 2 is a row, a mode of a row (libs-meta "mp" speed_from, or its two-core
    # form, "two_cores_form") or held. A configuration with version 2 records only (no version 1 record: added after
    # version 1, the own rows of 2026-12-06) is a row of its own with version 2's speed alone, if libs-meta.json has
    # it; anything else stops the run (the reviewer, 2026-12-06).
    modes = {v for m in meta.values() if isinstance(m, dict) for v in
             list((m.get("mp") or {}).get("speed_from", {}).values()) + [(m.get("two_cores_form") or {}).get("speed_from")]}
    # The allow list (the reviewer's ruling, 2026-12-07): the rows are the configurations of the libraries in the
    # tree, i.e. those with an entry in site/data/libs-meta.json (joined from the released units' fragments). Any
    # other name in a record (a version 1 image holds every library of its time, held ones too) is no row and is
    # read no further; no list of held names is needed.
    hold = ({n for n in libs} | {n for sp, _ in two.values() for n in sp}) - set(meta) - modes - set(MUTANTS) - {CONTROL}
    # a unit off the comparison page (its display fact, site/data/off-comparison.json from the fragments) has no row
    hold |= set(json.load(open(os.path.join(HERE, "data/off-comparison.json"), encoding="utf-8")))
    for n in sorted({n for sp, _ in two.values() for n in sp} - set(libs) - modes - hold):
        if n not in meta:
            sys.exit(f"{n}: a configuration of benchmark version 2 that is no row, no mode of a row and not held "
                     "(site/data/libs-meta.json)")
        libs[n] = {"speed": {}, "stress": {}, "smp": {}}
    contract, contract_run = contract_by_record(a.contract, list(libs))
    notes, findings = result_notes(), published_findings()
    for f in findings.values():
        f["configurations"] = list(f.get("in_the_comparison", {}))
    out = []
    shown = {n for n in libs if n not in MUTANTS and n != CONTROL and n not in hold}
    for n, d in libs.items():
        if n in MUTANTS or n == CONTROL or n in hold:
            continue
        m = meta.get(n)
        if m is None:
            sys.exit(f"{n}: no entry in site/data/libs-meta.json")
        url, commit = lock[m["lock"]] if m["lock"] in lock else nrf5_lock()
        lang = re.search(r"\((C\+\+|C|Rust)\)$", n)
        mp = dict(m["mp"]) if m.get("mp") else None
        check_result_fields(n, m, mp)
        if mp:   # speed of each mode per board, all from the SET=mp records (one firmware per board);
            # a mode that is not available on a core has no numbers there
            src = mp.get("speed_from", {})
            mp["speed"] = {b["id"]: {mode: mpspeed.get(src.get(mode, n), {}).get(b["id"]) for mode in mp["modes"]}
                           for b in boards}
            mp["size"] = {b["id"]: {mode: sizes.get(b["id"], {}).get(src.get(mode, n)) if mp["speed"][b["id"]][mode] else None
                                    for mode in mp["modes"]} for b in boards}
            if two:
                mp["speed2"] = {b["id"]: {mode: two.get(b["id"], ({},))[0].get(src.get(mode, n)) for mode in mp["modes"]}
                                for b in boards}
            mp["other_code"] = bool(src)
            mp.pop("speed_from", None)
        # the library's form for two cores as a configuration of its own, timed in version 2 only (pxq's
        # Topology::CrossCore): its speed beside the row's, the configuration named
        tcf = dict(m["two_cores_form"]) if m.get("two_cores_form") else None
        if tcf:
            src = tcf.pop("speed_from")
            tcf["speed2"] = {b: sp[src] for b, (sp, _) in two.items() if src in sp}
            tcf["size"] = {b["id"]: sizes.get(b["id"], {}).get(src) for b in boards if sizes.get(b["id"], {}).get(src)}
            tcf["contract"] = (contract.get(n) or {}).get("CrossCore")
        # The stress campaign may have tested another commit of the library
        # than the one pinned now (a library update after the campaign):
        # named on the page, so the stress column is not read as this version's.
        tested = sorted(c for c in stress_pins.get(m["lock"], set()) if not commit.startswith(c))
        name = re.sub(r" \((C\+\+|C|Rust)\)$", "", n)
        for k in m.get("notes", []):
            if k not in notes:
                sys.exit(f"{n}: libs-meta.json names note {k}, which RESULTS.md does not have")
        for k in m.get("findings", []):
            if k not in findings:   # libs-meta.json is public: it must not name a finding that is not
                sys.exit(f"{n}: libs-meta.json names finding {k}, which is not a published finding (site/published.py)")
            findings[k]["configurations"].append(name)
        stress_other = [c[:8] for c in tested] if d["stress"] and tested else None
        # the release those commits are, from libs-meta.json ("stress_version"), where it is given
        out.append({"name": name, "record_name": n, "lang": lang.group(1) if lang else "?",
                    "stress_tested_commits": stress_other,
                    "stress_tested_version": m.get("stress_version") if stress_other else None,
                    # the contract check and the code size of an earlier release, until they are made again
                    # after a library update (libs-meta.json: "contract_version", "size_version")
                    "contract_tested_version": m.get("contract_version") if contract.get(n) and m.get("contract_version")
                    not in (None, m.get("version")) else None,
                    "size_tested_version": m.get("size_version") if m.get("size_version") not in (None, m.get("version")) else None,
                    "license": m["license"], "license_note": m.get("license_note"), "version": m.get("version"), "commit": commit[:15] if commit.startswith("sha256:") else commit[:8], "url": url,
                    "own": bool(m.get("own")), "genmc": m.get("genmc"), "genmc_of": m.get("genmc_of"), "mp": mp,
                    "two_cores_form": tcf,
                    "version2_only": not d["speed"], "not_available": m.get("not_available"),
                    "no_interrupt_checks": m.get("no_interrupt_checks"), "contract": contract.get(n),
                    "zero_copy": n in ZERO_COPY or any(v["dma_w"] for v in d["speed"].values())
                    or any((sp.get(n) or {}).get("dma_w") for sp, _ in two.values()),   # a version 2 row (CrossCore)
                    "two_cores_documented": two_cores_stated(n),
                    "two_cores_docs": (two_cores_docs(n) or {}).get("docs") if not two_cores_stated(n) else None,
                    "two_cores_where": (two_cores_docs(n) or {}).get("where"),
                    "boards_only": m.get("boards_only"), "boards_only_why": m.get("boards_only_why"),
                    # a documentation without any statement on concurrency (libs-meta concurrency_claim): results
                    # observed, no verdict; this replaces decode.py's "not ISR-safe by its docs" for such a library
                    "no_concurrency_claim": bool(m.get("concurrency_claim")),
                    "concurrency_claim_where": (m.get("concurrency_claim") or {}).get("where"),
                    "unsafe_by_own_docs": n in UNSAFE_BY_OWN_DOCS and not m.get("concurrency_claim"), "single_context": "single-context" in n,
                    "notes": [notes[k] for k in m.get("notes", [])], "findings": list(m.get("findings", [])),
                    # the tools version its library's branch passed its own check on (RELEASE, never typed)
                    "tools": tools_version.tools_of(rel, lmap, "rb", n),
                    "size": {}, **d})
        out[-1]["capabilities"], out[-1]["also_offers"], out[-1]["library"] = capability(n, shown, mp, out[-1]["zero_copy"])
        # a configuration whose two-core runs are in a campaign of their own (capabilities two_cores "this
        # configuration" with a result, pxq's Topology::CrossCore): its two-core count on its own row
        tc = out[-1]["capabilities"].get("two_cores") or {}
        if tc.get("value") == "this configuration" and tc.get("result"):
            bid = next((b["id"] for b in boards if b["name"] == tc["result"]["board"]), None)
            if bid is None:
                sys.exit(f"{n}: capabilities two_cores: result board {tc['result']['board']!r} is no board")
            out[-1]["smp"].setdefault(bid, {k: tc["result"][k] for k in ("runs", "errors", "runs_with_errors")})
        if two:
            out[-1]["speed2"] = {b: sp[n] for b, (sp, _) in two.items() if n in sp and (b in d["speed"] or not d["speed"])}
    # the stress tests' unit summaries (site/stress_summaries.py): each count on the row and in the mode it was
    # measured on; a board's ISR count from a summary where the campaigns' records give one too stops the run
    by_rec = {x["record_name"]: x for x in out}
    for rec, o in stress_summaries.for_rows(stress_summaries.load(ROOT), {b["name"]: b["id"] for b in boards}, meta,
                                            {x["name"]: x["record_name"] for x in out}).items():
        x = by_rec[rec]
        for key in ("stress", "smp"):
            for b, c in o.get(key, {}).items():
                if b in x[key]:
                    sys.exit(f"{rec}: {key} on {b} from both the campaigns' records and a summary")
                x[key][b] = c
            if o.get(key + "_summaries"):
                x[key + "_summaries"] = o[key + "_summaries"]
        for k_in, k_out in (("mp_stress", "stress"), ("mp_stress_two_cores", "stress_two_cores"), ("mp_also", "stress_also"),
                            ("lock_isr", "lock_isr")):
            if o.get(k_in):
                if not x["mp"]:
                    sys.exit(f"{rec}: {k_in} from a summary, and the row has no modes")
                x["mp"][k_out] = o[k_in]
    out.sort(key=lambda x: x["name"].lower())
    for f in findings.values():
        if not f["configurations"]:
            sys.exit(f"finding {f['id']}: no configuration in libs-meta.json names it")
    json.dump({"boards": boards, "contract": contract_run, "findings": list(findings.values()), "libs": out},
              open(a.out, "w"), indent=1, ensure_ascii=False)
    print(f"{len(out)} configurations, {len(boards)} boards -> {a.out}")
    # A record whose commit is unknown or had uncommitted changes cannot be
    # rebuilt by lab/tools/verify-build.sh: say so (never publish such numbers).
    for bi in boards:
        for k in ("bench", "mp_bench", "rust_bench", "nordic_bench", "size"):
            if k not in bi:
                continue
            c = bi[k].get("commit") or "none"
            if c in ("none", "unknown") or c.endswith("+dirty"):
                print(f"WARNING: {bi['id']} {k} {bi[k]['record']}: commit {c}, cannot be rebuilt", file=sys.stderr)


if __name__ == "__main__":
    main()
