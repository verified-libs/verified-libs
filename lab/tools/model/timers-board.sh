#!/bin/bash
# timers-board.sh W LABBOARD FWBOARD ADAPTER: one board's runs of one timers configuration (the timers kind's board
# step, the shape of update-board.sh; the reviewer, 2026-12-16, with app_timer as its first). In W/m-LABBOARD, a
# worktree of the measuring commit with the kind's images built there (bench/onebuild.sh FWBOARD, bench/costbuild.sh
# table FWBOARD), the libraries at the tree's pins (LIBS):
#   the concurrency series: the bundle that holds ADAPTER on the board (400, or 401: isr-slots.txt), run-timers.py
#     --from build/b<N>/FWBOARD --adapter ADAPTER: a smoke (--smoke, --flash: the bundle written
#     if the board does not hold it) then the real run, which must write nothing (the Pico 2 at N = 1, --n1, as its
#     series); records to W/boards/LABBOARD/isr-real;
#   the cost series: per bundle that holds ADAPTER's images (build/c1/FWBOARD/bundle<N>.json), run-cost.py
#     --adapter ADAPTER: a smoke (--flash, --smoke, its first placement, one pass, bench/smoke-cost.sh) then the
#     real run (every placement, passes 1 and 2), which must write nothing.
# Waits and time limits as the queue's jobs (bench/enqueue.sh, bench/enqueue-cost.sh). Writes are the runners' own
# count ("done: ... N flash writes"). Step markers (W/boards/LABBOARD/<step>.done, the measuring commit) let a restart
# skip a finished step. Any fault: this board stops and writes W/STOP; a board that finds W/STOP stops before its
# next step. Exit 0 done, 2 stopped.
set -u
W=$1 LB=$2 FB=$3 AD=$4
WT=$W/m-$LB; O=$W/boards/$LB; mkdir -p "$O/log"
log() { echo "$(date -u +%FT%TZ) $LB: $*" | tee -a "$O/log/run.log"; }
stop() { log "STOPPED: $*"; echo "$LB: $*" >> "$W/STOP"; exit 2; }
halted() { [ -e "$W/STOP" ] && { log "halted: another board stopped ($(head -n 1 "$W/STOP"))"; exit 2; }; }
MCW=$(git -C "$WT" rev-parse HEAD)
sdone() { [ "$(cat "$O/$1.done" 2>/dev/null)" = "$MCW" ]; }
mark() { echo "$MCW" > "$O/$1.done"; }
# done: N runs, F without a file, K flash writes (both runners' last line)
writes_of() { sed -n 's/.*done: [0-9]* runs, [0-9]* without a file, \([0-9]*\) flash writes.*/\1/p' "$1" | tail -n 1; }
nofile_of() { sed -n 's/.*done: [0-9]* runs, \([0-9]*\) without a file.*/\1/p' "$1" | tail -n 1; }
bad() { grep -qE 'STOPPED|NOT AS EXPECTED|NOT CAUGHT|stopped at|\(within\): FAIL|\(ours\): FAIL|NO RUN FILE' "$1"; }
case $FB in
    rp2350)    IW=60; ITS=5000; ITR=19800; NX=--n1; CWS=30; CTS=5400; CWF=60; CTF=86400 ;;
    stm32g0b1) IW=10; ITS=1500; ITR=59400; NX=;     CWS=20; CTS=3600; CWF=40; CTF=43200 ;;
    samd20)    IW=10; ITS=1500; ITR=88200; NX=;     CWS=20; CTS=3600; CWF=60; CTF=43200 ;;
    stm32h723) IW=10; ITS=1500; ITR=9000;  NX=;     CWS=10; CTS=1800; CWF=20; CTF=21600 ;;
    stm32g474) IW=10; ITS=1500; ITR=16200; NX=;     CWS=10; CTS=1800; CWF=20; CTF=21600 ;;
    nrf5340)   IW=10; ITS=1500; ITR=30600; NX=;     CWS=10; CTS=1800; CWF=20; CTF=21600 ;;
    *) stop "unknown board $FB" ;;
