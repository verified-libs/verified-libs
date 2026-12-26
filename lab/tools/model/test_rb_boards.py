#!/usr/bin/env python3
"""test_rb_boards.py: rb-boards.sh (the ring buffers' driver, tools-v1.21.25: update.sh's bench carry, write budget and
boards moved verbatim behind kinds/rb/update.tsv) without a board: a tools tree of its own (rb-boards.sh beside a
stand-in update-board.sh that logs its start and arguments, waits a little and marks the board done, or writes W/STOP on
the board FAIL_BOARD names), a git repository with the measuring commit, a made-up measuring tree's bench bundles and a
library worktree with stored bench records. Checks: (1) every board done: exit 0, the boards side by side, 30 s between
their starts, the Pico 2 last and alone, each done marker the measuring commit; (2) the carry: an adapter whose images are its stored record's is
carried (bench-carried.txt), the plan and bundles-run.txt keep the other's bundle only; writes.txt counts them;
(3) BOARDS chooses: exit 4 and "still to run" for the others; a start after it runs those only; (4) a board's fault:
exit 3, W/STOP; (5) above MAXW: exit 2, "above the cap", no board starts; (6) BENCHALL: the carried adapter measured too.
Usage: python3 -I test_rb_boards.py   exit 0: as expected"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

H = os.path.dirname(os.path.abspath(__file__))
fails = 0


def check(cond, what):
    global fails
    print(("ok   " if cond else "FAIL ") + what)
    fails += not cond


STANDIN = r'''#!/bin/bash
W=$1 LB=$2; . "$W/vars.sh"
echo "start $LB $(date +%s.%N) [$*] skip=[${VL_SKIP_ISR:-}]" >> "$W/../events.log"
sleep 1
if [ "$LB" = "${FAIL_BOARD:-}" ]; then echo "$LB: a stand-in fault" >> "$W/STOP"; exit 2; fi
mkdir -p "$W/boards/$LB"; echo "$MC" > "$W/boards/$LB/done"; echo "end $LB $(date +%s.%N)" >> "$W/../events.log"
'''
PAIRS = [("nrf5340dk", "nrf5340"), ("pico2", "rp2350"), ("sam-d20-xpro", "samd20")]


def setup(t):
    tools = os.path.join(t, "tools", "lab", "tools", "model")
    os.makedirs(tools)
    shutil.copy(os.path.join(H, "rb-boards.sh"), tools)
    open(os.path.join(tools, "update-board.sh"), "w").write(STANDIN)
    repo = os.path.join(t, "repo")
    subprocess.run(["git", "init", "-q", repo], check=True)
    open(os.path.join(repo, "x"), "w").write("x")
    g = ["git", "-C", repo]
    subprocess.run(g + ["add", "x"], check=True)
    subprocess.run(g + ["-c", "user.name=t", "-c", "user.email=t@t", "-c", "core.hooksPath=/dev/null", "commit", "-q", "-m", "mc"], check=True)
    mc = subprocess.run(g + ["rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    T = os.path.join(t, "T")
    os.makedirs(os.path.join(T, "firmware/nrf5340-rb-bench/build/libs"))
    wt = os.path.join(t, "wt")
    for lb, fb in PAIRS:
        # adapter_a: built as stored (carried); adapter_b: another image (measured)
        d = os.path.join(T, "firmware/nrf5340-rb-bench/build/v2", fb)
        os.makedirs(d)
        json.dump({"bundle": 0, "fixed_sha256": "fx", "boot_image_sha256": "bt",
                   "images": [{"adapter": "adapter_a", "place": p, "image_sha256": f"a{p}"} for p in (0, 4)]}, open(os.path.join(d, "bundle0.json"), "w"))
        json.dump({"bundle": 1, "fixed_sha256": "fx", "boot_image_sha256": "bt",
                   "images": [{"adapter": "adapter_b", "place": p, "image_sha256": f"new{p}"} for p in (0, 4)]}, open(os.path.join(d, "bundle1.json"), "w"))
        for ad, sh in (("adapter_a", "a"), ("adapter_b", "old")):
            r = os.path.join(wt, "libs", "lx", "rb", "lx", "configs", ad[-1], "records", "bench-v2-2026-01-01")
            os.makedirs(r, exist_ok=True)
            json.dump({"adapter": ad, "fixed_sha256": "fx", "boot_image_sha256": "bt",
                       "images": [{"place": p, "image_sha256": f"{sh}{p}"} for p in (0, 4)]}, open(os.path.join(r, fb + ".json"), "w"))
    return os.path.join(t, "tools", "lab", "tools", "model", "rb-boards.sh"), repo, mc, T, wt


def work(t, mc, T, name, codes="flash"):
    w = os.path.join(t, name, "lwrb")
    os.makedirs(os.path.join(w, "host"))
    open(os.path.join(w, "vars.sh"), "w").write(f"MC={mc}\n")
    open(os.path.join(w, "boards.plan"), "w").write("".join(f"{lb}\t{fb}\tadapter_a,adapter_b\tlx@{codes}\t{codes.replace('+', ' ')}\t-\t-\n" for lb, fb in PAIRS))
    return w


def run(script, w, wt, repo, mc, T, maxw="20", boards="", benchall="", **env):
    e = dict(os.environ, **env)
    r = subprocess.run(["bash", script, w, wt, "lx", T, repo, mc, maxw, boards, "", benchall], capture_output=True, text=True, env=e, timeout=600)
    ev = os.path.join(os.path.dirname(w), "events.log")
    events = [l.split() for l in open(ev)] if os.path.exists(ev) else []
    return r, events


with tempfile.TemporaryDirectory(dir=os.path.expanduser("~/vl-scratch") if os.path.isdir(os.path.expanduser("~/vl-scratch")) else None) as t:
    script, repo, mc, T, wt = setup(t)
    # (1), (2)
    w = work(t, mc, T, "a")
    r, ev = run(script, w, wt, repo, mc, T)
    starts = {e[1]: float(e[2]) for e in ev if e[0] == "start"}; ends = {e[1]: float(e[2]) for e in ev if e[0] == "end"}
    check(r.returncode == 0, f"every board done: exit 0 ({(r.stdout + r.stderr).strip()[-160:]})")
    check(len(starts) == 3 and starts["sam-d20-xpro"] - starts["nrf5340dk"] >= 30, f"30 s between the starts ({starts})")
    check(starts["pico2"] > max(ends["nrf5340dk"], ends["sam-d20-xpro"]), "the Pico 2 last, alone: it starts after the others ended, though the plan names it before the SAM D20")
    check(all(open(os.path.join(w, "boards", lb, "done")).read().strip() == mc for lb, _ in PAIRS), "each board's done marker the measuring commit")
    bc = open(os.path.join(w, "host", "bench-carried.txt")).read()
    check(bc.count("adapter_a: carried, byte-identical") == 3 and bc.count("adapter_b: to measure") == 3, "the carry: adapter_a carried, adapter_b to measure")
    check(all(l.split("\t")[2] == "adapter_b" for l in open(os.path.join(w, "boards.plan"))) and
          open(os.path.join(w, "host", "bundles-run.txt")).read() == "nrf5340 1\nrp2350 1\nsamd20 1\n", "the plan and bundles-run.txt keep adapter_b's bundle only")
    wr = open(os.path.join(w, "writes.txt")).read()
    check("in total: up to 6 writes (the cap: 20)" in wr, f"writes.txt: one bench bundle and one ISR code per board ({wr.strip().splitlines()[-1]})")
    # (3)
    w = work(t, mc, T, "b")
    r, ev = run(script, w, wt, repo, mc, T, boards="pico2")
    check(r.returncode == 4 and "still to run: nrf5340dk,sam-d20-xpro" in r.stdout and [e[1] for e in ev if e[0] == "start"] == ["pico2"],
          "BOARDS pico2: exit 4, still to run: the two others")
    r, ev = run(script, w, wt, repo, mc, T)
    check(r.returncode == 0 and [e[1] for e in ev if e[0] == "start"] == ["pico2", "nrf5340dk", "sam-d20-xpro"], "a start after it: the two others only, exit 0")
    # (4)
    w = work(t, mc, T, "c")
    r, ev = run(script, w, wt, repo, mc, T, FAIL_BOARD="sam-d20-xpro")
    check(r.returncode == 3 and os.path.exists(os.path.join(w, "STOP")), "a board's fault: exit 3, W/STOP")
    check(not any(e[1] == "pico2" for e in ev if e[0] == "start"), "  the Pico 2 is not started after it")
    # (5)
    w = work(t, mc, T, "d")
    r, ev = run(script, w, wt, repo, mc, T, maxw="3")
    check(r.returncode == 2 and "above the cap of 3" in r.stderr and not ev, "above MAXW: exit 2, no board starts")
    w = work(t, mc, T, "d2", "flash+sram")   # the real campaign writes the smoke's first location again (tools-v1.21.36)
    r, ev = run(script, w, wt, repo, mc, T, maxw="7")
    check(r.returncode == 2 and "can make 12 writes" in r.stderr and not ev, "two code locations in one ISR campaign: three writes a board, not two")
    # (6)
    w = work(t, mc, T, "e")
    r, ev = run(script, w, wt, repo, mc, T, boards="pico2", benchall="1")
    check(r.returncode == 4 and open(os.path.join(w, "boards.plan")).read().split("\n")[1].split("\t")[2] == "adapter_a,adapter_b",
          "BENCHALL: the carried adapter measured too")
print(f"test_rb_boards: {fails} cases not as expected")
sys.exit(1 if fails else 0)
