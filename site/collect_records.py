#!/usr/bin/env python3
"""Copy the result records the comparison page shows into records/, so that
a reader can check them (site/content/reproduce.md).

Usage (on the lab host): site/collect_records.py [--runs DIR] [--stress DIR ...] [--mp-stress DIR ...]
       site/collect_records.py --sub NAME [--libs-run] --stress DIR ... [--mp-stress DIR ...]

records/bench/: the benchmark, Rust, multi-producer and size record of each
  board that site/data/libs.json names, and the placement records that
  site/data/placement*.json name. Taken from --runs (default ~/lab-runs).
records/stress/: one short stress run per board and mode as a reference for
  a run on your own board: the ISR stress records (*-rb-stress-*) of the
  --stress directories and the two-interrupt stress records
  (*-rb-mp-stress-*) of the --mp-stress directories, except the -extra ones
  (libraries held back from the public tree); none given: records/stress is
  left as it is. Of a campaign directory (one with runs.tsv) not every
  record is taken but the first run that passed (exit 0) of each mode, for
  the two-interrupt test of each mode with random and with aimed interrupts.
records/campaign/: per board a summary of the night campaigns the page's
  stress counts come from (libs.json boards[].stress.campaigns, in --runs):
  per mode and library the valid runs and the runs with errors
  (firmware/nrf5340-rb-stress/reference.py make); repeat.sh compares a run
  on your own board with it.

--sub NAME (a later campaign beside the published ones, 2026-12-02): records/bench
  and the files directly in records/stress and records/campaign are left as
  they are (an archived series stays whole, records/archived.json); the
  stress records go to records/stress/NAME/ (made anew) and the summaries to
  records/campaign/NAME/BOARD.json, one per board from that board's --stress
  directories (a directory ends in -BOARD, the id in site/data/libs.json; a
  campaign in parts: all its parts). --libs-run: the runs of a campaign
  of named libraries (run.sh LIBS, marked "partial", no part) are taken too
  (the Pico 2's two-core configuration, library 41, 2026-12-02: its own
  image with libraries 0, 35 and 41).

Files in records/bench that are no longer named are removed. A record with
a word from site/embargo.txt is refused.
"""
import glob
import json
import os
import shutil
import subprocess
import sys

SITE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(SITE)


def embargo_words():
    p = os.path.join(SITE, "embargo.txt")
    if not os.path.exists(p):
        return []
    return [w.strip().lower() for w in open(p) if w.strip() and not w.startswith("#")]


def copy(src, dst_dir, words):
    text = open(src).read()
    low = text.lower()
    for w in words:
        if w in low:
            sys.exit(f"{src}: contains an embargoed word, not copied")
    os.makedirs(dst_dir, exist_ok=True)
    shutil.copyfile(src, os.path.join(dst_dir, os.path.basename(src)))


def stress_records(d, pat):
    """The records to take from directory d: all that match pat, or, of a
    campaign directory, the first run with exit 0 per mode (and aim)."""
    tsv = os.path.join(d, "runs.tsv")
    if not os.path.exists(tsv):
        return sorted(glob.glob(os.path.join(d, pat)))
    rows = [l.rstrip("\n").split("\t") for l in open(tsv)]
    head, first = rows[0], {}
    for row in rows[1:]:
        r = dict(zip(head, row))
        rec = r.get("record", "-")
        if r.get("exit") != "0" or rec == "-":
            continue
        rec = os.path.join(d, os.path.basename(rec))
        if os.path.exists(rec):
            first.setdefault((r["mode"], r.get("aim", "")), rec)
    return [first[k] for k in sorted(first)]


