#!/bin/bash
# proof (tools-v1.21.36): update-board.sh to its end on six boards without a board, over an update's real plan and bench bundles
# (micoring 253fd7a7: configurations split over two bundles on three boards): the real run-one.py, onerecords.py and
# pico2-write.py on a stand-in probe-rs (tools-v1.21.36-boards-probe.py), the ISR campaign a stand-in with the real order.
# OLD: the script of tools-v1.21.35 (stops at the first smoke of the three). NEW, with one wrong run on the NUCLEO-G474RE (its
# 100th): it stops there, the others halt or end; started again, every finished step is skipped, nothing is written twice
# and all six end. Usage: tools-v1.21.36-boards.sh UPDATE_DIR OPTIONS_DIR OLD_SCRIPT NEW_SCRIPT WORK
set -u
V=$1 OPT=$2 OLD=$3 NEW=$4 W=$5; H=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$W/bin" && install -m 755 "$H/tools-v1.21.36-boards-probe.py" "$W/bin/probe-rs" || exit 2
cat > "$W/overnight.sh" <<'E'
#!/bin/bash
# overnight.sh's stand-in: DRY_LIST goes to the real one; a campaign writes what update-board.sh reads, no board
[ "${DRY_LIST:-0}" = 1 ] && exec bash overnight-real.sh "$@"
O=$HOME/lab-runs/overnight-$(date -u +%Y%m%dT%H%M%SZ)-$OUTDIR_TAG; mkdir -p "$O"; echo "$OUTDIR_TAG" >> "$SI/campaigns"
[ -s "$OPTIONS" ] || { echo "CAMPAIGN STOPPED: no options" > "$O/campaign.log"; exit 1; }
printf 'run\n' > "$O/runs.tsv"; for ((i = 1; i <= MAX_RUNS; i++)); do echo "$i" >> "$O/runs.tsv"; echo "=== run $i"; done > "$O/campaign.log"
for ((i = 1; i <= MAX_RUNS; i++)); do echo "$i" >> "$O/runs.tmp"; done; { echo run; cat "$O/runs.tmp"; } > "$O/runs.tsv"
real=; case $OUTDIR_TAG in *-real) real=1 ;; esac
for c in ${CODES//,/ }; do k=$(printf '%s' "$BOARD $CONFIGS $c" | sha256sum | cut -c1-64)
    [ -n "$real" ] || echo "FLASH WRITE $c (stand-in)" >> "$O/campaign.log"
    printf '{"code_location": "%s", "images": {"bundles": [{"sha256": "%s"}]}}\n' "$c" "$k" > "$O/$c.json"
    d=${RECORDS_TO//\{lib\}/micoring}; mkdir -p "$d/$c"; cp "$O/$c.json" "$d/$c/"; done
E
setup() {   # DIR: the update's work directory with hard links to its built worktrees, the probe and the option reader replaced
    local U=$1/micoring LB FB M; mkdir -p "$U/host" "$U/boards"; cp "$V/boards.plan" "$U/"; cp "$V/host/bundles-run.txt" "$U/host/"
    while IFS=$'\t' read -r LB FB _; do
        cp -al "$V/m-$LB" "$U/m-$LB"; M=$U/m-$LB
        rm "$M/firmware/common/samd20/bin/probe-rs"; cp "$W/bin/probe-rs" "$M/firmware/common/samd20/bin/probe-rs"
        mv "$M/firmware/nrf5340-rb-stress/overnight.sh" "$M/firmware/nrf5340-rb-stress/overnight-real.sh"; cp "$W/overnight.sh" "$M/firmware/nrf5340-rb-stress/overnight.sh"
        rm "$M/lab/tools/read-options.py"; printf "import shutil, sys\nshutil.copy('%s', sys.argv[2])\n" "$OPT/$LB.json" > "$M/lab/tools/read-options.py"
        sed -i 's/^MAX_WAIT/time.sleep = lambda s: None  # stand-in\nMAX_WAIT/' "$M/firmware/nrf5340-rb-bench/run-one.py"
    done < "$U/boards.plan"; }
go() {   # DIR SCRIPT: every board's script side by side, as rb-boards.sh starts them
    local U=$1/micoring LB FB BADS CFGS CODES MC MD p pids=(); mkdir -p "$1/si" "$1/home/lab-runs" "$1/wear"; rm -f "$U/STOP"
    while IFS=$'\t' read -r LB FB BADS CFGS CODES MC MD; do
        env HOME="$1/home" SI="$1/si" SI_BOARD="$FB" VL_WEAR_DIR="$1/wear" VL_BOARD_LOCKED=1 VL_REPO="${VL_REPO:-$HOME/vl-dev/newmodel}" \
            VL_LIB_MIRROR="${VL_LIB_MIRROR:-$HOME/vl-scratch/lib-mirror}" PATH="$W/bin:/usr/bin:/bin" bash "$2" "$U" "$LB" "$FB" "$BADS" "$CFGS" "$CODES" "$MC" "$MD" > "$U/boards/$LB.out" 2>&1 & pids+=($!)
    done < "$U/boards.plan"
    for p in "${pids[@]}"; do wait "$p"; echo "exit $?"; done > "$1/exits"; sort "$1/exits" | uniq -c; [ ! -e "$U/STOP" ] || cat "$U/STOP"
    grep -c '^download' "$1"/si/calls-* | sed 's#.*/calls-#downloads #'; }
setup "$W/old"; setup "$W/new"
echo "== the old script"; go "$W/old" "$OLD"
mkdir -p "$W/new/si"; echo "stm32g474 100" > "$W/new/si/fail"
echo "== the new script, one wrong run"; go "$W/new" "$NEW"; : > "$W/new/si/fail"; echo "== started again"; go "$W/new" "$NEW"
