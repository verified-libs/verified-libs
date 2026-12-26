#!/usr/bin/env python3
"""test_kind_boards.py: kind-boards.sh (the kinds' boards and records stages, tools-v1.21.22) without a board: a tools
tree of its own (kind-boards.sh and kinds.py beside a made-up kind "fake" whose descriptor names stand-in build, board and
records scripts), a git repository with one commit (the measuring commit), and an update's work directory (vars.sh,
host/kinds-differ.txt, kinds-plan.txt). The stand-in board script logs its start and end, waits a little, writes what
its environment says and ends with the last line "fake-board <labboard>: done, N writes"; it stops (W/STOP, exit 2) on
the board FAIL_BOARD names. Checks: (1) the nRF5340 runs alone and first, the other four after it and side by side, the
Pico 2 last and alone;
each board's records under W/boards/<labboard>/records-fake; every board done, exit 0; (2) a second start runs nothing
(done markers); (3) a board that writes more than its plan stops every board (exit 3); (4) a board's fault stops the
others (W/STOP, the kind's STOP), exit 3, no done marker on the failed board, the Pico 2 never started; (5) the nRF5340's fault: no other board
starts; (6) KB_BOARDS chooses boards; (7) two kinds of one library run in work directories of their own.
Usage: python3 -I test_kind_boards.py   exit 0: as expected"""
import os
import shutil
import subprocess
import sys
import tempfile
import time

H = os.path.dirname(os.path.abspath(__file__))
fails = 0
PAIRS = [("nrf5340dk", "nrf5340"), ("nucleo-h723zg", "stm32h723"), ("pico2", "rp2350"), ("nucleo-g474re", "stm32g474"),
         ("nucleo-g0b1re", "stm32g0b1"), ("sam-d20-xpro", "samd20")]


def check(cond, what):
    global fails
    print(("ok   " if cond else "FAIL ") + what)
    fails += not cond


BOARD = r'''#!/bin/bash
W=$1 LB=$2 FB=$3 ADS=$4
echo "start $LB $(date +%s.%N) $W" >> "$KB_TEST_LOG"
sleep "${SLEEP:-0.5}"
[ -e "$W/STOP" ] && { echo "halted $LB" >> "$KB_TEST_LOG"; exit 2; }
if [ "$LB" = "${FAIL_BOARD:-}" ]; then echo "$LB: fault" >> "$W/STOP"; echo "fault $LB" >> "$KB_TEST_LOG"; exit 2; fi
n=1; [ "$LB" = "${MORE_BOARD:-}" ] && n=2
mkdir -p "$W/boards/$LB"; touch "$W/boards/$LB/ran-$ADS"
echo "end $LB $(date +%s.%N)" >> "$KB_TEST_LOG"
echo "some output"
echo "fake-board $LB: done, $n writes"
'''
RECORDS = r'''#!/bin/bash
W=$1 LB=$2 FB=$3 OUT=$4
[ -d "$W/boards/$LB" ] || exit 2
mkdir -p "$OUT/records/fake/$FB"; echo '{}' > "$OUT/records/fake/$FB/adapter_x.json"
'''