esac
cd "$WT/kinds/timers" || exit 2
IMG=$(sed -n 's/^IMG=//p' run.sh | head -n 1 | tr -d '"')
# the concurrency series runs the configuration with the two controls: a board's records need them caught in the same
# run (bench/records.py; the reviewer, 2026-12-16: app_timer's first runs had none)
ISRAD=$AD,adapter_ref,adapter_broken_unmask
# the bundle that holds the configuration on this board (one only: the controls are in each)
IB=$(python3 -I -c "
import glob, json
print(' '.join(sorted(str(json.load(open(f))['bundle']) for f in glob.glob('build/b40[0-9]/$FB/bundle*.json')
      if any(i.get('adapter') == '$AD' for i in json.load(open(f)).get('images', [])))))")
case "$IB" in 40[0-9]) ;; *) stop "concurrency: $AD is in bundle(s) '$IB' on $FB, not in one" ;; esac
# every smoke's output through the kind's records tool before the real run (the reviewer, 2026-12-16: a smoke runs
# every step shrunk, the records step too); a smoke that yields no record stops here
isr_records_check() {   # RUNDIR LOG: bench/records.py --check in the toolchain image (the coverage needs its objdump)
    podman run --rm --network none -v "$WT":/work:Z -v "$1":/run:ro,Z -w /work/kinds/timers "$IMG" \
        python3 -I bench/records.py --check --images "build/b$IB" /run > "$2" 2>&1
    grep -qE '^[1-9][0-9]* records, 0 problems' "$2" && grep -q "$AD" "$2"
}
opt=$O/log/options.json
[ -s "$opt" ] || ( cd "$WT" && timeout 300 python3 -I lab/tools/read-options.py "$FB" "$opt" ) >> "$O/log/run.log" 2>&1 || stop "option registers not read"
log "start: worktree ${MCW:0:9}; $AD"
# ---- the concurrency series, bundle 400
if sdone isr; then log "isr: done earlier"; else
    for PHASE in smoke real; do
        halted
        R=$O/isr-$PHASE; rm -rf "${R:?}"; mkdir -p "$R"; cp "$opt" "$R/options.json"
        # --boot: the runner writes the shared boot stub only where the board's is not the bundle's (its zero-write
        # verify first): a change of kind on a board costs one stub write (the reviewer, 2026-12-16)
        if [ $PHASE = smoke ]; then a=(--flash --boot --smoke); to=$ITS; else a=($NX); to=$ITR; fi
        timeout -k 60 "$to" python3 -I bench/run-timers.py "$FB" "$R" --from "build/b$IB/$FB" --wait "$IW" --adapter "$ISRAD" "${a[@]}" > "$O/log/isr-$PHASE.out" 2>&1; rc=$?
        nw=$(writes_of "$O/log/isr-$PHASE.out"); nf=$(nofile_of "$O/log/isr-$PHASE.out")
        [ $PHASE = smoke ] && log "boot stub: $(grep -c 'boot stub: FLASH WRITE' "$O/log/isr-$PHASE.out")"
        log "isr $PHASE: rc $rc, ${nw:-?} writes, ${nf:-?} without a file ($(grep -m1 -E 'done:' "$O/log/isr-$PHASE.out" | cut -c1-80))"
        [ $rc = 0 ] && [ -n "$nw" ] || stop "isr $PHASE: rc $rc or no done line ($O/log/isr-$PHASE.out)"
        bad "$O/log/isr-$PHASE.out" && stop "isr $PHASE: $(grep -m1 -E 'STOPPED|NOT AS EXPECTED|NOT CAUGHT|stopped at|FAIL|NO RUN FILE' "$O/log/isr-$PHASE.out" | cut -c1-120)"
        [ "$nf" = 0 ] || stop "isr $PHASE: $nf runs without a file"
        [ $PHASE = real ] && [ "$nw" != 0 ] && stop "isr real: it wrote ($nw)"
        if [ $PHASE = smoke ]; then isr_records_check "$R" "$O/log/isr-smoke-records.out" || stop "isr smoke: no record from it ($O/log/isr-smoke-records.out)"
            log "isr smoke records: $(grep -E 'records, ' "$O/log/isr-smoke-records.out" | tail -n 1)"; fi
    done
    mark isr
