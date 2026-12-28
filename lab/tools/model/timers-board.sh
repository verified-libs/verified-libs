#!/bin/bash
# timers-board.sh W LABBOARD FWBOARD ADAPTER[,ADAPTER...]: one board's runs of a library's timers configurations (the
# timers kind's board step, the shape of update-board.sh; the reviewer, 2026-12-16, with app_timer as its first; several
# configurations in one call since app_timer v1.0.0's four, 2026-12-19, so that each bundle is written once). In W/m-LABBOARD, a
# worktree of the measuring commit with the kind's images built there (bench/onebuild.sh FWBOARD, bench/costbuild.sh
# table FWBOARD), the libraries at the tree's pins (LIBS):
#   the concurrency series: per bundle that holds one of the ADAPTERs on the board (400, or 401: isr-slots.txt),
#     run-timers.py --from build/b<N>/FWBOARD --adapter <those of the bundle>,<the two controls>: a smoke (--smoke,
#     --flash: the bundle written if the board does not hold it) then the real run, which must write nothing (the
#     Pico 2 at N = 1, --n1, as its series); records to W/boards/LABBOARD/isr-real (one bundle; as before) or
#     W/boards/LABBOARD/isr-<N>-real (the configurations in two bundles: each its own);
#   the cost series: per bundle that holds the ADAPTERs' images (build/c1/FWBOARD/bundle<N>.json): per configuration
#     of the bundle a smoke (run-cost.py --adapter A --flash --smoke, its first placement, one pass,
#     bench/smoke-cost.sh; cost-<N>-smoke, or cost-<N>-<A>-smoke when the bundle holds several), then one real run of
#     the bundle's configurations (--adapter A[,A...], every placement, passes 1 and 2), which must write nothing.
#   The concurrency bundles first, then the cost bundles in order: each bundle is written once.
# Waits and time limits as the queue's jobs (bench/enqueue.sh, bench/enqueue-cost.sh), the concurrency series' times
# the library's configurations in its run. Writes are the runners' own
# count ("done: ... N flash writes"). Step markers (W/boards/LABBOARD/<step>.done, the measuring commit) let a restart
# skip a finished step. Any fault: this board stops and writes W/STOP; a board that finds W/STOP stops before its
# next step. Exit 0 done, 2 stopped.
set -u
W=$1 LB=$2 FB=$3 AD=$4   # AD: one configuration or several, comma-separated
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
# ADS_IN SERIES N: the configurations of AD in bundle N of SERIES (b40[0-9] or c1), comma-separated, in AD's order
ADS_IN() { python3 -I -c "
import glob, json, sys
ads, have = '$AD'.split(','), set()
for f in glob.glob('build/$1/$FB/bundle$2.json'):
    have |= {i.get('adapter') for i in json.load(open(f)).get('images', [])}
print(','.join(a for a in ads if a in have))"; }
# the bundles that hold the configurations on this board (the controls are in each)
IBS=$(python3 -I -c "
import glob, json
ads = set('$AD'.split(','))
print(' '.join(sorted({str(json.load(open(f))['bundle']) for f in glob.glob('build/b40[0-9]/$FB/bundle*.json')
      if ads & {i.get('adapter') for i in json.load(open(f)).get('images', [])}}, key=int)))")
for ib in $IBS; do case "$ib" in 40[0-9]) ;; *) stop "concurrency: bundle '$ib' of $FB is not a concurrency bundle" ;; esac; done
[ -n "$IBS" ] || stop "concurrency: no bundle of $FB holds $AD"
for a in ${AD//,/ }; do [ -n "$(for ib in $IBS; do ADS_IN "b$ib" "$ib"; done | tr ',' '\n' | grep -x "$a")" ] || stop "concurrency: $a is in no bundle of $FB"; done
# every smoke's output through the kind's records tool before the real run (the reviewer, 2026-12-16: a smoke runs
# every step shrunk, the records step too); a smoke that yields no record stops here
isr_records_check() {   # RUNDIR LOG: bench/records.py --check in the toolchain image (the coverage needs its objdump)
    podman run --rm --network none -v "$WT":/work:Z -v "$1":/run:ro,Z -w /work/kinds/timers "$IMG" \
        python3 -I bench/records.py --check --images "build/b$IB" /run > "$2" 2>&1
    grep -qE '^[1-9][0-9]* records, 0 problems' "$2" || return 1
    local a; for a in ${3//,/ }; do grep -q "$a" "$2" || return 1; done
}
opt=$O/log/options.json
[ -s "$opt" ] || ( cd "$WT" && timeout 300 python3 -I lab/tools/read-options.py "$FB" "$opt" ) >> "$O/log/run.log" 2>&1 || stop "option registers not read"
log "start: worktree ${MCW:0:9}; $AD"
# ---- the concurrency series: each bundle that holds the configurations (one name per bundle when there are two)
set -- $IBS; NIB=$#
for IB in $IBS; do
IA=$(ADS_IN "b$IB" "$IB"); ISRAD=$IA,adapter_ref,adapter_broken_unmask
# the time limits are per configuration: times the library's configurations in this run (the Pico 2's smoke runs
# N = 1 as its series, about as long as the real run: app_timer v1.0.0's four needed more than ITS; the reviewer,
# 2026-12-19)
set -- ${IA//,/ }; NIA=$#
if [ "$NIB" = 1 ]; then S=isr; else S=isr-$IB; fi
if sdone "$S"; then log "$S: done earlier"; else
    for PHASE in smoke real; do
        halted
        R=$O/$S-$PHASE; rm -rf "${R:?}"; mkdir -p "$R"; cp "$opt" "$R/options.json"
        # --boot: the runner writes the shared boot stub only where the board's is not the bundle's (its zero-write
        # verify first): a change of kind on a board costs one stub write (the reviewer, 2026-12-16)
        if [ $PHASE = smoke ]; then a=(--flash --boot --smoke); to=$((ITS * NIA)); else a=($NX); to=$((ITR * NIA)); fi
        timeout -k 60 "$to" python3 -I bench/run-timers.py "$FB" "$R" --from "build/b$IB/$FB" --wait "$IW" --adapter "$ISRAD" "${a[@]}" > "$O/log/$S-$PHASE.out" 2>&1; rc=$?
        nw=$(writes_of "$O/log/$S-$PHASE.out"); nf=$(nofile_of "$O/log/$S-$PHASE.out")
        [ $PHASE = smoke ] && log "boot stub: $(grep -c 'boot stub: FLASH WRITE' "$O/log/$S-$PHASE.out")"
        log "$S $PHASE: rc $rc, ${nw:-?} writes, ${nf:-?} without a file ($(grep -m1 -E 'done:' "$O/log/$S-$PHASE.out" | cut -c1-80))"
        [ $rc = 0 ] && [ -n "$nw" ] || stop "$S $PHASE: rc $rc or no done line ($O/log/$S-$PHASE.out)"
        bad "$O/log/$S-$PHASE.out" && stop "$S $PHASE: $(grep -m1 -E 'STOPPED|NOT AS EXPECTED|NOT CAUGHT|stopped at|FAIL|NO RUN FILE' "$O/log/$S-$PHASE.out" | cut -c1-120)"
        [ "$nf" = 0 ] || stop "$S $PHASE: $nf runs without a file"
        [ $PHASE = real ] && [ "$nw" != 0 ] && stop "$S real: it wrote ($nw)"
        if [ $PHASE = smoke ]; then isr_records_check "$R" "$O/log/$S-smoke-records.out" "$IA" || stop "$S smoke: no record from it ($O/log/$S-smoke-records.out)"
            log "$S smoke records: $(grep -E 'records, ' "$O/log/$S-smoke-records.out" | tail -n 1)"; fi
    done
    mark "$S"
fi
done
# ---- the cost series: the bundles that hold the configurations, in order
BS=$(python3 -I -c "
import glob, json, sys
ads = set('$AD'.split(','))
print(' '.join(sorted({str(json.load(open(f))['bundle']) for f in glob.glob('build/c1/$FB/bundle*.json')
      if ads & {i.get('adapter') for i in json.load(open(f)).get('images', [])}}, key=int)))")
[ -n "$BS" ] || stop "cost: no bundle of $FB holds $AD"
for b in $BS; do
    sdone "cost-$b" && { log "cost $b: done earlier"; continue; }
    BA=$(ADS_IN c1 "$b"); set -- ${BA//,/ }; NBA=$#
    # the real run takes the bundle's images of these configurations; each configuration's smoke its first placement
    n=$(python3 -I -c "import json; a = set('$BA'.split(',')); print(sum(1 for i in json.load(open('build/c1/$FB/bundle$b.json'))['images'] if i['adapter'] in a))")
    for PHASE in smoke real; do
        if [ $PHASE = smoke ]; then RUNS=${BA//,/ }; else RUNS=$BA; fi
        for A in $RUNS; do
            halted
            if [ $PHASE = real ]; then C=cost-$b-real; elif [ "$NBA" = 1 ]; then C=cost-$b-smoke; else C=cost-$b-$A-smoke; fi
            R=$O/$C; rm -rf "${R:?}"; mkdir -p "$R"; cp "$opt" "$R/options.json"
            if [ $PHASE = smoke ]; then
                p0=$(python3 -I -c "import json; print(min(i['place'] for i in json.load(open('build/c1/$FB/bundle$b.json'))['images'] if i['adapter'] == '$A'))")
                a=(--flash --smoke --place "$p0"); wt=$CWS; to=$CTS; want=1
            else a=(--passes 2); wt=$CWF; to=$((CTF * NBA)); want=$((2 * n)); fi   # the limit per configuration (tools-v1.21.22)
            timeout -k 60 "$to" python3 -I bench/run-cost.py "$FB" "$R" --wait "$wt" --bundle "$b" --adapter "$A" "${a[@]}" > "$O/log/$C.out" 2>&1; rc=$?
            nw=$(writes_of "$O/log/$C.out"); nf=$(nofile_of "$O/log/$C.out")
            nr=$(sed -n 's/.*done: \([0-9]*\) runs,.*/\1/p' "$O/log/$C.out" | tail -n 1)
            log "$C ($A): rc $rc, ${nr:-?} runs (want $want), ${nw:-?} writes"
            [ $rc = 0 ] && [ -n "$nw" ] || stop "$C: rc $rc or no done line ($O/log/$C.out)"
            grep -qE 'STOPPED|NO RUN FILE|FAIL' "$O/log/$C.out" && stop "$C: $(grep -m1 -E 'STOPPED|NO RUN FILE|FAIL' "$O/log/$C.out" | cut -c1-120)"
            [ "$nf" = 0 ] || stop "$C: $nf runs without a file"
            [ "$nr" = "$want" ] || stop "$C: $nr runs, not $want"
            if [ $PHASE = smoke ]; then
                bash bench/smoke-cost.sh "$R" 1 > "$O/log/$C-check.out" 2>&1 || stop "$C check ($O/log/$C-check.out)"
                [ -d "$O/sizes" ] || python3 -I bench/costrecords.py sizes --out "$O/sizes" "build/c1/$FB" > "$O/log/sizes.out" 2>&1 || stop "cost sizes record"
                python3 -I bench/costrecords.py --check --smoke --sizes "$O/sizes" "$R" > "$O/log/$C-records.out" 2>&1
                grep -qE '^[1-9][0-9]* records .* 0 configurations left out, 0 other problems' "$O/log/$C-records.out" \
                    || stop "$C: no record from it ($O/log/$C-records.out)"
                grep -q 'smoke check: as expected' "$O/log/$C-check.out" || stop "$C check: not as expected"
            else
                [ "$nw" = 0 ] || stop "cost $b real: it wrote ($nw)"
            fi
        done
    done
    mark "cost-$b"
done
git -C "$WT" rev-parse HEAD > "$O/done"
log "done"
# the last line, for update.sh (kind-boards.sh, tools-v1.21.22): the runners' own writes over this board's run logs
nw=0; for f in "$O"/log/*.out; do x=$(writes_of "$f"); nw=$((nw + ${x:-0})); done
echo "timers-board $LB: done, $nw writes"