def tree(t, kinds=("fake",)):
    tools = os.path.join(t, "tools")
    md = os.path.join(tools, "lab", "tools", "model")
    os.makedirs(md)
    for f in ("kind-boards.sh", "kinds.py"):
        shutil.copy(os.path.join(H, f), md)
    for k in kinds:
        kd = os.path.join(tools, "kinds", k, "bench")
        os.makedirs(kd)
        open(os.path.join(md, f"{k}-board.sh"), "w").write(BOARD.replace("fake-board", f"{k}-board"))
        open(os.path.join(kd, "board-records.sh"), "w").write(RECORDS.replace("/fake/", f"/{k}/"))
        open(os.path.join(tools, "kinds", k, "update.tsv"), "w").write(
            "adapters\t^adapter\n"
            f"libs_from\tKB_TEST_LIBS\t{t}/libs\n"
            "fetch\ttrue\n"
            "build\techo build {FB} >> \"$KB_TEST_LOG.build\"\n"
            f"series\ts1\tbuild/{{FB}}\trecords/{k}/{{FB}}/{{A}}.json\tfixed\tlab/tools/model/{k}-board.sh\tbench/board-records.sh\n"
            f"writers\t{k}\nboot_stub\tno\ntools_txt\tno\n")
    os.makedirs(os.path.join(t, "libs"))
    repo = os.path.join(t, "repo")
    os.makedirs(os.path.join(repo, "kinds"))
    for k in kinds:
        os.makedirs(os.path.join(repo, "kinds", k))
        open(os.path.join(repo, "kinds", k, "README"), "w").write(k)
    g = ["git", "-C", repo]
    subprocess.run(["git", "init", "-q", repo], check=True)
    subprocess.run(g + ["add", "-A"], check=True)
    subprocess.run(g + ["-c", "user.name=t", "-c", "user.email=t@t", "-c", "core.hooksPath=/dev/null", "commit", "-q", "-m", "mc"], check=True)
    mc = subprocess.run(g + ["rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    return tools, repo, mc


def work(t, mc, kinds=("fake",), plan=1):
    w = os.path.join(t, "W")
    shutil.rmtree(w, ignore_errors=True)
    os.makedirs(os.path.join(w, "host"))
    open(os.path.join(w, "vars.sh"), "w").write(f"MC={mc}\nT={t}/tools\n")
    open(os.path.join(w, "host", "kinds-differ.txt"), "w").write("".join(f"{k} adapter_{k}\n" for k in kinds))
    open(os.path.join(w, "host", "commits.txt"), "w").write("tools 0\n")
    open(os.path.join(w, "kinds-plan.txt"), "w").write("".join(f"{k} {fb} {plan} s1:1\n" for k in kinds for _, fb in PAIRS))
    return w


def run(tools, repo, w, log, **env):
    e = dict(os.environ, VL_REPO=repo, KB_TEST_LOG=log, **env)
    e.pop("VL_HOST_LOCK", None)
    if os.path.exists(log):
        os.remove(log)
    r = subprocess.run(["bash", os.path.join(tools, "lab", "tools", "model", "kind-boards.sh"), w], capture_output=True, text=True, env=e,
                       timeout=600)
    events = [l.split() for l in open(log)] if os.path.exists(log) else []
    return r, events


with tempfile.TemporaryDirectory(dir=os.path.expanduser("~/vl-scratch") if os.path.isdir(os.path.expanduser("~/vl-scratch")) else None) as t:
    tools, repo, mc = tree(t)
    log = os.path.join(t, "events.log")

    # (1) order and parallelism, records, done
    w = work(t, mc)
    r, ev = run(tools, repo, w, log)
    check(r.returncode == 0, f"every board done: exit 0 ({r.stdout.strip().splitlines()[-1:] if r.stdout else r.stderr[-200:]})")
    starts = {e[1]: float(e[2]) for e in ev if e[0] == "start"}
    ends = {e[1]: float(e[2]) for e in ev if e[0] == "end"}
    others = [lb for lb, _ in PAIRS[1:] if lb != "pico2"]
    check(set(starts) == {lb for lb, _ in PAIRS}, "all six boards ran")
    check(all(starts[o] > ends["nrf5340dk"] for o in others), "the nRF5340 first, alone: every other board starts after it ended")
    check(max(starts[o] for o in others) < min(ends[o] for o in others), "the other four side by side")
    check(starts["pico2"] > max(ends[lb] for lb, _ in PAIRS if lb != "pico2"), "the Pico 2 last, alone: it starts after every other board ended")
    check(all(os.path.isfile(os.path.join(w, "boards", lb, "records-fake", "records", "fake", fb, "adapter_x.json")) for lb, fb in PAIRS),
          "each board's records in W/boards/<labboard>/records-fake")
    check(all(open(os.path.join(w, "boards", lb, "kinds.done")).read().strip() == mc for lb, _ in PAIRS), "each board's done marker names the measuring commit")
    check(os.path.isdir(os.path.join(w, "k-fake", "boards", "nrf5340dk")) and os.path.islink(os.path.join(w, "k-fake", "m-nrf5340dk")),
          "the kind's own work directory, the board's worktree linked into it")
    check(len(open(log + ".build").read().split("\n")) - 1 == 6, "the descriptor's build ran once per board")

    # (2) a second start runs nothing
    r, ev = run(tools, repo, w, log)
    check(r.returncode == 0 and not any(e[0] == "start" for e in ev), "a second start: done earlier, nothing runs")

    # (3) more writes than the plan
    w = work(t, mc)
    r, ev = run(tools, repo, w, log, MORE_BOARD="pico2")
    check(r.returncode == 3 and "above its plan" in open(os.path.join(w, "STOP")).read(), "a board above its plan: stopped, exit 3")
    check(not os.path.exists(os.path.join(w, "boards", "pico2", "kinds.done")), "  and it has no done marker")

    # (4) a board's fault stops the others
    w = work(t, mc)
    r, ev = run(tools, repo, w, log, FAIL_BOARD="nucleo-g474re", SLEEP="1")
    check(r.returncode == 3, "a board's fault: exit 3")
    check(not any(e[1] == "pico2" for e in ev if e[0] == "start"), "  the Pico 2 is not started after another board's fault")
    check(os.path.exists(os.path.join(w, "STOP")) and os.path.exists(os.path.join(w, "k-fake", "STOP")), "  W/STOP and the kind's STOP written")
    check(not os.path.exists(os.path.join(w, "boards", "nucleo-g474re", "kinds.done")), "  the failed board has no done marker")
    undone = {lb for lb, _ in PAIRS if not os.path.exists(os.path.join(w, "boards", lb, "kinds.done"))}
    r2, ev2 = run(tools, repo, w, log)
    check(r2.returncode == 0 and {e[1] for e in ev2 if e[0] == "start"} == undone,
          f"  a start after it: only the boards not done run ({len(undone)}), exit 0")

    # (5) the nRF5340's fault: no other board starts
    w = work(t, mc)
    r, ev = run(tools, repo, w, log, FAIL_BOARD="nrf5340dk")
    check(r.returncode == 3 and {e[1] for e in ev if e[0] == "start"} == {"nrf5340dk"}, "the nRF5340's fault: exit 3, no other board starts")

    # (6) KB_BOARDS chooses
    w = work(t, mc)
    r, ev = run(tools, repo, w, log, KB_BOARDS="pico2,sam-d20-xpro")
    check(r.returncode == 0 and {e[1] for e in ev if e[0] == "start"} == {"pico2", "sam-d20-xpro"}, "KB_BOARDS: only the boards named")

with tempfile.TemporaryDirectory(dir=os.path.expanduser("~/vl-scratch") if os.path.isdir(os.path.expanduser("~/vl-scratch")) else None) as t:
    # (7) two kinds of one library
    tools, repo, mc = tree(t, kinds=("ka", "kb"))
    log = os.path.join(t, "events.log")
    w = work(t, mc, kinds=("ka", "kb"), plan=1)
    open(os.path.join(w, "kinds-plan.txt"), "w").write("".join(f"{k} {fb} 1 s1:1\n" for k in ("ka", "kb") for _, fb in PAIRS))
    r, ev = run(tools, repo, w, log)
    dirs = {e[3] for e in ev if e[0] == "start"}
    check(r.returncode == 0 and dirs == {os.path.join(w, "k-ka"), os.path.join(w, "k-kb")},
          "two kinds: each runs in its own work directory, both done")

print(f"test_kind_boards: {fails} cases not as expected")
sys.exit(1 if fails else 0)
