#!/bin/bash
# Unattended MPSC/SPMC campaign: repeat the rb-mp-stress test for HOURS hours,
# varying the settings every run, then write a report (summarize.py).
#
# Per run: new random seeds for the main loop and both interrupts, and the
# next entry of a rotation over mode (mpsc/spmc), interrupt rate (timer
# prescaler 1-4: each interrupt every 320-1336 ... 2560-10688 cycles) and
# code location (flash/SRAM). Since 2026-11-15 mode, seeds, rate and
# transfers are run parameters (run.sh): one image per code location, so
# the first half of the campaign runs from flash and the second half from
# SRAM, and the board's flash is written twice per campaign at most instead
# of once per run (flash wears out). Takes the board's lock
# (~/vl-dev/<board>.lock, as lab/tools/check.sh). Prescaler 0 is left out: with two interrupts
# every 160-700 cycles the main loop starves (2026-11-08, every library).
# A run counts as valid only if the control (an SPSC queue used with two
# producers / consumers) was caught and no library starved; summarize.py
# reads that from the JSON records, so runs that are invalid show as such
# and never as passes.
#
# Power cycling as in ../nrf5340-rb-stress/overnight.sh: before each run the
# probe must be on USB; a run that fails on the board (run.sh exit 2) is
# retried once after a power cycle; the campaign stops after MAX_FAILS
# (default 3) failed runs in a row or if the probe does not come back.
#
# One library per reset (since 2026-11-17, the owner's decision after
# reports/2026-11-17-mp-per-library-validation.md): PER_LIB=1 (default)
# runs every library from its own image over the serial port, from the
# bundle shared with the ISR stress test (run.sh IMAGES=combined), so a
# library cannot affect another and switching between the two tests.
# campaigns writes no flash where one bundle holds both (nRF5340, H723,
# RP2350; G0B1/G474/SAM D20 need more bundles: run the campaigns of the two
# tests one after the other, not interleaved). Records -perlib-combined;
# not pooled with the one-image records (PER_LIB=0, the way before).
# The combined bundle is built in ../nrf5340-rb-stress/build: run each
# board's campaign in its own copy of the tree (as lab/tools/night-all.sh
# does, ~/vl-night/<board>), never two boards from one tree.
# Coverage (since 2026-11-17, the owner's decision after
# reports/2026-11-17-mp-coverage-prototype.md): COVERAGE=1 (default) builds
# the images with main.c's vl_cov (where every interrupt landed, per
# library: cov_report.py, run on all records at the end; recorded in the
# prescaler 3/4 runs only: at prescaler 1 the recording's cost starved the
# M0+ boards' main loop, so the faster runs switch it off, cov_off) and makes half of
# the slow runs (prescaler 3 and 4) aimed: SysTick pends the interrupts
# 1..COV_WINDOW (default 160) cycles after a push/pop starts (COV_AIM=1),
# alternating which ones each pass of the rotation. Aimed runs count like
# any other (valid only if the control was caught); the report lists them
# apart. COVERAGE=0: the images and rotation as before.
# AIM_SLOW=all (default since 2026-11-19, the owner's decision): every
# prescaler 3/4 run is aimed. In the campaign of 2026-11-17/18 (AIM_SLOW=half)
# the random runs at those rates often did not catch the control (on the
# Pico 2 never), so they were invalid and cost board time; the aimed ones
# caught it in 210 of 210 (reports/2026-11-18-mp-campaign-coverage.md).
# Random interrupts are then used at prescaler 1 and 2 only.
# Usage (on lib-lab1, detached):
#   nohup setsid bash campaign.sh [HOURS] > /dev/null 2>&1 &
# Smoke test: MAX_RUNS=2 TRANSFERS_OVERRIDE=20000 bash campaign.sh 1
set -uo pipefail
cd "$(dirname "$0")"
BOARD=${BOARD:-nrf5340dk}
BP=../../lab/tools/boardpower.sh
MAX_FAILS=${MAX_FAILS:-3}
AIM_SLOW=${AIM_SLOW:-all}
case $AIM_SLOW in all|half) ;; *) echo "AIM_SLOW must be all or half" >&2; exit 2;; esac
HOURS=${1:-6}
STAMP=$(date -u +%Y%m%dT%H%M%SZ)
export OUTDIR=$HOME/lab-runs/mp-campaign-$STAMP${OUTDIR_TAG:+-$OUTDIR_TAG}   # OUTDIR_TAG: a name of the caller's (update.sh: board and code), as overnight.sh
# method version 3 (the reviewer's ruling, 2026-12-09): the board's option registers read before the series
# (OPTIONS: a reading of lab/tools/read-options.py), kept as OUTDIR/options.json; without one the campaign does not start
CONF0=$(awk -v b="$BOARD" '!/^#/ && NF >= 6 && $1 == b { print $6; exit }' ../../lab/boards.conf)
[ "${DRY_LIST:-0}" = 1 ] || python3 -I ../../lab/tools/options-guard.py "${OPTIONS:-}" "$CONF0" "$OUTDIR" || exit 2
mkdir -p "$OUTDIR"
LOG=$OUTDIR/campaign.log
exec >>"$LOG" 2>&1
END=$(( $(date +%s) + HOURS * 3600 ))

