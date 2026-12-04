#!/bin/bash
# The ring buffers' full ISR and two-interrupt campaign of 2026-12-01 (lab/plans/2026-12-01-rb-campaign-plan.md; the
# reviewer's rulings of 2026-12-01: option (B), at most 51 writes, 9 per board). Per board, from its own copy of the
# series tree (~/vl-night/<board>, as night-all.sh), one thing after the other, detached:
#   smoke: the ISR smoke: every rotation entry once, shrunk (MAX_RUNS=17, TRANSFERS_OVERRIDE=2000,
#          SWEEP_REPS_OVERRIDE=1), the groups in reverse order (GROUP_ORDER=reverse: SRAM first, so that it ends on the
#          flash bundle the campaign starts with); the SAM D20 in its three parts, 3, 2, 1 (LIBS_BUNDLE=1). Read by hand
#          before the night.
#   night: the ISR campaign, one pass (MAX_RUNS=17; the SAM D20 in parts 1, 2, 3), then the two-interrupt smoke (every
#          entry from SRAM, then flash: HALF_RUNS, GROUP_ORDER=reverse, shrunk; the SAM D20 from flash), checked; a
#          failed check stops the board (<board>.STOPPED); then the two-interrupt campaign, 5 h (AIM_SLOW=all).
# -O2 only (FLAGS_ROTATION), one library per reset (PER_LIB=1); the Pico 2 as night-all.sh (NO_CACHE_OFF=1,
# ROTATION_SMP=1). A board whose queue (~/vl-queue) has a job waiting or running is not started.
# A check passes when every run of the directory has exit 0 and a record, the campaign did not stop early, and the
# number of runs is the one asked for.
# xsmoke / xnight (2026-12-02, the reviewer's ruling (a)): pxq's two-core form, library 41 (run.sh XCORE=1), on the
#   Pico 2 alone, after its night (pico2.done in ~/lab-runs/rbnight): LIBS=0,35,41, two passes (ROTATION_SMP=1),
#   both grouped by code location (GROUP_PASSES=1: one bundle change per step); xsmoke shrunk and reversed (SRAM,
#   then flash: 2 writes), xnight flash then SRAM (1 write). Its own copy (~/vl-night/pico2-xcore) and log directory
#   (~/lab-runs/rbxcore); the Pico 2's watcher as in the night (both steps).
# mp-resume (the Pico 2 alone; the reviewer's ruling (A), 2026-12-01): after the stop of 22:09 UTC (a write over
#   40 s at the switch to the combined bundle: uart_host.py's partial path, the stub and each changed image with
#   --restore-unwritten), the two-interrupt smoke and campaign again, in the board's copy as it is (no new copy). On
#   the Pico 2 every bundle switch takes the whole-bundle path: before each step its flash state file
#   (~/.cache/verified-libs/flash, uart_host.py) is removed, so its first download is the whole bundle (within a
#   step every switch changes all slots: whole anyway). The 40 s watch stays. Needs the STOPPED cleared (by hand,
#   with the reason in the log).
# Usage: bash lab/tools/rb-night.sh smoke|night|mp-resume|xsmoke|xnight SRC_TREE BOARD...    (SRC_TREE: a clean worktree at the series commit,
#   its libraries fetched). Logs: ~/lab-runs/rbnight/<board>.log, <board>.<step>.ok / .FAILED, <board>.STOPPED.
set -uo pipefail
phase=${1:?smoke or night}; SRC=$(cd "${2:?source tree}" && pwd); shift 2
# the lab's pre-flight gate (2026-12-04): run only where lab/tools/preflight-gate.sh is, so a tree without it (the public one) runs as before
G="$(dirname "$0")/preflight-gate.sh"; [ ! -f "$G" ] || bash "$G" "$SRC" "rb-night.sh $phase" ${NO_PREFLIGHT:+--no-preflight "$NO_PREFLIGHT"} || exit 3
BOARDS=("$@"); [ ${#BOARDS[@]} -gt 0 ] || { echo "no board"; exit 2; }
LOGD=$HOME/lab-runs/rbnight
case $phase in xsmoke|xnight) LOGD=$HOME/lab-runs/rbxcore ;; esac
mkdir -p "$LOGD"
PARTS=("$(seq -s, 0 12)" "$(seq -s, 13 26)" "$(seq -s, 27 34),$(seq -s, 36 39)")   # the SAM D20's (control 35 added)

say() { echo "$(date -u +%FT%TZ) $b: $*" >> "$LOGD/$b.log"; }

check() {   # DIR WANT_RUNS NAME: ok, or FAILED with the reason
    # Every run (retries aside) gave a record and exited 0 or 1, none says its libraries were not error-free
    # ("error-free: False", the runners' own verdict line), and the campaign did not stop early. A run whose control
    # was not caught (exit 1 with every library error-free) is not a failure here: at a smoke's shrunk transfers the
    # control is caught in some runs only (2026-12-01); the count is reported.
    local d=$1 want=$2 name=$3 n norec bad nf nt nc
    n=$(awk -F'\t' 'NR > 1 && $1 !~ /r$/' "$d/runs.tsv" 2>/dev/null | grep -c .)
    norec=$(awk -F'\t' 'NR > 1 && $11 == "-" {print $1}' "$d/runs.tsv" 2>/dev/null | paste -sd' ')
    bad=$(awk -F'\t' 'NR > 1 && $10 != "0" && $10 != "1" {print $1 ": exit " $10}' "$d/runs.tsv" 2>/dev/null | paste -sd' ')
    nf=$(grep -c "error-free: False" "$d/campaign.log" 2>/dev/null)
    nt=$(grep -c "error-free: True" "$d/campaign.log" 2>/dev/null)
    nc=$(grep -c "caught: False" "$d/campaign.log" 2>/dev/null)
    if [ "$n" = "$want" ] && [ -z "$norec" ] && [ -z "$bad" ] && [ "$nf" = 0 ] && [ "$nt" -ge "$n" ] \
       && ! grep -q "STOPPED EARLY" "$d/campaign.log" 2>/dev/null; then
        say "$name: ok ($n runs, every library error-free in each, control not caught in $nc; $d)"; touch "$LOGD/$b.$name.ok"; return 0
    fi
    say "$name: FAILED ($n of $want runs; no record: ${norec:-none}; ${bad:-no exit but 0/1}; not error-free in $nf; verdicts $nt; $d)"
    touch "$LOGD/$b.$name.FAILED"; return 1
}

newest() { ls -dt "$HOME"/lab-runs/$1 2>/dev/null | head -1; }
# two campaigns that start in the same second would share a directory (campaign.sh names it by the second)
start_gap() { ( flock 8; sleep 2 ) 8>"$HOME/vl-dev/campaign-start.lock"; }
# the Pico 2 runs the rotation twice: its second pass is the two-core one (overnight.sh ROTATION_SMP=1)
passes() { if [ "$b" = pico2 ]; then echo 34; else echo 17; fi; }

# watch PID FINDDIR: in the night, while PID (the campaign's timeout process) runs, stop the board when a run of its
# campaign says a library was not error-free (the runners' verdict line "error-free: False"; the reviewer's rule,
# 2026-12-01): the campaign script is ended, not the run in hand, which finishes and writes its record; then no
# further step of the board runs (<board>.STOPPED). A control not caught is the method's (an invalid run), not a stop.
watch() {
    local pid=$1 d="" why="" every=15
    [ "$b" = pico2 ] && every=2   # the Pico 2's writes and failed runs are caught before a retry (below)
    while kill -0 "$pid" 2>/dev/null; do
        sleep "$every"
        [ -n "$d" ] || d=$(eval "$2")
        why=""
        if [ -n "$d" ] && grep -q "error-free: False" "$d/campaign.log" 2>/dev/null; then
            why="a run with a library not error-free in $d"
        elif [ "$b" = pico2 ]; then
            # the reviewer's condition for the Pico 2 (2026-12-01): a write that fails or takes over 40 s stops the
            # board, no blind retry. A failed write ends its run with exit 2 (run.sh), after which the campaign script
            # power-cycles (at least 5 s) and runs it again: that retry is not let start. A write is one
            # "probe-rs download" (common/uart_host.py) under the campaign's processes; over 40 s it stops the board.
            if [ -n "$d" ] && awk -F'\t' 'NR > 1 && $10 == "2"' "$d/runs.tsv" 2>/dev/null | grep -q .; then
                why="a run that failed on the board (exit 2) in $d: no retry"
            else
                local long
                long=$(python3 -I - "$pid" <<'PYW'
import subprocess, sys
root = sys.argv[1]
rows = [l.split(None, 3) for l in subprocess.run(["ps", "-eo", "pid=,ppid=,etimes=,args="], capture_output=True,
                                                   text=True).stdout.splitlines() if l.strip()]
kids, info = {}, {}
for r in rows:
    if len(r) == 4:
        kids.setdefault(r[1], []).append(r[0]); info[r[0]] = (int(r[2]), r[3])
todo, seen = [root], set()
while todo:
    x = todo.pop()
    for k in kids.get(x, []):
        if k not in seen:
            seen.add(k); todo.append(k)
for k in seen:
    t, a = info[k]
    if a.startswith("probe-rs download") and t > 40:
        print(f"{t} s: {a[:120]}")
PYW
)
                [ -z "$long" ] || why="a write over 40 s ($long)"
            fi
        fi
        if [ -n "$why" ]; then
            kill -TERM "$pid" 2>/dev/null
            touch "$LOGD/$b.STOPPED"
            say "STOPPED: $why (the campaign script ended; the run in hand finishes)"
            wait "$pid" 2>/dev/null
            return 1
        fi
    done
    wait "$pid" 2>/dev/null
    return 0
}

isr() {   # STEP HOURS [env...]: one overnight.sh run in the board's copy; prints its directory
    local step=$1 h=$2; shift 2
    local extra=(); [ "$b" = pico2 ] && extra=(NO_CACHE_OFF=1 ROTATION_SMP=1)
    start_gap
    ( cd "$dst/firmware/nrf5340-rb-stress" && exec env BOARD="$b" OUTDIR_TAG="$b" FLAGS_ROTATION=-O2 PER_LIB=1 "${extra[@]}" "$@" \
        timeout -k 60 $((h * 3600 + 3600)) bash "${OVN:-overnight.sh}" "$h" ) > /dev/null 2>&1 &
    local pid=$!
    if [ "$phase" != smoke ]; then watch "$pid" 'newest "overnight-*Z-$b"' >&2; else wait "$pid"; fi
    sleep 2
    newest "overnight-*Z-$b"
}

# whole_next: the Pico 2's next download is the whole bundle (uart_host.py takes its partial path only with a state
# file that names the slots the board holds; 2026-12-01, the reviewer's condition)
whole_next() {
    [ "$b" = pico2 ] || return 0
    local f
    f=$HOME/.cache/verified-libs/flash/$(python3 -I -c 'import sys, zlib; print(zlib.crc32(sys.argv[1].encode()).to_bytes(4, "big").hex())' "--chip RP235x --probe $(awk -v b="$b" '$1 == b {print $4 ":" $5}' "$dst/lab/boards.conf")").json
    rm -f "$f"; say "whole-bundle path: state file $(basename "$f") removed"
}

mp() {   # HOURS [env...]: one campaign.sh run; prints its directory
    local h=$1; shift
    whole_next
    start_gap
    ( cd "$dst/firmware/rb-mp-stress" && exec env BOARD="$b" AIM_SLOW=all "$@" timeout -k 60 $((h * 3600 + 3600)) bash campaign.sh "$h" ) \
        > /dev/null 2>&1 &
    local pid=$!
    local find='dirname "$(grep -l "board $b " "$HOME"/lab-runs/mp-campaign-*/campaign.log 2>/dev/null | xargs ls -t | head -1)"'
    # watched in every phase but the smoke (eef19b3 watched in "night" only, so mp-resume ran unwatched: 2026-12-01,
    # a stand-in watcher took over for that run)
    if [ "$phase" != smoke ]; then sleep 10; watch "$pid" "$find" >&2; else wait "$pid"; fi
    sleep 2
    eval "$find"
}

one() {   # the board's steps, in its copy
    dst=$HOME/vl-night/$b${DSTN:-}
    say "$phase at $(cat "$dst/COMMIT")"
    local np; np=$(passes)
    local smoke=(MAX_RUNS=$np TRANSFERS_OVERRIDE=2000 SWEEP_REPS_OVERRIDE=1 GROUP_ORDER=reverse) d k
    local x=(XCORE=1 LIBS=0,35,41 GROUP_PASSES=1)
    local OVN=overnight.sh   # xsmoke/xnight: the two-core copy (2026-12-03); overnight.sh, run.sh, decode.py as on main
    case $phase in xsmoke|xnight) OVN=overnight_xcore.sh ;; esac
    if [ "$phase" = xsmoke ]; then
        whole_next
        d=$(isr isr-smoke 3 "${smoke[@]}" "${x[@]}"); check "$d" "$np" xcore-smoke || return 1
        [ ! -e "$LOGD/$b.STOPPED" ] || return 1
        say "done"; touch "$LOGD/$b.xsmoke.done"; return 0
    fi
    if [ "$phase" = xnight ]; then
        whole_next
        d=$(isr isr 4 MAX_RUNS="$np" "${x[@]}")
        [ ! -e "$LOGD/$b.STOPPED" ] || return 1
        check "$d" "$np" xcore || return 1
        say "done"; touch "$LOGD/$b.xnight.done"; return 0
    fi
    if [ "$phase" = mp-resume ]; then
        mp_steps; return $?
    fi
    if [ "$phase" = smoke ]; then
        if [ "$b" = sam-d20-xpro ]; then
            for k in ${SMOKE_PARTS:-3 2 1}; do   # SMOKE_PARTS: these parts only, e.g. "2 1"
                d=$(isr isr-smoke 3 "${smoke[@]}" LIBS="${PARTS[$((k - 1))]}" LIBS_BUNDLE=1 CAMPAIGN_PART="$k/3")
                check "$d" 17 "isr-smoke-part$k" || return 1
            done
        else
            d=$(isr isr-smoke 3 "${smoke[@]}"); check "$d" "$np" isr-smoke || return 1
        fi
        return 0
    fi
    # night: the ISR campaign, one pass
    if [ "$b" = sam-d20-xpro ]; then
        for k in 1 2 3; do
            d=$(isr isr "8" MAX_RUNS=17 LIBS="${PARTS[$((k - 1))]}" LIBS_BUNDLE=1 CAMPAIGN_PART="$k/3")
            [ ! -e "$LOGD/$b.STOPPED" ] || return 1
            check "$d" 17 "isr-part$k" || say "ISR part $k not whole (the campaign goes on; see the check)"
        done
    else
        local h=12; [ "$b" = nucleo-g474re ] && h=6; [ "$b" = pico2 ] && h=9
        d=$(isr isr "$h" MAX_RUNS="$np")
        [ ! -e "$LOGD/$b.STOPPED" ] || return 1
        check "$d" "$np" isr || say "ISR campaign not whole (see the check)"
    fi
    # the two-interrupt smoke, then its campaign
    mp_steps
}

