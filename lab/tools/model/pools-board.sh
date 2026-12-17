#!/bin/bash
# pools-board.sh W LABBOARD FWBOARD ADAPTERS: one board's runs of a pools library's configurations (the pools kind's
# board step, the shape of timers-board.sh; the reviewer, 2026-12-17, with aajll pool-allocator as its first). In
# W/m-LABBOARD, a worktree of the measuring commit with both series built there (kinds/pools/bench/onebuild.sh table
# FWBOARD, kinds/pools-isr/onebuild.sh FWBOARD), the libraries at the tree's pins (LIBS). ADAPTERS: a comma list.
#   the concurrency series, bundle 300 (every ADAPTER that kinds/pools-isr/slots.txt places there): a smoke (the
#     three controls and the interrupts-off reference, --flash: the bundle, with its stub, written if the board does
#     not hold it) checked by smoke-check.sh (its records through isrrecords.py), then the real run of the four and
#     the library's configurations, which must write nothing (the Pico 2: one configuration per run, as the queue's
#     P1 jobs); records to W/boards/LABBOARD/isr-real;
#   the cost series: per bundle that holds one of ADAPTERS (kinds/pools/build/v2/FWBOARD/bundle<N>.json): a smoke
#     (--flash, the first of its images, one pass) through poolrecords.py --check, then the real run (its images,
#     passes 1 and 2), which must write nothing.
# Waits and time limits as the queue's jobs (kinds/pools-isr/enqueue.sh). Writes are the runners' own count. Step
# markers (W/boards/LABBOARD/<step>.done, the measuring commit) let a restart skip a finished step. Any fault: this
# board stops and writes W/STOP; a board that finds W/STOP stops before its next step. Exit 0 done, 2 stopped.
set -u
W=$1 LB=$2 FB=$3 ADS=$4
WT=$W/m-$LB; O=$W/boards/$LB; mkdir -p "$O/log"
log() { echo "$(date -u +%FT%TZ) $LB: $*" | tee -a "$O/log/run.log"; }
stop() { log "STOPPED: $*"; echo "$LB: $*" >> "$W/STOP"; exit 2; }
halted() { [ -e "$W/STOP" ] && { log "halted: another board stopped ($(head -n 1 "$W/STOP"))"; exit 2; }; }
MCW=$(git -C "$WT" rev-parse HEAD)
sdone() { [ "$(cat "$O/$1.done" 2>/dev/null)" = "$MCW" ]; }
mark() { echo "$MCW" > "$O/$1.done"; }
writes_of() { sed -n 's/.*done: [0-9]* runs, [0-9]* without a file, \([0-9]*\) flash writes.*/\1/p' "$1" | tail -n 1; }
runs_of() { sed -n 's/.*done: \([0-9]*\) runs, [0-9]* without a file.*/\1/p' "$1" | tail -n 1; }
nofile_of() { sed -n 's/.*done: [0-9]* runs, \([0-9]*\) without a file.*/\1/p' "$1" | tail -n 1; }
OURS=adapter_ref,adapter_broken_isr_alloc,adapter_broken_isr_free,adapter_ref_primask
case $FB in
    # the Pico 2: about 120 trials a second for a library's configuration (aajll: some 1.95 million trials), so a
    # real run has 6 h, and run-isr.py's own guard (--max-wait) as much
    rp2350)    IW=10; ITS=9000; ITR=21600; CWS=30; CTS=5400; CWF=30; CTF=43200 ;;
    stm32g0b1|samd20|stm32g474|stm32h723|nrf5340) IW=60; ITS=1500; ITR=3000; CWS=5; CTS=3600; CWF=5; CTF=21600 ;;
    *) stop "unknown board $FB" ;;