#        mode prescaler transfers   (first half: code in flash, then SRAM)
ROTATION=(
  "mpsc 1 1000000"
  "spmc 1 1000000"
  "mpsc 2 1000000"
  "spmc 2 1000000"
  "mpsc 3 500000"
  "spmc 3 500000"
  "mpsc 4 300000"
  "spmc 4 300000"
)
HALF=$(( $(date +%s) + HOURS * 1800 ))
PER_LIB=${PER_LIB:-1}
# the bounded drain (main.c DRAIN_BOUND, tools-v1.10.4): every new campaign, not a caller's choice
export DRAIN_BOUND=1
COVERAGE=${COVERAGE:-1}
case "$COVERAGE" in 1) COV_FLAG="-DCOVERAGE=1 " ;; 0) COV_FLAG="" ;; *) echo "COVERAGE must be 0 or 1"; exit 2 ;; esac
COV_WINDOW=${COV_WINDOW:-160}
case "$PER_LIB" in 1) PL_ARGS="IMAGES=combined LIB_LIMIT=${LIB_LIMIT:-1800}" ;; 0) PL_ARGS="" ;;
    *) echo "PER_LIB must be 0 or 1"; exit 2 ;; esac
# OWN=1 (run.sh; 2026-12-09): the bench's own rows, from their own bundle (IMAGES=per_lib, LIBS, BUNDLE_LIBS)
[ "${OWN:-0}" = 1 ] && PL_ARGS="IMAGES=per_lib LIB_LIMIT=${LIB_LIMIT:-1800}"
# CONFIGS=<id,...> (tools-v1.6, the reviewer's ruling of 2026-12-09): the campaign's configurations by their use files
# (../common/use_modes.py): a bundle of exactly them and the control (IMAGES=per_lib), only the two-interrupt modes they
# declare (MP_MODES), the OneCoreLock layout where they are declared for two cores only, and at the end their records
# under each configuration (configs/<id>/records/<campaign>/ in RECORDS_TO, as overnight.sh)
# CONFIGS_BUNDLE=<id,...> (tools-v1.6.1): more configurations in the bundle (use_modes.py), for one library's
# configurations at a time from one flash write; each campaign's records hold only its own and the control
if [ -n "${CONFIGS:-}" ]; then
    vars=$(python3 -I ../common/use_modes.py mp ../.. "$CONFIGS") || exit 2
    eval "$vars"; export LIBS BUNDLE_LIBS OWN XLOCK MPMC EMBCH
    # tools-v1.9: configurations that declare MPMC (MPMC=1 from use_modes.py) get mode 3 too, after each spmc entry
    if [ "${MPMC:-0}" = 1 ]; then
        r=(); for e in "${ROTATION[@]}"; do r+=("$e"); [ "${e%% *}" = spmc ] && r+=("mpmc ${e#spmc }"); done; ROTATION=("${r[@]}")
    fi
    PL_ARGS="IMAGES=per_lib LIB_LIMIT=${LIB_LIMIT:-1800}"
    [ "$MP_LAYOUT" = oc ] && { MODE_PREFIX=oc-; COVERAGE=0; COV_FLAG=""; }
    # tools-v1.9: the cross-core-lock slots run with their roles on both cores (run.sh smp-mpsc, smp-spmc; main.c
    # SMP_MODE=1), XLOCK=1 from use_modes.py, without the coverage build (interrupts only, main.c)
    [ "$MP_LAYOUT" = smp ] && { MODE_PREFIX=smp-; COVERAGE=0; COV_FLAG=""; }
    keep=(); for e in "${ROTATION[@]}"; do [[ " $MP_MODES " == *" ${e%% *} "* ]] && keep+=("$e"); done; ROTATION=("${keep[@]}")