fi
# ---- the cost series: the bundles that hold the configuration
BS=$(python3 -I -c "
import glob, json, sys
print(' '.join(sorted({str(json.load(open(f))['bundle']) for f in glob.glob('build/c1/$FB/bundle*.json')
      if any(i.get('adapter') == '$AD' for i in json.load(open(f)).get('images', []))}, key=int)))")
[ -n "$BS" ] || stop "cost: no bundle of $FB holds $AD"
for b in $BS; do
    sdone "cost-$b" && { log "cost $b: done earlier"; continue; }
    p0=$(python3 -I -c "import json; print(min(i['place'] for i in json.load(open('build/c1/$FB/bundle$b.json'))['images'] if i['adapter'] == '$AD'))")
    n=$(python3 -I -c "import json; print(sum(1 for i in json.load(open('build/c1/$FB/bundle$b.json'))['images'] if i['adapter'] == '$AD'))")
    for PHASE in smoke real; do
        halted
        R=$O/cost-$b-$PHASE; rm -rf "${R:?}"; mkdir -p "$R"; cp "$opt" "$R/options.json"
        if [ $PHASE = smoke ]; then a=(--flash --smoke --place "$p0"); wt=$CWS; to=$CTS; want=1
        else a=(--passes 2); wt=$CWF; to=$CTF; want=$((2 * n)); fi
        timeout -k 60 "$to" python3 -I bench/run-cost.py "$FB" "$R" --wait "$wt" --bundle "$b" --adapter "$AD" "${a[@]}" > "$O/log/cost-$b-$PHASE.out" 2>&1; rc=$?
        nw=$(writes_of "$O/log/cost-$b-$PHASE.out"); nf=$(nofile_of "$O/log/cost-$b-$PHASE.out")
        nr=$(sed -n 's/.*done: \([0-9]*\) runs,.*/\1/p' "$O/log/cost-$b-$PHASE.out" | tail -n 1)
        log "cost $b $PHASE: rc $rc, ${nr:-?} runs (want $want), ${nw:-?} writes"
        [ $rc = 0 ] && [ -n "$nw" ] || stop "cost $b $PHASE: rc $rc or no done line ($O/log/cost-$b-$PHASE.out)"
        grep -qE 'STOPPED|NO RUN FILE|FAIL' "$O/log/cost-$b-$PHASE.out" && stop "cost $b $PHASE: $(grep -m1 -E 'STOPPED|NO RUN FILE|FAIL' "$O/log/cost-$b-$PHASE.out" | cut -c1-120)"
        [ "$nf" = 0 ] || stop "cost $b $PHASE: $nf runs without a file"
        [ "$nr" = "$want" ] || stop "cost $b $PHASE: $nr runs, not $want"
        if [ $PHASE = smoke ]; then
            bash bench/smoke-cost.sh "$R" 1 > "$O/log/cost-$b-smoke-check.out" 2>&1 || stop "cost $b smoke check ($O/log/cost-$b-smoke-check.out)"
            [ -d "$O/sizes" ] || python3 -I bench/costrecords.py sizes --out "$O/sizes" "build/c1/$FB" > "$O/log/sizes.out" 2>&1 || stop "cost sizes record"
            python3 -I bench/costrecords.py --check --smoke --sizes "$O/sizes" "$R" > "$O/log/cost-$b-smoke-records.out" 2>&1
            grep -qE '^[1-9][0-9]* records .* 0 configurations left out, 0 other problems' "$O/log/cost-$b-smoke-records.out" \
                || stop "cost $b smoke: no record from it ($O/log/cost-$b-smoke-records.out)"
            grep -q 'smoke check: as expected' "$O/log/cost-$b-smoke-check.out" || stop "cost $b smoke check: not as expected"
        else
            [ "$nw" = 0 ] || stop "cost $b real: it wrote ($nw)"
        fi
    done
    mark "cost-$b"
done
git -C "$WT" rev-parse HEAD > "$O/done"
log "done"
