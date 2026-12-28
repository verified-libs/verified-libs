#!/bin/bash
# update-board.sh W LABBOARD FWBOARD ADAPTERS CONFIGS CODES MPCONFIGS MPCODES: one board's runs of an update (update.sh, stage boards;
# made from the hand scripts of diffstorm cb 1.5, 2026-12-15). In its own worktree of the measuring commit (W/m-LABBOARD,
# decision rule 8) and build directories:
#   bench v2 (ADAPTERS, comma list; empty: none): the bundles that hold them (W/host/bundles.txt); the Pico 2's bundle
#     written in parts first (lab/tools/pico2-write.py); a smoke (every placement, --passes 1, --flash: its write is the run's; through onerecords.py --check),
#     then --passes 2, which must write nothing; onerecords.py;
#   ISR stress (CONFIGS, comma list; CODES, the code locations of the records it replaces, decision rule 3): one
#     campaign over all of them, as the replaced campaign ran: a shrunk smoke over every entry of the order
#     (TRANSFERS_OVERRIDE=2000, SWEEP_REPS_OVERRIDE=2), which writes the bundles the board does not hold, then the
#     real campaign, which must build and write nothing; records to W/boards/LABBOARD/isr/all-real/lib_<lib>.
#   MP stress (MPCONFIGS, comma list; MPCODES, code:runs pairs from the records it replaces): firmware/rb-mp-stress's
#     campaign.sh per code location (CODE_ONLY), MAX_RUNS the runs the replaced campaign had there: a shrunk smoke
#     (TRANSFERS_OVERRIDE=20000) over them, then the real campaign, which must build and write nothing.
# "-" stands for an empty field. Any fault: this board stops and writes W/STOP; a board that finds W/STOP stops before its next step.
# Exit 0 done, 2 stopped.
set -u
W=$1 LB=$2 FB=$3 ADS=$4 CFGS=$5 CODES=$6 MPCFGS=${7:--} MPCODES=${8:--}
[ "$CODES" = - ] && CODES=; [ "$MPCFGS" = - ] && MPCFGS=; [ "$MPCODES" = - ] && MPCODES=
WT=$W/m-$LB; O=$W/boards/$LB; mkdir -p "$O/log"
log() { echo "$(date -u +%FT%TZ) $LB: $*" | tee -a "$O/log/run.log"; }
stop() { log "STOPPED: $*"; echo "$LB: $*" >> "$W/STOP"; exit 2; }
halted() { [ -e "$W/STOP" ] && { log "halted: another board stopped ($(head -n 1 "$W/STOP"))"; exit 2; }; }
# step markers inside a board: a step done at this measuring commit is not run again (lost on 2026-12-16 by 92a2f6d3; the
# calls stood, so every step ran and a restart began again)
MCW=$(git -C "$WT" rev-parse HEAD) || stop "no measuring commit in $WT"
sdone() { [ "$(cat "$O/$1.done" 2>/dev/null)" = "$MCW" ]; }
mark() { echo "$MCW" > "$O/$1.done"; }
ME=$(timeout 300 python3 -I "$WT/lab/tools/lib-mirror.py" env "${VL_LIB_MIRROR:-$HOME/vl-scratch/lib-mirror}") || stop "lib-mirror env"; eval "$ME"   # an eval of a failed $(...) would pass
log "start: worktree $(git -C "$WT" rev-parse --short HEAD); bench ${ADS:-none}; stress ${CFGS:-none} at ${CODES:-none}"
if [ -n "$ADS" ] && sdone bench; then
    log "bench: done earlier at ${MCW:0:8}"