fi
# MODE_PREFIX=oc- (RP2350; 2026-12-09): the rotation's modes in the OneCoreLock layout (run.sh oc-mpsc, oc-spmc;
# main.c SMP_MODE=2), without the coverage build (interrupts only, main.c)
MODE_PREFIX=${MODE_PREFIX:-}
case "$MODE_PREFIX" in "") ;; oc-|smp-) [ "$COVERAGE" = 0 ] || { echo "MODE_PREFIX=$MODE_PREFIX needs COVERAGE=0"; exit 2; } ;;
    *) echo "MODE_PREFIX must be empty, oc- or smp-"; exit 2 ;; esac
# SEQ_CHECK (2026-12-09, the reviewer: the default for new campaigns): the one-core SPMC order check exact (main.c,
# seqcheck.h); SEQ_CHECK=0 builds the check as before. Not in the OneCoreLock layout (two cores: main.c refuses it).
SEQ_CHECK=${SEQ_CHECK:-1}
[ -z "$MODE_PREFIX" ] || SEQ_CHECK=0
case "$SEQ_CHECK" in 1) SEQ_FLAG="-DSEQ_CHECK=1 " ;; 0) SEQ_FLAG="" ;; *) echo "SEQ_CHECK must be 0 or 1"; exit 2 ;; esac
# CODE_ONLY=flash|sram (2026-12-09): every run from that code location (a campaign in two parts, flash and then SRAM,
# so that several configurations' campaigns run from one bundle per location: one flash write per location)
CODE_ONLY=${CODE_ONLY:-}
CONF_LINE=$(awk -v b="$BOARD" '!/^#/ && NF >= 6 && $1 == b { print; exit }' ../../lab/boards.conf)
[ -n "$CONF_LINE" ] || { echo "board $BOARD not in lab/boards.conf"; exit 2; }
read -r _ _ _ PROBE_VIDPID PROBE_SERIAL FW_BOARD _ <<< "$CONF_LINE"
PROBE=$PROBE_VIDPID:$PROBE_SERIAL
mkdir -p "$HOME/vl-dev"
exec 9>"$HOME/vl-dev/$BOARD.lock"
flock -n 9 || { echo "board $BOARD is busy (another check or campaign holds its lock)"; exit 2; }

seed() { local s; while :; do s=$(od -An -N4 -tx4 /dev/urandom | tr -d ' '); [ "$s" != 00000000 ] && break; done; echo "0x${s}u"; }
power_cycle() { echo "--- power cycle $BOARD ($1)"; bash "$BP" cycle "$BOARD" 5; }

one_run() {
    local id=$1 pc=$2 start out
    start=$(date -u +%Y-%m-%dT%H:%M:%SZ)
    echo "=== run $id $start: $mode prescaler=$pre code=$code transfers=$transfers seeds=$ms/$sa/$sb aim=$aim"
    rc=0
    out=$(COV_OFF=$((pre < 3)) COV_AIM=$aim COV_WINDOW=$COV_WINDOW COV_SEED=$cs MP_PARAMS="$COV_FLAG$SEQ_FLAG-DMAIN_SEED=$ms -DSEED_A=$sa -DSEED_B=$sb -DTIMER_PRESCALER=${pre}u -DTRANSFERS=${transfers}u" \
          CODE=$code BOARD=$FW_BOARD PROBE=$PROBE PER_LIB=$PER_LIB env $PL_ARGS bash run.sh "$mode" 2>&1) || rc=$?
    echo "$out" | grep -vE 'warning|note:|In file included|from |^ +[0-9]* *\||^ +\|' | tail -n 20
    rec=$(echo "$out" | sed -n 's/^record: //p')
    printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$id" "$start" "$mode" "$pre" "$code" \
        "$transfers" "$ms" "$sa" "$sb" "$rc" "${rec:--}" "$pc" "$aim" >> "$OUTDIR/runs.tsv"
}