esac
I=$WT/kinds/pools-isr B=$WT/kinds/pools/bench
IMG=$(sed -n 's/^IMG=//p' "$WT/kinds/pools/run.sh" | head -n 1 | tr -d '"')
opt=$O/log/options.json
[ -s "$opt" ] || ( cd "$WT" && timeout 300 python3 -I lab/tools/read-options.py "$FB" "$opt" ) >> "$O/log/run.log" 2>&1 || stop "option registers not read"
log "start: worktree ${MCW:0:9}; $ADS"
# ---- the concurrency series, bundle 300: the library's configurations there
IADS=$(cd "$I" && for a in ${ADS//,/ }; do awk -v a="$a" -v b="$FB" '$1 == a && $2 == b && $3 == 300 {print a}' slots.txt; done | paste -sd,)
if [ -z "$IADS" ]; then log "isr: none of $ADS in bundle 300 on $FB"
elif sdone isr; then log "isr: done earlier"; else
    halted
    R=$O/isr-smoke; rm -rf "${R:?}"; mkdir -p "$R"; cp "$opt" "$R/options.json"
    ( cd "$I" && timeout -k 60 "$ITS" python3 -I run-isr.py "$FB" "$R" --flash --wait "$IW" --adapter "$OURS" ) > "$O/log/isr-smoke.out" 2>&1; rc=$?
    nw=$(writes_of "$O/log/isr-smoke.out"); nr=$(runs_of "$O/log/isr-smoke.out"); nf=$(nofile_of "$O/log/isr-smoke.out")
    log "isr smoke: rc $rc, ${nr:-?} runs, ${nw:-?} writes"
    [ $rc = 0 ] && [ "$nr" = 4 ] && [ "$nf" = 0 ] || stop "isr smoke: rc $rc, ${nr:-?} runs (4 expected), ${nf:-?} without a file ($O/log/isr-smoke.out)"
    grep -qE 'NOT CAUGHT|STOPPED' "$O/log/isr-smoke.out" && stop "isr smoke: $(grep -m1 -E 'NOT CAUGHT|STOPPED' "$O/log/isr-smoke.out" | cut -c1-120)"
    # smoke-check.sh starts its own container (isrrecords.py in the toolchain image): run on the host
    ( cd "$I" && timeout 900 bash smoke-check.sh "$R" ) > "$O/log/isr-smoke-check.out" 2>&1 \
        || stop "isr smoke check: not as expected ($O/log/isr-smoke-check.out)"
    log "isr smoke records: $(tail -n 1 "$O/log/isr-smoke-check.out" | cut -c1-100)"
    R=$O/isr-real; rm -rf "${R:?}"; mkdir -p "$R"; cp "$opt" "$R/options.json"
    if [ "$FB" = rp2350 ]; then sets=$(echo "$OURS,$IADS" | tr ',' ' '); else sets="$OURS,$IADS"; fi
    tw=0; tr=0
    for s in $sets; do
        halted
        ( cd "$I" && timeout -k 60 "$ITR" python3 -I run-isr.py "$FB" "$R" --wait "$IW" --max-wait "$ITR" --adapter "$s" ) >> "$O/log/isr-real.out" 2>&1; rc=$?
        nw=$(writes_of "$O/log/isr-real.out"); nr=$(runs_of "$O/log/isr-real.out"); nf=$(nofile_of "$O/log/isr-real.out")
        [ $rc = 0 ] && [ -n "$nw" ] && [ "$nf" = 0 ] || stop "isr real ($s): rc $rc, ${nf:-?} without a file ($O/log/isr-real.out)"
        [ "$nw" = 0 ] || stop "isr real ($s): it wrote ($nw)"
        tr=$((tr + nr))
    done
    grep -qE 'NOT CAUGHT|STOPPED' "$O/log/isr-real.out" && stop "isr real: $(grep -m1 -E 'NOT CAUGHT|STOPPED' "$O/log/isr-real.out" | cut -c1-120)"
    log "isr real: $tr runs, 0 writes"
    podman run --rm --network none -v "$WT":/work:Z -v "$R":/run:ro,Z -w /work/kinds/pools-isr "$IMG" \
        python3 -I isrrecords.py --check --images build/v1 /run > "$O/log/isr-real-records.out" 2>&1
    grep -qE '^[1-9][0-9]* records.*, 0 problems' "$O/log/isr-real-records.out" || stop "isr real: records not clean ($O/log/isr-real-records.out)"
    log "isr real records: $(grep -E 'records, ' "$O/log/isr-real-records.out" | tail -n 1)"
    mark isr
fi
# ---- the cost series: the bundles that hold the library's configurations
BS=$(cd "$B" && python3 -I -c "
import glob, json
ads = set('$ADS'.split(','))
print(' '.join(sorted({str(json.load(open(f))['bundle']) for f in glob.glob('../build/v2/$FB/bundle*.json')
      if ads & {i.get('adapter') for i in json.load(open(f)).get('images', [])}}, key=int)))")
[ -n "$BS" ] || stop "cost: no bundle of $FB holds $ADS"
for b in $BS; do
    sdone "cost-$b" && { log "cost $b: done earlier"; continue; }
    CADS=$(cd "$B" && python3 -I -c "
import json
ads = '$ADS'.split(',')
have = {i['adapter'] for i in json.load(open('../build/v2/$FB/bundle$b.json'))['images']}
print(','.join(a for a in ads if a in have))")
    n=$(cd "$B" && python3 -I -c "
import json
ads = set('$CADS'.split(','))
print(sum(1 for i in json.load(open('../build/v2/$FB/bundle$b.json'))['images'] if i['adapter'] in ads))")
    for PHASE in smoke real; do
        halted
        R=$O/cost-$b-$PHASE; rm -rf "${R:?}"; mkdir -p "$R"; cp "$opt" "$R/options.json"
        if [ $PHASE = smoke ]; then a=(--flash --only 1 --adapter "${CADS%%,*}"); wt=$CWS; to=$CTS; want=1
        else a=(--passes 2 --adapter "$CADS"); wt=$CWF; to=$CTF; want=$((2 * n)); fi
        ( cd "$B" && timeout -k 60 "$to" python3 -I run-pools.py "$FB" "$R" --wait "$wt" --bundle "$b" "${a[@]}" ) > "$O/log/cost-$b-$PHASE.out" 2>&1; rc=$?
        nw=$(writes_of "$O/log/cost-$b-$PHASE.out"); nr=$(runs_of "$O/log/cost-$b-$PHASE.out"); nf=$(nofile_of "$O/log/cost-$b-$PHASE.out")
        log "cost $b $PHASE: rc $rc, ${nr:-?} runs (want $want), ${nw:-?} writes"
        [ $rc = 0 ] && [ -n "$nw" ] || stop "cost $b $PHASE: rc $rc or no done line ($O/log/cost-$b-$PHASE.out)"
        grep -qE 'STOPPED|NO RUN FILE|FAIL' "$O/log/cost-$b-$PHASE.out" && stop "cost $b $PHASE: $(grep -m1 -E 'STOPPED|NO RUN FILE|FAIL' "$O/log/cost-$b-$PHASE.out" | cut -c1-120)"
        [ "$nf" = 0 ] || stop "cost $b $PHASE: $nf runs without a file"
        [ "$nr" = "$want" ] || stop "cost $b $PHASE: $nr runs, not $want"
        ( cd "$B" && python3 -I poolrecords.py --check "$R" ) > "$O/log/cost-$b-$PHASE-records.out" 2>&1
        ro=$O/log/cost-$b-$PHASE-records.out
        if [ $PHASE = smoke ]; then
            # a record needs every placement in both passes (poolrecords.py PLACES, PASSES): the smoke's one run makes
            # none; the tool must read it and find nothing but that it is not whole
            grep -qE ', 0 other problems$' "$ro" && ! grep 'left out:' "$ro" | grep -qvE 'left out: (passes \[1\], a series has \[1, 2\]|placement [0-9]+: passes)' \
                || stop "cost $b smoke: the records tool found a problem ($ro)"
        else
            # whole records of the configurations whose placements are all in this bundle; one whose placements lie in
            # another bundle of the board too (the SAM D20: one segment per bundle) is whole only over every bundle (below)
            grep -qE ', 0 other problems$' "$ro" && ! grep 'left out:' "$ro" | grep -qvE 'left out: placement [0-9]+: passes \[\] of \[1, 2\]' \
                || stop "cost $b real: records not clean ($ro)"
        fi
        [ $PHASE = real ] && [ "$nw" != 0 ] && stop "cost $b real: it wrote ($nw)"
    done
    mark "cost-$b"
done
# every configuration of the cost series whole over the board's bundles: a record each, nothing left out
NC=$(cd "$B" && python3 -I -c "
import glob, json
ads = set('$ADS'.split(','))
print(len(ads & {i['adapter'] for f in glob.glob('../build/v2/$FB/bundle*.json') for i in json.load(open(f))['images']}))")
( cd "$B" && python3 -I poolrecords.py --check "$O"/cost-*-real ) > "$O/log/cost-records.out" 2>&1
grep -qE "^$NC records.*, 0 configurations left out, 0 other problems$" "$O/log/cost-records.out" \
    || stop "cost: not $NC whole records over the board's bundles ($O/log/cost-records.out)"
log "cost records: $(tail -n 1 "$O/log/cost-records.out" | cut -c1-100)"
git -C "$WT" rev-parse HEAD > "$O/done"
log "done"
