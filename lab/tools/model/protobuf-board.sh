#!/bin/bash
# protobuf-board.sh W LABBOARD FWBOARD ADAPTERS: one board's runs of a protobuf library's configurations (the protobuf
# kind's board step for update.sh, the shape of crc-board.sh; tools-v1.21.22; UNPROVEN on boards until the first real
# protobuf update, one board first: RUNBOOK 4.1). In W/m-LABBOARD, a worktree of the measuring commit with the protobuf
# images built there (kinds/protobuf/bench/pbbuild.sh table FWBOARD), the libraries at the tree's pins (LIBS).
# ADAPTERS: a comma list. Per bundle that holds one of ADAPTERS (kinds/protobuf/build/p1/FWBOARD/bundle<N>.json), as the
# queue's jobs ran them (bench/enqueue-pb.sh): a smoke of the library's images there (run-pb.py --smoke --flash: the
# bundle written if the board does not hold it), checked by bench/smoke-pb.sh; then the real run (--passes 2), which
# must write nothing, checked by smoke-pb.sh ... series; the runs in W/boards/LABBOARD/pb-<N>-smoke and pb-<N>-real.
# Time limits per configuration, times the library's configurations in the run (tools-v1.21.17's rule). Writes are the
# runner's own count. Step markers (W/boards/LABBOARD/<step>.done, the measuring commit) let a restart skip a finished
# step. Any fault: this board stops and writes W/STOP; a board that finds W/STOP stops before its next step. The last
# line: "protobuf-board LABBOARD: done, N writes". Exit 0 done, 2 stopped.
set -u
[ $# = 4 ] || { sed -n '2,13p' "$0" >&2; exit 2; }
W=$1 LB=$2 FB=$3 ADS=$4
WT=$W/m-$LB; O=$W/boards/$LB; mkdir -p "$O/log"
log() { echo "$(date -u +%FT%TZ) $LB: $*" | tee -a "$O/log/run.log"; }
stop() { log "STOPPED: $*"; echo "$LB: $*" >> "$W/STOP"; exit 2; }
halted() { [ -e "$W/STOP" ] && { log "halted: another board stopped ($(head -n 1 "$W/STOP"))"; exit 2; }; }
MCW=$(git -C "$WT" rev-parse HEAD) || stop "no worktree $WT"
sdone() { [ "$(cat "$O/$1.done" 2>/dev/null)" = "$MCW" ]; }
mark() { echo "$MCW" > "$O/$1.done"; }
writes_of() { sed -n 's/.*done: [0-9]* runs, [0-9]* without a file, \([0-9]*\) flash writes.*/\1/p' "$1" | tail -n 1; }
runs_of() { sed -n 's/.*done: \([0-9]*\) runs, [0-9]* without a file.*/\1/p' "$1" | tail -n 1; }
nofile_of() { sed -n 's/.*done: [0-9]* runs, \([0-9]*\) without a file.*/\1/p' "$1" | tail -n 1; }
# waits and limits per configuration (bench/enqueue-pb.sh's board_of: smoke wait, real wait, smoke and real limits)
case $FB in
    stm32g474|stm32h723|nrf5340) WS=10; WF=20; TS=3600; TF=21600 ;;
    stm32g0b1) WS=20; WF=40; TS=3600; TF=43200 ;;
    samd20)    WS=20; WF=60; TS=3600; TF=43200 ;;
    rp2350)    WS=30; WF=60; TS=5400; TF=86400 ;;
    *) stop "unknown board $FB" ;;
esac
K=$WT/kinds/protobuf
opt=$O/log/options.json
[ -s "$opt" ] || ( cd "$WT" && timeout 300 python3 -I lab/tools/read-options.py "$FB" "$opt" ) >> "$O/log/run.log" 2>&1 || stop "option registers not read"
log "start: worktree ${MCW:0:9}; $ADS"
BS=$(cd "$K" && python3 -I -c "
import glob, json
ads = set('$ADS'.split(','))
print(' '.join(sorted({str(json.load(open(f))['bundle']) for f in glob.glob('build/p1/$FB/bundle*.json')
      if ads & {i.get('adapter') for i in json.load(open(f)).get('images', [])}}, key=int)))")
[ -n "$BS" ] || stop "no bundle of $FB holds $ADS"
total=0
for b in $BS; do
    if sdone "pb-$b"; then log "pb $b: done earlier"; continue; fi
    read -r CADS NC n < <(cd "$K" && python3 -I -c "
import json
ads = '$ADS'.split(',')
ims = json.load(open('build/p1/$FB/bundle$b.json'))['images']
have = [a for a in ads if a in {i['adapter'] for i in ims}]
print(','.join(have), len(have), sum(1 for i in ims if i['adapter'] in have))")
    for PHASE in smoke real; do
        halted
        R=$O/pb-$b-$PHASE; rm -rf "${R:?}"; mkdir -p "$R"; cp "$opt" "$R/options.json"
        if [ $PHASE = smoke ]; then a=(--smoke --flash --wait "$WS"); to=$((TS * NC)); want=$n; chk=()
        else a=(--passes 2 --wait "$WF"); to=$((TF * NC)); want=$((2 * n)); chk=(series); fi
        ( cd "$K" && timeout -k 60 "$to" python3 -I bench/run-pb.py "$FB" "$R" --bundle "$b" --adapter "$CADS" "${a[@]}" ) > "$O/log/pb-$b-$PHASE.out" 2>&1; rc=$?
        nw=$(writes_of "$O/log/pb-$b-$PHASE.out"); nr=$(runs_of "$O/log/pb-$b-$PHASE.out"); nf=$(nofile_of "$O/log/pb-$b-$PHASE.out")
        log "pb $b $PHASE: rc $rc, ${nr:-?} runs (want $want), ${nw:-?} writes"
        [ $rc = 0 ] && [ -n "$nw" ] || stop "pb $b $PHASE: rc $rc or no done line ($O/log/pb-$b-$PHASE.out)"
        grep -qE 'STOPPED|NO RUN FILE|FAIL' "$O/log/pb-$b-$PHASE.out" && stop "pb $b $PHASE: $(grep -m1 -E 'STOPPED|NO RUN FILE|FAIL' "$O/log/pb-$b-$PHASE.out" | cut -c1-120)"
        [ "$nf" = 0 ] || stop "pb $b $PHASE: $nf runs without a file"
        [ "$nr" = "$want" ] || stop "pb $b $PHASE: $nr runs, not $want"
        ( cd "$K" && bash bench/smoke-pb.sh "$R" "$want" "${chk[@]}" ) > "$O/log/pb-$b-$PHASE-check.out" 2>&1 \
            || stop "pb $b $PHASE: its check failed ($O/log/pb-$b-$PHASE-check.out)"
        [ $PHASE = real ] && [ "$nw" != 0 ] && stop "pb $b real: it wrote ($nw)"
        total=$((total + nw))
    done
    mark "pb-$b"
done
git -C "$WT" rev-parse HEAD > "$O/done"
log "done"
echo "protobuf-board $LB: done, $total writes"