echo "mp campaign $STAMP: $HOURS h, until $(date -d @$END), board $BOARD (firmware $FW_BOARD, probe $PROBE), PER_LIB=$PER_LIB, COVERAGE=$COVERAGE (window $COV_WINDOW)"
printf 'run\tstart_utc\tmode\tprescaler\tcode\ttransfers\tmain_seed\tseed_a\tseed_b\texit\trecord\tpower_cycled\taim\n' > "$OUTDIR/runs.tsv"
n=0; fails=0; stop=""
while [ "$(date +%s)" -lt "$END" ] && [ $n -lt ${MAX_RUNS:-1000000} ]; do
    read -r mode pre transfers <<<"${ROTATION[$((n % ${#ROTATION[@]}))]}"
    code=flash; [ "$(date +%s)" -ge "$HALF" ] && [ "$FW_BOARD" != samd20 ] && code=sram   # SAM D20: flash only
    # HALF_RUNS=n (a smoke, 2026-12-01): the code location switches after n runs, not after half the hours.
    # GROUP_ORDER=reverse (a smoke only, default off): SRAM first, then flash, so that the smoke ends on the flash
    # bundle the campaign starts with (one flash write fewer). The campaign's own order is unchanged.
    if [ -n "${HALF_RUNS:-}" ]; then code=flash; [ $n -ge "$HALF_RUNS" ] && [ "$FW_BOARD" != samd20 ] && code=sram; fi
    if [ "${GROUP_ORDER:-}" = reverse ] && [ "$FW_BOARD" != samd20 ]; then
        if [ $code = flash ]; then code=sram; else code=flash; fi
    fi
    [ -z "$CODE_ONLY" ] || { code=$CODE_ONLY; [ "$FW_BOARD" != samd20 ] || code=flash; }
    mode=$MODE_PREFIX$mode
    # DRY_LIST=1: write the order (run, mode, prescaler, code) to OUTDIR/order.tsv; no board, no build
    if [ "${DRY_LIST:-0}" = 1 ]; then printf '%s\t%s\t%s\t%s\n' "$n" "$mode" "$pre" "$code" >> "$OUTDIR/order.tsv"; n=$((n + 1)); continue; fi
    transfers=${TRANSFERS_OVERRIDE:-$transfers}
    ms=$(seed); sa=$(seed); sb=$(seed); cs=$(seed); cs=${cs%u}
    # aimed: every prescaler 3/4 run (AIM_SLOW=all, the default), or half of them, alternating per pass (AIM_SLOW=half)
    aim=0; [ "$COVERAGE" = 1 ] && [ "$pre" -ge 3 ] && { [ "$AIM_SLOW" = all ] || [ $(( (n / ${#ROTATION[@]} + n) % 2 )) = 1 ]; } && aim=1
    pc=no
    if ! bash "$BP" status "$BOARD" | grep -q 'probe present'; then
        power_cycle "probe missing before run $n" || { stop="probe missing and not back after a power cycle"; break; }
        pc=yes
    fi
    one_run "$n" "$pc"
    # NO_RETRY=1 (2026-12-09, the reviewer's rule for a night of new configurations): a run that fails on the board
    # ends the campaign; no power cycle, no second try
    if [ "$rc" = 2 ] && [ "${NO_RETRY:-0}" = 1 ]; then stop="run $n failed on the board (exit 2), NO_RETRY"; n=$((n + 1)); break; fi
    if [ "$rc" = 2 ]; then
        power_cycle "run $n failed on the board" || { stop="probe not back after a power cycle"; break; }
        one_run "${n}r" yes
    fi
    if [ "$rc" = 2 ] || [ "$rc" = 3 ]; then fails=$((fails + 1)); else fails=0; fi
    n=$((n + 1))
    [ "$fails" -lt "$MAX_FAILS" ] || { stop="$fails failed runs in a row"; break; }
done
[ "${DRY_LIST:-0}" = 1 ] && exit 0
[ -z "$stop" ] || echo "CAMPAIGN STOPPED EARLY: $stop"
echo "campaign done after $n runs: $(date -u)"
[ "$COVERAGE" = 1 ] && timeout 3600 python3 cov_report.py $(awk -F'\t' 'NR > 1 && $11 != "-" && $11 !~ /-norec-/ {print $11}' "$OUTDIR/runs.tsv") \
    > "$OUTDIR/coverage.txt" 2>&1
python3 summarize.py "$OUTDIR" > "$OUTDIR/report.md" 2>&1
echo "report: $OUTDIR/report.md"
[ -z "${CONFIGS:-}" ] || bash ../common/place_records.sh "$OUTDIR" "${RECORDS_TO:-../..}" $CONFIG_DIRS
