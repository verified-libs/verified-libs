#!/bin/bash
# kind-boards.sh W: the boards and records stages of the kinds with a descriptor, for update.sh (tools-v1.21.22; the
# reviewer's shape of 2026-12-20). W: the update's work directory, with vars.sh (MC the measuring commit, T its tree),
# host/kinds-differ.txt (each kind whose images differ, and its adapters), kinds-plan.txt (kinds.py plan: per kind and
# board the writes planned). Per board that the plan gives a write (KB_BOARDS, a comma list of lab boards, chooses
# among them; empty: all): a worktree of the measuring commit W/m-<labboard>, and per kind the libraries at the tree's
# pins (W/libs-<labboard>-<kind>) and the descriptor's builds for that board, under the host lock (VL_HOST_LOCK); then,
# outside the lock, per kind each distinct runner of its series (<runner> W LABBOARD FWBOARD ADAPTERS) and its records
# script (<records> KW LABBOARD FWBOARD W/boards/<labboard>/records-<kind>). Each kind runs in a work directory of its
# own, KW = W/k-<kind> (its boards/<labboard>/ run directories; m-<labboard> a link to the board's worktree), so that two
# kinds of one library (ThreadX's pools and timers) never share a run directory. The nRF5340 first, then the other boards
# in parallel, and the Pico 2 last and alone, when they are all through: a write to it can stop a short probe read on
# another board. A runner's last line says its writes ("<name> <labboard>: done, N writes"); a board that writes more than
# its plan, a runner or records script that fails, or a STOP (any board's fault, written into W/STOP and every
# KW/STOP, which the board scripts read) stops every board. A board done at
# this measuring commit (W/boards/<labboard>/kinds.done) is not run again. After the boards: a kind's shared_build
# entry once, in the first board's worktree, into W/kind-<kind>-shared/. The records scripts and shared_build get
# KB_ADAPTERS (the library's adapters of the kind; shared_build also MC): sizes records per configuration from the
# start (tools-v1.21.24). Prints one line per board and the total.
# Exit 0 done; 3 stopped (W/STOP says why); 2 a failure of its own.
set -u
[ $# = 1 ] || { sed -n '2,20p' "$0" >&2; exit 2; }
W=$1
HERE=$(cd "$(dirname "$0")" && pwd)
TOOLS=$(cd "$HERE/../../.." && pwd)
KM=$HERE/kinds.py
REPO=${VL_REPO:-$HOME/vl-dev/newmodel}
. "$W/vars.sh" || exit 2
[ -n "${MC:-}" ] && [ -n "${T:-}" ] && [ -s "$W/host/kinds-differ.txt" ] && [ -s "$W/kinds-plan.txt" ] || { echo "kind-boards: $W lacks vars.sh's MC and T, host/kinds-differ.txt or kinds-plan.txt"; exit 2; }
PAIRS="nrf5340dk:nrf5340 nucleo-h723zg:stm32h723 pico2:rp2350 nucleo-g474re:stm32g474 nucleo-g0b1re:stm32g0b1 sam-d20-xpro:samd20"
fail() { echo "kind-boards: $*"; exit 2; }
stopall() { local k; echo "$1" >> "$W/STOP"; for k in "$W"/k-*/; do echo "$1" >> "${k}STOP"; done; }
stopped() { [ -e "$W/STOP" ] || ls "$W"/k-*/STOP >/dev/null 2>&1; }
planned() { awk -v b="$1" '$2 == b {s += $3} END {print s + 0}' "$W/kinds-plan.txt"; }
chosen() { [ -z "${KB_BOARDS:-}" ] || case ",$KB_BOARDS," in *",$1,"*) true ;; *) false ;; esac; }
kd() { python3 -I "$KM" get "$T" "$1" "$2"; }