mp_steps() {   # the two-interrupt smoke, then its campaign (night, mp-resume)
    local d
    local mpn=16 half=(HALF_RUNS=8 GROUP_ORDER=reverse); [ "$b" = sam-d20-xpro ] && { mpn=8; half=(); }
    d=$(mp 2 MAX_RUNS=$mpn TRANSFERS_OVERRIDE=20000 "${half[@]}")
    if ! check "$d" $mpn mp-smoke; then
        touch "$LOGD/$b.STOPPED"; say "STOPPED: the two-interrupt smoke failed; no two-interrupt campaign"; return 1
    fi
    d=$(mp 5); say "two-interrupt campaign: $d"
    [ ! -e "$LOGD/$b.STOPPED" ] || return 1
    say "done"; touch "$LOGD/$b.done"
}

case $phase in smoke|night) ;;
    mp-resume) [ "${BOARDS[*]}" = pico2 ] || { echo "mp-resume: the Pico 2 alone"; exit 2; } ;;
    xsmoke|xnight)
        [ "${BOARDS[*]}" = pico2 ] || { echo "$phase: the Pico 2 alone"; exit 2; }
        [ -e "$HOME/lab-runs/rbnight/pico2.done" ] || { echo "$phase: the Pico 2's night has not ended (no ~/lab-runs/rbnight/pico2.done)"; exit 2; }
        [ ! -e "$HOME/lab-runs/rbnight/pico2.STOPPED" ] || { echo "$phase: the Pico 2's night stopped"; exit 2; }
        [ "$phase" = xsmoke ] || [ -e "$LOGD/pico2.xsmoke.done" ] || { echo "xnight: no passed xsmoke ($LOGD/pico2.xsmoke.done)"; exit 2; } ;;
    *) echo "phase: smoke, night, mp-resume, xsmoke or xnight"; exit 2 ;; esac