elif [ -n "$ADS" ]; then
    n=$(awk -v b="$FB" '$1 == b {print $2}' "$W/host/bundles-run.txt")   # the bundles of the adapters not carried (update.sh)
    [ -n "$n" ] || stop "no bench bundle for $FB"
    mkdir -p "$WT/firmware/nrf5340-rb-bench/build/v2"
    [ -d "$WT/firmware/nrf5340-rb-bench/build/v2/$FB" ] || cp -a "$W/host/m/tree/firmware/nrf5340-rb-bench/build/v2/$FB" "$WT/firmware/nrf5340-rb-bench/build/v2/" 2>/dev/null
    cd "$WT/firmware/nrf5340-rb-bench" || exit 2
    # One board holds one bench bundle at a time (the reviewer, 2026-12-16): smoke then real per bundle, the bundle the
    # board holds first. Which one it holds: run-one.py without --flash compares each (probe-rs verify, zero-write) and
    # stops on one it does not hold. Bench writes are counted from run-one.py's own lines (it keeps no flash state file).
    # pico2-write.py reads ../boards.conf beside itself (lab/tools/ -> lab/boards.conf): its own lab/ directory, with the
    # measuring tree's boards.conf
    P2=$O/lab/tools/pico2-write.py
    [ "$FB" = rp2350 ] && { mkdir -p "$O/lab/tools" && cp "$WT/lab/boards.conf" "$O/lab/boards.conf" \
        && git -C "${VL_REPO:-$HOME/vl-dev/newmodel}" show refs/heads/lab:lab/tools/pico2-write.py > "$P2" || stop "no lab/tools/pico2-write.py or lab/boards.conf"; }
    # a bundle done at this measuring commit (bench-<b>) is not run again; only the others' directories are emptied
    held=; rest=; dirs=(); todo=
    for b in ${n//,/ }; do
        if sdone "bench-$b"; then dirs+=("$O/rb-$b"); log "bench bundle $b: done earlier at ${MCW:0:8}"
        else todo="$todo $b"; rm -rf "${O:?}/rb-$b" "${O:?}/rb-smoke-$b" "${O:?}/rb-held-$b"; fi
    done
    for b in $todo; do
        halted
        if timeout 900 python3 -I run-one.py "$FB" "$O/rb-held-$b" --bundle "$b" --adapter "$ADS" --passes 1 --only 1 > "$O/log/rb-held-$b.out" 2>&1; then held="$held $b"
        elif grep -q 'is not on the board' "$O/log/rb-held-$b.out"; then rest="$rest $b"
        else stop "bench: the board check of bundle $b failed ($O/log/rb-held-$b.out)"; fi
    done
    [ -n "$todo" ] && log "bench: the board holds bundle(s) ${held:- none}; to write:${rest:- none}"
    bw=0
    for b in $held $rest; do
        halted
        FLASH=--flash
        if [ "$FB" = rp2350 ]; then
            FLASH=
            case " $rest " in *" $b "*)
                (cd "$WT" && timeout 1500 python3 -I "$P2" "firmware/nrf5340-rb-bench/build/v2/rp2350/bundle$b.elf") >> "$O/log/write-bench.log" 2>&1 \
                    || stop "the Pico 2's bench write in parts failed (bundle $b)"
                bw=$((bw + 1)) ;;
            esac
        fi
        # every placement in one pass, so that the smoke goes through onerecords.py as the real run does (the reviewer,
        # 2026-12-17: a smoke runs every step shrunk, the records step too)
        timeout 3600 python3 -I run-one.py "$FB" "$O/rb-smoke-$b" --bundle "$b" $FLASH --adapter "$ADS" --passes 1 > "$O/log/rb-smoke-$b.out" 2>&1 || stop "bench smoke, bundle $b (rc $?)"
        grep -qE 'errors [1-9]' "$O/log/rb-smoke-$b.out" && stop "bench smoke, bundle $b: errors"
        bw=$((bw + $(grep -c 'FLASH WRITE [0-9]' "$O/log/rb-smoke-$b.out")))
        python3 -I onerecords.py --check "$O/rb-smoke-$b" > "$O/log/rb-smoke-$b-records.out" 2>&1
        # whole records of the configurations whose placements are all in this bundle; one whose placements lie in another
        # bundle of the board too is whole only over every bundle (the records step below wants each whole), as crypto-board.sh
        grep -qE 'done: [1-9][0-9]* runs, 0 without a file' "$O/log/rb-smoke-$b.out" \
            && grep -qE '^[0-9]+ records .* [0-9]+ configurations left out, 0 other problems$' "$O/log/rb-smoke-$b-records.out" \
            && ! grep 'left out:' "$O/log/rb-smoke-$b-records.out" | grep -qvE 'left out: placement [0-9]+: passes \[\] of \[1\]$' \
            || stop "bench smoke, bundle $b: records not clean ($O/log/rb-smoke-$b-records.out)"
        halted
        timeout 7200 python3 -I run-one.py "$FB" "$O/rb-$b" --bundle "$b" --adapter "$ADS" --passes 2 > "$O/log/rb-$b.out" 2>&1 || stop "bench real, bundle $b (rc $?)"
        grep -qE 'errors [1-9]' "$O/log/rb-$b.out" && stop "bench real, bundle $b: a run with errors"
        grep -qE 'FLASH WRITE [0-9]' "$O/log/rb-$b.out" && stop "bench real, bundle $b: it wrote (the bundle should be on the board after its smoke)"
        dirs+=("$O/rb-$b"); mark "bench-$b"
        log "bench bundle $b: $(grep -E 'done:' "$O/log/rb-$b.out" | tail -n 1 | cut -c1-110)"
    done
    log "bench: $bw writes"
    rm -rf "${O:?}/rb-records"
    python3 -I onerecords.py --out "$O/rb-records" "${dirs[@]}" > "$O/log/rb-records.out" 2>&1 || stop "onerecords: $(tail -n 1 "$O/log/rb-records.out")"
    mark bench
