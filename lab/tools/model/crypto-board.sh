#!/bin/bash
# crypto-board.sh W LABBOARD FWBOARD ADAPTERS: one board's runs of the cryptographic-primitives kind's configurations (its board step for
# update.sh; lab/tools/model/crc-board.sh, this file is that one for this kind). In W/m-LABBOARD, a worktree of the
# measuring commit with the kind's images built there (kinds/crypto/bench/onebuild.sh table FWBOARD), the libraries at the
# tree's pins (LIBS). ADAPTERS: a comma list. Per bundle that holds one of ADAPTERS (kinds/crypto/build/v2/FWBOARD/
# bundle<N>.json): a smoke (--flash, the first of its images, one pass) through cryptorecords.py --check, then the real run
# (its images, passes 1 and 2), which must write nothing; at the end one check over every real run of the board wants
# each configuration whole. Writes are the runner's own count. Step markers (W/boards/LABBOARD/<step>.done, the measuring
# commit) let a restart skip a finished step. Any fault: this board stops and writes W/STOP; a board that finds W/STOP
# stops before its next step. VL_CRYPTO_RUNNER: another runner of run-crypto.py's arguments and output (the template's
# chain: bench/run-standin.py, no board). The last line: "crypto-board LABBOARD: done, N writes". Exit 0 done, 2 stopped.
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
case $FB in
    rp2350)    CWS=30; CTS=5400; CWF=30; CTF=43200 ;;
    stm32g0b1|samd20|stm32g474|stm32h723|nrf5340) CWS=5; CTS=3600; CWF=5; CTF=21600 ;;
    *) stop "unknown board $FB" ;;
esac
B=$WT/kinds/crypto/bench
opt=$O/log/options.json
[ -s "$opt" ] || ( cd "$WT" && timeout 300 python3 -I lab/tools/read-options.py "$FB" "$opt" ) >> "$O/log/run.log" 2>&1 || stop "option registers not read"
log "start: worktree ${MCW:0:9}; $ADS"
BS=$(cd "$B" && python3 -I -c "
import glob, json
ads = set('$ADS'.split(','))
print(' '.join(sorted({str(json.load(open(f))['bundle']) for f in glob.glob('../build/v2/$FB/bundle*.json')
      if ads & {i.get('adapter') for i in json.load(open(f)).get('images', [])}}, key=int)))")
[ -n "$BS" ] || stop "no bundle of $FB holds $ADS"
for b in $BS; do
    sdone "crypto-$b" && { log "crypto $b: done earlier"; continue; }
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
        R=$O/crypto-$b-$PHASE; rm -rf "${R:?}"; mkdir -p "$R"; cp "$opt" "$R/options.json"
        if [ $PHASE = smoke ]; then a=(--flash --only 1 --adapter "${CADS%%,*}"); wt=$CWS; to=$CTS; want=1
        else a=(--passes 2 --adapter "$CADS"); wt=$CWF; to=$((CTF * $(echo ${CADS//,/ } | wc -w))); want=$((2 * n)); fi   # per configuration (tools-v1.21.22)
        ( cd "$B" && timeout -k 60 "$to" python3 -I "${VL_CRYPTO_RUNNER:-run-crypto.py}" "$FB" "$R" --wait "$wt" --bundle "$b" "${a[@]}" ) > "$O/log/crypto-$b-$PHASE.out" 2>&1; rc=$?
        nw=$(writes_of "$O/log/crypto-$b-$PHASE.out"); nr=$(runs_of "$O/log/crypto-$b-$PHASE.out"); nf=$(nofile_of "$O/log/crypto-$b-$PHASE.out")
        log "crypto $b $PHASE: rc $rc, ${nr:-?} runs (want $want), ${nw:-?} writes"
        [ $rc = 0 ] && [ -n "$nw" ] || stop "crypto $b $PHASE: rc $rc or no done line ($O/log/crypto-$b-$PHASE.out)$(sed -n 's/^.*STOPPED: /: /p' "$O/log/crypto-$b-$PHASE.out" | head -n 1 | cut -c1-300)"
        grep -qE 'STOPPED|NO RUN FILE|FAIL' "$O/log/crypto-$b-$PHASE.out" && stop "crypto $b $PHASE: $(grep -m1 -E 'STOPPED|NO RUN FILE|FAIL' "$O/log/crypto-$b-$PHASE.out" | cut -c1-120)"
        [ "$nf" = 0 ] || stop "crypto $b $PHASE: $nf runs without a file"
        [ "$nr" = "$want" ] || stop "crypto $b $PHASE: $nr runs, not $want"
        ( cd "$B" && python3 -I cryptorecords.py --check "$R" ) > "$O/log/crypto-$b-$PHASE-records.out" 2>&1
        ro=$O/log/crypto-$b-$PHASE-records.out
        if [ $PHASE = smoke ]; then
            # a record needs every placement in both passes (cryptorecords.py PLACES, PASSES): the smoke's one run makes
            # none; the tool must read it and find nothing but that it is not whole
            grep -qE ', 0 other problems$' "$ro" && ! grep 'left out:' "$ro" | grep -qvE 'left out: (passes \[1\], a series has \[1, 2\]|placement [0-9]+: passes)' \
                || stop "crypto $b smoke: the records tool found a problem ($ro)"
        else
            # whole records of the configurations whose placements are all in this bundle; one whose placements lie in
            # another bundle of the board too (one segment per bundle) is whole only over every bundle (below)
            grep -qE ', 0 other problems$' "$ro" && ! grep 'left out:' "$ro" | grep -qvE 'left out: placement [0-9]+: passes \[\] of \[1, 2\]' \
                || stop "crypto $b real: records not clean ($ro)"
        fi
        [ $PHASE = real ] && [ "$nw" != 0 ] && stop "crypto $b real: it wrote ($nw)"
    done
    mark "crypto-$b"
done
# every configuration whole over the board's bundles: a record each, nothing left out
NC=$(cd "$B" && python3 -I -c "
import glob, json
ads = set('$ADS'.split(','))
print(len(ads & {i['adapter'] for f in glob.glob('../build/v2/$FB/bundle*.json') for i in json.load(open(f))['images']}))")
( cd "$B" && python3 -I cryptorecords.py --check "$O"/crypto-*-real ) > "$O/log/crypto-records.out" 2>&1
grep -qE "^$NC records.*, 0 configurations left out, 0 other problems$" "$O/log/crypto-records.out" \
    || stop "not $NC whole records over the board's bundles ($O/log/crypto-records.out)"
log "crypto records: $(tail -n 1 "$O/log/crypto-records.out" | cut -c1-100)"
git -C "$WT" rev-parse HEAD > "$O/done"
log "done"
# the last line, for update.sh (kind-boards.sh, tools-v1.21.22): the runners' own writes over this board's run logs
nw=0; for f in "$O"/log/*.out; do x=$(writes_of "$f"); nw=$((nw + ${x:-0})); done
echo "crypto-board $LB: done, $nw writes"