[ -z "$(git -C "$SRC" status --porcelain)" ] || { echo "$SRC is not clean"; exit 2; }
commit=$(bash "$SRC/lab/tools/source-commit.sh" "$SRC")
for b in "${BOARDS[@]}"; do
    grep -q "^$b " "$SRC/lab/boards.conf" || { echo "$b: not in lab/boards.conf"; exit 2; }
    q=$(python3 -I "$HOME/vl-wt-kind-pools/lab/tools/boardqueue.py" status 2>/dev/null | grep "^$b:")
    case "$q" in *"worker none; waiting 0,"*) ;; *) echo "$b: its queue is not empty or a worker runs: $q"; exit 2 ;; esac
    [ ! -e "$LOGD/$b.STOPPED" ] || { echo "$b: STOPPED ($LOGD/$b.STOPPED)"; exit 2; }
done
DSTN=""; case $phase in xsmoke|xnight) DSTN=-xcore ;; esac
for b in "${BOARDS[@]}"; do
    dst=$HOME/vl-night/$b$DSTN
    mkdir -p "$dst"
    if [ "$phase" = mp-resume ]; then
        [ "$(cat "$dst/COMMIT")" = "$commit" ] || { echo "$b: its copy is at $(cat "$dst/COMMIT"), not $commit"; exit 2; }
    else
    rsync -a --delete --exclude 'site/_build' \
        --exclude 'build/*.o' --exclude 'build/flash' --exclude 'build/sram' --exclude 'build/ccm' \
        --exclude 'build/itcm' --exclude 'build/fw.*' --exclude 'build/.board' \
        "$SRC/firmware" "$SRC/lab" "$dst/"
    echo "$commit" > "$dst/COMMIT"
    fi
    echo "$b: $phase at $commit -> $dst, log $LOGD/$b.log"
    ( export b phase LOGD SMOKE_PARTS DSTN; export -f say check newest start_gap passes watch whole_next isr mp mp_steps one; export PARTS_S="${PARTS[*]}"
      nohup setsid bash -c 'PARTS=($PARTS_S); dst=$HOME/vl-night/$b$DSTN; one' > "$LOGD/$b.$phase.out" 2>&1 & )
    sleep 3   # distinct start seconds (campaign directories are named by the second)
done