fi
if [ -n "$CFGS" ] && [ -n "$CODES" ]; then
    # one campaign per stored source campaign (the plan's groups "cid,cid@code+code;...", the reviewer, 2026-12-16), each
    # with its own step marker isr-<group>; an update repeats each in its own shape (one campaign over all its code locations)
    ex=(); [ "$FB" = rp2350 ] && ex=(GROUP_PASSES=1 NO_CACHE_OFF=1)
    cd "$WT/firmware/nrf5340-rb-stress" || exit 2
    opt=$O/log/options.json
    [ -s "$opt" ] || ( cd "$WT" && timeout 300 python3 -I lab/tools/read-options.py "$FB" "$opt" ) >> "$O/log/run.log" 2>&1 || stop "option registers not read"
    for g in ${CFGS//;/ }; do
        GC=${g%@*}; GCODES=${g#*@}; GCODES=${GCODES//+/ }; GN=${GC//,/_}
        [ "$g" != "$GC" ] || stop "ISR: the plan's group $g names no code location"
        sdone "isr-$GN" && { log "ISR $GN: done earlier at ${MCW:0:8}"; continue; }
        case " ${VL_SKIP_ISR:-} " in *" $LB:$GN "*) log "ISR $GN: left at its stored date (update.sh --skip-isr)"; continue ;; esac
        # a finished real campaign of an earlier attempt (its smoke and real directories, one tag) is checked again, not run again
        prev=$(ls -d "$HOME"/lab-runs/overnight-*-"$(basename "$W")-$LB-$GN-"[0-9][0-9][0-9][0-9][0-9][0-9]-real 2>/dev/null | sort | tail -n 1)
        ptag=${prev##*/overnight-????????T??????Z-}; ptag=${ptag%-real}
        if [ -n "$prev" ] && ls -d "$HOME"/lab-runs/overnight-*-"$ptag-smoke" > /dev/null 2>&1 && ls -d "$O/isr/$GN-real"/lib_* > /dev/null 2>&1 && grep -q '^=== run' "$prev/campaign.log"; then
            tag=$ptag; again=1
            log "ISR $GN: the finished campaign $(basename "$prev") checked again, not run again"
        else
            again=; rm -rf "${O:?}/isr/$GN-smoke" "${O:?}/isr/$GN-real"
            tag=$(basename "$W")-$LB-$GN-$(date -u +%H%M%S)   # the board and the group in the tag (overnight.sh names by second)
        fi
        # One campaign over all the record's code locations, as the campaign it replaces ran (the reviewer, 2026-12-16: an
        # update repeats a campaign in its own shape). Its order from the dry list, run with the board's own settings (ex):
        # without them the Pico 2's two-core passes were cut off by MAX_RUNS (heapless, 2026-12-16).
        gex=("${ex[@]}")
        timeout 300 env BOARD="$LB" CONFIGS="$GC" CODES="$GCODES" DRY_LIST=1 OPTIONS="$opt" OUTDIR_TAG="$tag-dry" "${gex[@]}" bash overnight.sh 16 > /dev/null 2>&1
        dl=$(ls -d "$HOME"/lab-runs/overnight-*-"$tag-dry" 2>/dev/null | sort | tail -n 1)
        # the Pico 2's grouped passes only where the group runs two cores (overnight.sh: "GROUP_PASSES=1 needs
        # ROTATION_SMP=1"; lwrb + PRIMASK lock declares one core): that group's campaign without them, as it was stored
        if [ ! -s "$dl/order.tsv" ] && grep -q 'GROUP_PASSES=1 needs ROTATION_SMP=1' "$dl/campaign.log" 2>/dev/null; then
            gex=(NO_CACHE_OFF=1)
            timeout 300 env BOARD="$LB" CONFIGS="$GC" CODES="$GCODES" DRY_LIST=1 OPTIONS="$opt" OUTDIR_TAG="$tag-dry1" "${gex[@]}" bash overnight.sh 16 > /dev/null 2>&1
            dl=$(ls -d "$HOME"/lab-runs/overnight-*-"$tag-dry1" 2>/dev/null | sort | tail -n 1)
        fi
        N=$(grep -c . "$dl/order.tsv" 2>/dev/null || echo 0)   # order.tsv has no header line
        [ "$N" -gt 0 ] || stop "ISR: the order has no entry"
        log "ISR $GN: one campaign of ${GC} over ${GCODES// /, }: $N runs ($(cut -f4 "$dl/order.tsv" 2>/dev/null | sort | uniq -c | awk '{printf "%s%s %s", s, $2, $1; s=", "}'))"
        for PHASE in smoke real; do
            halted
            R=$O/isr/$GN-$PHASE; mkdir -p "$R"
            # the smoke runs the code locations backwards (GROUP_ORDER=reverse), so it ends where the real campaign
            # begins and the real phase switches location once (the reviewer, 2026-12-16)
            sm=(); [ $PHASE = smoke ] && sm=(TRANSFERS_OVERRIDE=2000 SWEEP_REPS_OVERRIDE=2 GROUP_ORDER=reverse)
            rc=0
            # overnight.sh ends itself after its HOURS (16); the hard timeout an hour later, so that update.sh's wait ends
            [ -n "$again" ] || timeout -k 60 61200 env BOARD="$LB" CONFIGS="$GC" CODES="$GCODES" MAX_RUNS="$N" NO_RETRY=1 OPTIONS="$opt" RECORDS_TO="$R/lib_{lib}" \
                OUTDIR_TAG="$tag-$PHASE" "${gex[@]}" "${sm[@]}" bash overnight.sh 16 >> "$O/log/isr-$GN-$PHASE.out" 2>&1 || rc=$?
            d=$(ls -d "$HOME"/lab-runs/overnight-*-"$tag-$PHASE" 2>/dev/null | sort | tail -n 1)
            [ -n "$d" ] || stop "ISR $GN $PHASE: no campaign directory"
            nr=$(($(wc -l < "$d/runs.tsv") - 1)); built=$(grep -c '^=== run' "$d/campaign.log"); reused=$(grep -c 'build: unchanged' "$d/campaign.log")
            nw=$(grep -c '^FLASH WRITE' "$d/campaign.log")   # uart_host.py says each real write (tools-v1.21.3)
            log "ISR $GN $PHASE: rc $rc, $nr runs, builds $((built - reused)) of $built, $nw writes ($d)"
            grep -q 'CAMPAIGN STOPPED' "$d/campaign.log" && stop "ISR $GN $PHASE stopped: $(grep 'CAMPAIGN STOPPED' "$d/campaign.log" | head -n 1)"
            [ $rc = 0 ] || stop "ISR $GN $PHASE rc $rc"
            [ "$nr" = "$N" ] || stop "ISR $GN $PHASE: $nr runs, not $N"
            grep -q 'build failed' "$d/campaign.log" && stop "ISR $GN $PHASE: a build failed"
            [ $PHASE = smoke ] && { find "$R" -name '*.json' | grep -q . || stop "ISR $GN smoke: no record from it ($R)"; }
            grep -q 'error-free: False' "$d/campaign.log" && stop "ISR $GN $PHASE: errors ($(grep -m1 'error-free: False' "$d/campaign.log" | cut -c1-120))"
            if [ $PHASE = real ]; then
                # the control: in the real phase only (a shrunk smoke gives it too few chances: 2 of 9 caught, 2026-12-16)
                grep -q 'negative control caught: False' "$d/campaign.log" && stop "ISR $GN real: the control was not caught"
                # per code location, the real records' bundles are the smoke's (an image that changed under the run is
                # caught); a rebuild or a write at a location switch is allowed and logged (the reviewer, 2026-12-16)
                python3 -I - "$(ls -d "$HOME"/lab-runs/overnight-*-"$tag-smoke" | sort | tail -n 1)" "$d" > "$O/log/isr-$GN-bundles.txt" <<'PY' || stop "ISR $GN real: its bundles are not the smoke's ($O/log/isr-$GN-bundles.txt)"
import glob, json, os, sys
def bundles(d):
    out = {}
    for f in glob.glob(os.path.join(d, "*.json")):
        try: r = json.load(open(f))
        except ValueError: continue
        if r.get("code_location"): out.setdefault(r["code_location"], set()).update(b["sha256"] for b in r.get("images", {}).get("bundles", []))
    return out
s, r = bundles(sys.argv[1]), bundles(sys.argv[2])
for c in sorted(r): print(f"{c}: real {sorted(x[:16] for x in r[c])} smoke {sorted(x[:16] for x in s.get(c, []))}")
sys.exit(1 if not r or any(r[c] != s.get(c) for c in r) else 0)
PY
                log "ISR $GN real: bundles equal to the smoke's per code location ($(cut -d: -f1 "$O/log/isr-$GN-bundles.txt" | paste -sd,)); builds $((built - reused)), writes at location switches allowed"
            fi
        done
        mark "isr-$GN"
    done
fi
if [ -n "$MPCFGS" ] && [ -n "$MPCODES" ]; then
    cd "$WT/firmware/rb-mp-stress" || exit 2
    opt=$O/log/options.json
    [ -s "$opt" ] || ( cd "$WT" && timeout 300 python3 -I lab/tools/read-options.py "$FB" "$opt" ) >> "$O/log/run.log" 2>&1 || stop "option registers not read"
    for cn in ${MPCODES//,/ }; do C=${cn%:*}; N=${cn#*:}
        sdone "mp-$C" && { log "MP $C: done earlier at ${MCW:0:8}"; continue; }
        rm -rf "${O:?}/mp/$C-smoke" "${O:?}/mp/$C-real"
        for PHASE in smoke real; do
            halted
            R=$O/mp/$C-$PHASE; mkdir -p "$R"
            sm=(); [ $PHASE = smoke ] && sm=(TRANSFERS_OVERRIDE=20000)
            mtag=$(basename "$W")-$LB-mp-$C-$PHASE-$(date -u +%H%M%S)
            timeout -k 60 61200 env BOARD="$LB" CONFIGS="$MPCFGS" CODE_ONLY="$C" MAX_RUNS="$N" OPTIONS="$opt" RECORDS_TO="$R/lib_{lib}" \
                OUTDIR_TAG="$mtag" "${sm[@]}" bash campaign.sh 16 >> "$O/log/mp-$C-$PHASE.out" 2>&1; rc=$?
            d=$(ls -d "$HOME"/lab-runs/mp-campaign-*-"$mtag" 2>/dev/null | sort | tail -n 1)
            [ -n "$d" ] || stop "MP $C $PHASE: no campaign directory (campaign.sh must take OUTDIR_TAG: tools-v1.21.1)"
            nw=$(grep -c '^FLASH WRITE' "$d/campaign.log"); log "MP $C $PHASE: $nw writes"   # uart_host.py's own lines
            [ $PHASE = real ] && [ "$nw" != 0 ] && stop "MP $C real: it wrote (the board's flash state changed)"
            nr=$(($(wc -l < "$d/runs.tsv" 2>/dev/null || echo 1) - 1))
            log "MP $C $PHASE: rc $rc, $nr runs ($d)"
            [ $rc = 0 ] || stop "MP $C $PHASE rc $rc"
            [ "$nr" = "$N" ] || stop "MP $C $PHASE: $nr runs, not $N"
            grep -qE 'CAMPAIGN STOPPED|build failed' "$d/campaign.log" && stop "MP $C $PHASE: $(grep -m1 -E 'CAMPAIGN STOPPED|build failed' "$d/campaign.log" | cut -c1-120)"
            grep -qiE 'errors: [1-9]|starved: [1-9]' "$d/campaign.log" && stop "MP $C $PHASE: errors or a starved run"
            [ $PHASE = smoke ] && { find "$R" -name '*.json' | grep -q . || stop "MP $C smoke: no record from it ($R)"; }
            if [ $PHASE = real ]; then
                grep -qi 'control caught: False' "$d/campaign.log" && stop "MP $C real: the control was not caught"
                grep -qE 'images written|FLASH WRITE [0-9]' "$d/campaign.log" && stop "MP $C real: it wrote"
            fi
        done
        mark "mp-$C"
    done
fi
git -C "$WT" rev-parse HEAD > "$O/done"   # update.sh: a board done at this measuring commit is not run again
log "done"