board() {   # LB FB: one board, whole; its own log; exits 0 done, 3 stopped
    local LB=$1 FB=$2 O=$W/boards/$1 KIND KADS n lf var def KL c i w total=0 runner rec out last
    mkdir -p "$O/log"
    say() { echo "$(date -u +%FT%TZ) $LB: $*" | tee -a "$O/log/kinds.log"; }
    halt() { say "STOPPED: $*"; stopall "$LB: $*"; exit 3; }
    stopped && { say "halted: another board stopped ($(cat "$W/STOP" "$W"/k-*/STOP 2>/dev/null | head -n 1))"; exit 3; }
    if [ "$(cat "$O/kinds.done" 2>/dev/null)" = "$MC" ]; then say "done earlier at ${MC:0:8}"; exit 0; fi
    (   # one board at a time at the repository's worktree list
        flock 9
        if [ -d "$W/m-$LB" ]; then git -C "$W/m-$LB" checkout -q --detach "$MC"
        else   # a worktree whose directory is gone is still registered: pruned, then added
            git -C "$REPO" worktree add -q --detach "$W/m-$LB" "$MC" 2>/dev/null \
                || { git -C "$REPO" worktree prune && git -C "$REPO" worktree add -q --detach "$W/m-$LB" "$MC"; }
        fi
    ) 9>"$W/.worktrees.lock" || halt "worktree m-$LB"
    (   # the builds under the host lock: one heavy job at a time
        if [ -n "${VL_HOST_LOCK:-}" ]; then exec 8>"$VL_HOST_LOCK"; flock 8; fi
        while read -r KIND KADS; do
            lf=$(kd "$KIND" libs_from); var=${lf%%$'\t'*}; def=${lf#*$'\t'}; def=${def/#\~/$HOME}
            KL=$W/libs-$LB-$KIND; [ -d "$KL" ] || cp -a "${!var:-$def}" "$KL" || exit 1
            while IFS= read -r c; do (cd "$W/m-$LB/kinds/$KIND" && LIBS=$KL bash -c "$c") >> "$O/log/kinds-fetch.log" 2>&1 < /dev/null || exit 1; done < <(kd "$KIND" fetch)
            i=0
            while IFS= read -r c; do
                i=$((i + 1))
                (cd "$W/m-$LB/kinds/$KIND" && LIBS=$KL timeout 7200 bash -c "${c//\{FB\}/$FB}") > "$O/log/kinds-build-$KIND-$i.log" 2>&1 < /dev/null || exit 1
            done < <(kd "$KIND" build)
        done < "$W/host/kinds-differ.txt"
    ) || halt "the builds ($O/log/kinds-*.log)"
    while read -r KIND KADS; do
        KW=$W/k-$KIND; mkdir -p "$KW"; ln -sfn "$W/m-$LB" "$KW/m-$LB"
        while IFS=$'\t' read -r runner rec; do
            stopped && { say "halted: another board stopped"; exit 3; }
            out=$O/log/$KIND-$(basename "$runner" .sh).out
            LIBS=$W/libs-$LB-$KIND bash "$TOOLS/$runner" "$KW" "$LB" "$FB" "$KADS" > "$out" 2>&1 < /dev/null || halt "$runner: exit $? ($out)"
            last=$(tail -n 1 "$out")
            w=$(echo "$last" | sed -n 's/^[a-z0-9_-]* [a-z0-9-]*: done, \([0-9]*\) writes$/\1/p')
            [ -n "$w" ] || halt "$runner: no last line \"... done, N writes\" ($out)"
            total=$((total + w)); say "$KIND: $runner: $w writes"
            MT=$W/m-$LB KB_ADAPTERS=$KADS bash "$TOOLS/kinds/$KIND/$rec" "$KW" "$LB" "$FB" "$O/records-$KIND" > "$O/log/$KIND-records.out" 2>&1 < /dev/null \
                || halt "$KIND records: exit $? ($O/log/$KIND-records.out)"
        done < <(python3 -I "$KM" runners "$T" "$KIND")
    done < "$W/host/kinds-differ.txt"
    n=$(planned "$FB")
    [ "$total" -le "$n" ] || halt "$total writes, above its plan of $n"
    echo "$MC" > "$O/kinds.done"
    say "done: $total writes (planned up to $n)"
    exit 0
}

rm -f "$W/STOP" "$W"/k-*/STOP
FIRST= ; LAST= ; REST=()
for p in $PAIRS; do
    LB=${p%:*} FB=${p#*:}
    chosen "$LB" || continue
    [ "$(planned "$FB")" -gt 0 ] || { echo "$LB: nothing planned"; continue; }
    case $FB in nrf5340) FIRST=$p ;; rp2350) LAST=$p ;; *) REST+=("$p") ;; esac
done
if [ -n "$FIRST" ]; then
    ( board "${FIRST%:*}" "${FIRST#*:}" ) || { echo "stopped: $(cat "$W/STOP" 2>/dev/null | head -n 1)"; exit 3; }
fi
pids=()
for p in "${REST[@]}"; do ( board "${p%:*}" "${p#*:}" ) & pids+=($!); done
bad=0; for pid in "${pids[@]}"; do wait "$pid" || bad=1; done
if [ -n "$LAST" ] && [ $bad = 0 ]; then ( board "${LAST%:*}" "${LAST#*:}" ) || bad=1; fi
[ $bad = 0 ] && ! stopped || { echo "stopped: $(cat "$W/STOP" "$W"/k-*/STOP 2>/dev/null | head -n 1)"; exit 3; }
# a kind's shared records made once (the CRC kind's sizes records: crcsizes.sh over the four cores), in the first board's
# worktree, under the host lock
FB0=$(for p in $FIRST "${REST[@]}" $LAST; do echo "${p%:*}"; break; done)
while read -r KIND KADS; do
    while IFS= read -r c; do
        S=$W/kind-$KIND-shared; rm -rf "${S:?}"; mkdir -p "$S"
        (   if [ -n "${VL_HOST_LOCK:-}" ]; then exec 8>"$VL_HOST_LOCK"; flock 8; fi
            cd "$W/m-$FB0/kinds/$KIND" && LIBS=$W/libs-$FB0-$KIND COMMITS=$W/host/commits.txt KB_ADAPTERS=$KADS MC=$MC timeout 7200 bash -c "${c//\{OUT\}/$S}" ) \
            > "$W/kind-$KIND-shared.log" 2>&1 < /dev/null || fail "the $KIND shared records ($W/kind-$KIND-shared.log)"
        echo "$KIND: shared records made ($(find "$S" -name '*.json' | wc -l) files)"
    done < <(kd "$KIND" shared_build)
done < "$W/host/kinds-differ.txt"
echo "the kinds' boards: done ($(cat "$W"/boards/*/log/kinds.log 2>/dev/null | grep -c ': done: ') boards)"
exit 0