def main():
    args = sys.argv[1:]
    runs = os.path.expanduser("~/lab-runs")
    stress, mpstress, sub, libs_run = [], [], None, False
    while args:
        a = args.pop(0)
        if a == "--runs":
            runs = args.pop(0)
        elif a == "--sub" and args and args[0] and "/" not in args[0] and not args[0].startswith((".", "-")):
            sub = args.pop(0)
        elif a == "--libs-run":
            libs_run = True
        elif a in ("--stress", "--mp-stress"):
            while args and not args[0].startswith("--"):
                (stress if a == "--stress" else mpstress).append(args.pop(0))
        else:
            sys.exit(__doc__)
    words = embargo_words()
    libs = json.load(open(os.path.join(SITE, "data/libs.json")))
    if sub:
        if not stress:
            sys.exit("--sub needs --stress")
        return collect_sub(sub, libs, stress, mpstress, words, libs_run)
    names = set()
    for b in libs["boards"]:
        for k in ("bench", "rust_bench", "mp_bench", "nordic_bench", "size"):
            if b.get(k):
                names.add(b[k]["record"])
    for f in ("placement.json", "placement-rust.json", "placement-mp.json"):
        pl = os.path.join(SITE, "data", f)
        if os.path.exists(pl):
            for b in json.load(open(pl)).values():
                names.update(b["records"].values())
    bench = os.path.join(ROOT, "records/bench")
    os.makedirs(bench, exist_ok=True)
    for old in os.listdir(bench):
        if old not in names:
            os.remove(os.path.join(bench, old))
    for n in sorted(names):
        src = os.path.join(runs, n)
        if not os.path.exists(src):
            sys.exit(f"{src}: named by the page data but not found")
        copy(src, bench, words)
    print(f"records/bench: {len(names)} records")
    cdir = os.path.join(ROOT, "records/campaign")
    os.makedirs(cdir, exist_ok=True)
    want = set()
    for b in libs["boards"]:
        camps = (b.get("stress") or {}).get("campaigns") or []
        if not camps:
            continue
        dirs = [os.path.join(runs, c) for c in camps]
        for d in dirs:
            if not os.path.isdir(d):
                sys.exit(f"{d}: named by the page data but not found")
        out = os.path.join(cdir, b["id"] + ".json")
        subprocess.run([sys.executable, os.path.join(ROOT, "firmware/nrf5340-rb-stress/reference.py"), "make",
                        *dirs, "--out", out], check=True, stdout=subprocess.DEVNULL)
        low = open(out).read().lower()
        for w in words:
            if w in low:
                os.remove(out)
                sys.exit(f"{out}: contains an embargoed word, removed")
        want.add(b["id"] + ".json")
    for old in os.listdir(cdir):
        if old not in want:
            os.remove(os.path.join(cdir, old))
    print(f"records/campaign: {len(want)} boards")
    if stress or mpstress:
        copy_stress(os.path.join(ROOT, "records/stress"), stress, mpstress, words)


def copy_stress(sdir, stress, mpstress, words, libs_run=False):
    shutil.rmtree(sdir, ignore_errors=True)
    n = 0
    for d, pat in [(d, "*-rb-stress-*.json") for d in stress] + [(d, "*-rb-mp-stress-*.json") for d in mpstress]:
        for f in stress_records(d, pat):
            r = json.load(open(f))
            # a part of a campaign in parts (it names its part) is taken; any other partial run is not
            if "-extra-" in os.path.basename(f) or r.get("with_extra") or (r.get("partial") and not r.get("part")
                                                                            and not libs_run):
                continue
            copy(f, sdir, words)
            n += 1
    print(f"{os.path.relpath(sdir, ROOT)}: {n} records")


def collect_sub(sub, libs, stress, mpstress, words, libs_run=False):
    """--sub NAME: a later campaign's records and summaries beside the published ones (see the module text)."""
    ids = sorted((b["id"] for b in libs["boards"]), key=len, reverse=True)
    by_board = {}
    for d in stress:
        base = os.path.basename(os.path.normpath(d))
        b = next((i for i in ids if base.endswith("-" + i)), None)
        if b is None or not os.path.isdir(d):
            sys.exit(f"{d}: not a directory ending in -BOARD (a board of site/data/libs.json)")
        by_board.setdefault(b, []).append(d)
    copy_stress(os.path.join(ROOT, "records/stress", sub), stress, mpstress, words, libs_run)
    cdir = os.path.join(ROOT, "records/campaign", sub)
    shutil.rmtree(cdir, ignore_errors=True)
    os.makedirs(cdir)
    for b, dirs in sorted(by_board.items()):
        out = os.path.join(cdir, b + ".json")
        subprocess.run([sys.executable, os.path.join(ROOT, "firmware/nrf5340-rb-stress/reference.py"), "make",
                        *dirs, "--out", out], check=True, stdout=subprocess.DEVNULL)
        low = open(out).read().lower()
        for w in words:
            if w in low:
                os.remove(out)
                sys.exit(f"{out}: contains an embargoed word, removed")
    print(f"records/campaign/{sub}: {len(by_board)} boards")


if __name__ == "__main__":
    main()
