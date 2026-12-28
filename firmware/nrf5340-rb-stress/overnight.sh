#!/bin/bash
# Unattended stress campaign: repeat the ISR <-> main stress test for HOURS
# hours, varying the settings every run, then write a morning report.
#
# Per run: new random seeds (main-loop pauses and interrupt periods), and the
# next entry of a rotation over mode (single/block), interrupt rate (timer
# prescaler 0/1/2/4 = interrupts every 160-668, 320-1336, 640-2672 or
# 2560-10688 cycles), instruction cache on/off and code in flash/SRAM. Slower
# interrupt rates move fewer bytes so every run stays within ~10-30 minutes.
# Lessons from the first campaign (2026-11-06): prescaler 4 is too slow for
# block mode (the control cannot be caught: the buffer stays full or empty),
# and the cache off with prescaler 0 starves the main loop (interrupt load
# > 100 %); neither combination is in the rotation any more.
#
# Each run writes its JSON record to OUTDIR and one line to OUTDIR/runs.tsv;
# a run that fails to finish is recorded and the campaign continues.
# At the end, summarize.py writes OUTDIR/report.md.
#
# Power cycling (lab/tools/boardpower.sh, monitor hub ports): before each run
# the board's probe must be on USB, otherwise the board is power-cycled. When
# a run fails on the board (run.sh exit 2: probe/flash error or not finished),
# the board is power-cycled and the same settings and seeds run once more
# (run id with suffix "r"). A failed build (exit 3) is not retried. The
# campaign stops early if the probe does not come back after a power cycle or
# after MAX_FAILS (default 3) failed runs in a row.
#
# Usage (on lib-lab1, detached so it survives logout; user linger is on):
#   nohup setsid bash overnight.sh [HOURS] > /dev/null 2>&1 &
# Smoke test: MAX_RUNS=2 TRANSFERS_OVERRIDE=2000 bash overnight.sh 1
#   (SWEEP_REPS_OVERRIDE=n sets the start positions of the sweep entries)
#
# Compiler flags: FLAGS_ROTATION (default "-O2") is a second rotation, e.g.
#   FLAGS_ROTATION="-O2 -Os -O3 -O2+lto -O2+clang"
#   ("+lto": link-time optimisation; "+clang": the libraries and adapters
#   built with clang, see ../common/compiler.mk).
# Order (since 2026-11-15, flash wear): the runs are grouped by build
# configuration, i.e. by flag set and then by code location, and within a
# group go through the rotation's entries for that location in order. With
# one image per library and the run parameters sent at run time (run.sh), a
# group's bundle is flashed once and only verified for the group's other
# runs, so a pass over the whole order (17 entries x the flag sets) writes
# the board's flash once per group, not once per run as the old order
# (ROTATION[n % 17] with FLAGS_ROTATION[n % len]) did. WEAR_ORDER=0 restores
# the old interleaved order.
set -uo pipefail
cd "$(dirname "$0")"
# Library filter (DECISIONS 2026-11-29): without LIBS a campaign runs every
# library, as before. LIBS (run.sh's: indices into decode.py's LIBS,
# comma-separated; run.sh adds the negative control) runs only those, for a
# changed library stressed alone over the rotation entries the last full
# campaign reached on the board: the same settings and FLAGS_ROTATION, and
# MAX_RUNS = that campaign's number of runs (retries "r" not counted), so the
# same entries come in the same order. It needs PER_LIB=1 (run.sh: LIBS only
# over the serial port). The filter is written to OUTDIR/libs.txt; run.sh
# gets LIBS from the environment and marks its records "partial".
if [ -n "${LIBS:-}" ]; then
    [[ "$LIBS" =~ ^[0-9]+(,[0-9]+)*$ ]] || { echo "overnight.sh: LIBS=$LIBS is not a list of library indices" >&2; exit 2; }
    [ "${PER_LIB:-0}" = 1 ] || { echo "overnight.sh: LIBS needs PER_LIB=1" >&2; exit 2; }
fi
# CONFIGS=<id,...> (tools-v1.6, the reviewer's ruling of 2026-12-09): the campaign's configurations by their use files
# (libs/<lib>/<kind>/<unit>/configs/<id>/use.json, ../common/use_modes.py): a bundle of exactly them and the control,
# only the modes they declare (zero-copy, the two-core modes), and at the end their records under each configuration:
# configs/<id>/records/<campaign>/ in RECORDS_TO (default the tree; "{lib}" in it stands for the library's name, e.g.
# RECORDS_TO=$HOME/vl-dev/newmodel-roll/lib_{lib}), which write_configs.py turns into result files.
if [ -n "${CONFIGS:-}" ]; then
    vars=$(python3 -I ../common/use_modes.py isr ../.. "$CONFIGS") || exit 2
    eval "$vars"; export LIBS BUNDLE_LIBS LIBS_BUNDLE PER_LIB OWN NORDIC BIP DQ MI
    ROTATION_SMP=0; [ "$ISR_TWO_CORES" = 1 ] && [ "${BOARD:-}" = pico2 ] && ROTATION_SMP=1
fi
BOARD=${BOARD:-nrf5340dk}
BP=../../lab/tools/boardpower.sh
MAX_FAILS=${MAX_FAILS:-3}
HOURS=${1:-8}
STAMP=$(date -u +%Y%m%dT%H%M%SZ)
export OUTDIR=$HOME/lab-runs/overnight-$STAMP${OUTDIR_TAG:+-$OUTDIR_TAG}
# method version 3 (the reviewer's ruling, 2026-12-09): the board's option registers read before the series
# (OPTIONS: a reading of lab/tools/read-options.py), kept as OUTDIR/options.json; without one the campaign does not start
CONF0=$(awk -v b="$BOARD" '!/^#/ && NF >= 6 && $1 == b { print $6; exit }' ../../lab/boards.conf)
[ "${DRY_LIST:-0}" = 1 ] || python3 -I ../../lab/tools/options-guard.py "${OPTIONS:-}" "$CONF0" "$OUTDIR" || exit 2
mkdir -p "$OUTDIR"
[ -z "${LIBS:-}" ] || echo "$LIBS" > "$OUTDIR/libs.txt"
LOG=$OUTDIR/campaign.log
exec >>"$LOG" 2>&1
END=$(( $(date +%s) + HOURS * 3600 ))

# Rotation over mode, interrupt rate, cache and code location ("flash",
# "sram", or the board's third location). "dma" = the zero-copy API.
# sweep* = the deterministic interrupt sweep (run.sh, main.c): no timer
# prescaler, and the last column is the number of start positions
# (SWEEP_REPS) instead of a byte count. Since 2026-11-12 the sweep entries
# replace the two prescaler-4 single-byte entries: at that interrupt rate the
# control was rarely caught on the fast cores, and the sweep covers every
# interrupt position deterministically. Also since 2026-11-12 the two
# block entries at prescaler 2 are sweep entries (sweep with the cache off,
# sweep-block from flash with the cache on), on every board: on the Pico 2
# and the H723 the control was caught in only 2/10 and 7/12 of those runs,
# and one rotation for all six boards keeps the boards comparable. Block
# mode keeps prescalers 0 and 1. 17 entries (prime: coprime to any number of flag sets below 17).
#        mode   prescaler cache code  transfers
ROTATION=(
  "single 0 1 flash 300000"
  "block  0 1 flash 300000"
  "single 2 1 flash 200000"
  "sweep  - 0 flash 256"
  "sweep  - 1 flash 256"
  "block  1 1 flash 300000"
  "single 2 0 flash 200000"
  "sweep-block - 1 flash 256"
  "single 2 1 sram  200000"
  "block  0 1 sram  300000"
  "sweep-block - 0 flash 256"
  "block  1 1 sram  300000"
  "dma    0 1 flash 300000"
  "dma    2 1 flash 200000"
  "dma    1 1 sram  300000"
  "sweep-dma - 1 flash 256"
  "sweep-block - 1 sram 256"
)
# CONFIGS: the zero-copy entries only where the configurations declare zero-copy
if [ -n "${CONFIGS:-}" ] && [ "$ISR_ZERO_COPY" = 0 ]; then
    keep=(); for e in "${ROTATION[@]}"; do case $e in dma*|sweep-dma*) ;; *) keep+=("$e") ;; esac; done; ROTATION=("${keep[@]}")
fi
# The firmware board (common/<FW_BOARD>) and the probe come from
# lab/boards.conf: name hub port probe-vid:pid probe-serial firmware-board.
CONF_LINE=$(awk -v b="$BOARD" '!/^#/ && NF >= 6 && $1 == b { print; exit }' ../../lab/boards.conf)
[ -n "$CONF_LINE" ] || { echo "board $BOARD not in lab/boards.conf (6 columns)"; exit 2; }
read -r _ _ _ PROBE_VIDPID PROBE_SERIAL FW_BOARD _ <<< "$CONF_LINE"
PROBE=$PROBE_VIDPID:$PROBE_SERIAL
# a board fact (tools-v1.10.3): "no-cache-off" on the board's line runs the cache-off entries with the cache on, as
# NO_CACHE_OFF=1 does (the Pico 2); a caller no longer has to remember it
case " $CONF_LINE " in *" no-cache-off "*) NO_CACHE_OFF=1 ;; esac

read -r -a FLAGS <<< "${FLAGS_ROTATION:--O2}"

seed() { local s; while :; do s=$(od -An -N4 -tx4 /dev/urandom | tr -d ' '); [ "$s" != 00000000 ] && break; done; echo "0x${s}u"; }

# Power-cycles the board; returns non-zero if its probe does not come back.
power_cycle() {
    echo "--- power cycle $BOARD ($1)"
    bash "$BP" cycle "$BOARD" 5
}

# One run of run.sh; sets rc and rec, appends a line to runs.tsv.
one_run() {
    local id=$1 pc=$2 start out
    start=$(date -u +%Y-%m-%dT%H:%M:%SZ)
    echo "=== run $id $start: $mode prescaler=$pre cache=$cache code=$code transfers=$transfers seeds=$ms/$is opt=$opt lto=$lto compiler=$comp"
    rc=0
    local params="-DMAIN_SEED=$ms -DISR_SEED=$is -DTIMER_PRESCALER=${pre}u -DCACHE_ON=${cache}u -DTRANSFERS=${transfers}u"
    case $mode in sweep*) params="-DMAIN_SEED=$ms -DISR_SEED=$is -DCACHE_ON=${cache}u -DSWEEP_REPS=${transfers}u" ;; esac
    out=$(STRESS_PARAMS="$params" \
          CODE=$code BOARD=$FW_BOARD PROBE=$PROBE OPT=$opt LTO=$lto COMPILER=$comp bash "$RUNSH" "$mode" 2>&1) || rc=$?
    echo "$out" | grep -vE 'warning|note:|In file included|from |^ +[0-9]* *\||^ +\|' | tail -n 30
    rec=$(echo "$out" | sed -n 's/^record: //p')
    printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$id" "$start" "$mode" "$pre" "$cache" "$code" \
        "$transfers" "$ms" "$is" "$rc" "${rec:--}" "$pc" "$opt" "$lto" "$comp" >> "$OUTDIR/runs.tsv"
}

echo "campaign $STAMP: $HOURS h, until $(date -d @$END), board $BOARD (firmware $FW_BOARD, probe $PROBE), flags: ${FLAGS[*]}${NO_CACHE_OFF:+, NO_CACHE_OFF=$NO_CACHE_OFF}, PER_LIB=${PER_LIB:-0}${LIBS:+, LIBS=$LIBS}"
printf 'run\tstart_utc\tmode\tprescaler\tcache\tcode\ttransfers\tmain_seed\tisr_seed\texit\trecord\tpower_cycled\topt\tlto\tcompiler\n' > "$OUTDIR/runs.tsv"
# Boards without a code-in-SRAM image (no LD_SRAM in board.mk, e.g. the
# SAM D20 with 32 KB RAM) run those entries from flash instead.
eff_code() { if [ "$1" = sram ] && ! grep -q '^LD_SRAM' "../common/$FW_BOARD/board.mk"; then echo flash; else echo "$1"; fi; }
# ORDER: "flag-index entry-index", grouped by flag set and code location
ORDER=()
if [ "${WEAR_ORDER:-1}" = 1 ]; then
    for fx in "${!FLAGS[@]}"; do
        # GROUP_ORDER=reverse (a smoke only, default off, 2026-12-01): the code-location groups backwards, so
        # that a smoke ends on the flash bundle the campaign starts with (one write fewer). The campaign's
        # own order is unchanged.
        locs="flash sram ccm itcm"; [ "${GROUP_ORDER:-}" = reverse ] && locs="itcm ccm sram flash"
        for c in $locs; do
            # CODES (2026-12-09): only these code locations' groups, e.g. CODES=flash, then a second campaign
            # CODES=sram: several configurations' campaigns one after the other, each location's runs from one
            # bundle, so the board's flash is written once per location for all of them
            [ -z "${CODES:-}" ] || [[ " $CODES " == *" $c "* ]] || continue
            for ei in "${!ROTATION[@]}"; do
                read -r _ _ _ ec _ <<<"${ROTATION[$ei]}"
                [ "$(eff_code "$ec")" = "$c" ] && ORDER+=("$fx $ei")
            done
        done
    done
else
    for i in $(seq 0 $(( ${#ROTATION[@]} * ${#FLAGS[@]} - 1 ))); do
        ORDER+=("$((i % ${#FLAGS[@]})) $((i % ${#ROTATION[@]}))")
    done
fi
# GROUP_PASSES=1 (with ROTATION_SMP=1; 2026-12-02, the RP2350's library 41): both passes in one order, grouped by
# code location over the two: every flash entry of the first (interrupt) pass and of the second (two-core) pass,
# then every SRAM entry of both, so a campaign of two passes changes the bundle once, not three times. Each
# entry carries its pass; the entries and their number are those of the two passes.
if [ "${GROUP_PASSES:-0}" = 1 ]; then
    [ "${ROTATION_SMP:-0}" = 1 ] || { echo "overnight.sh: GROUP_PASSES=1 needs ROTATION_SMP=1" >&2; exit 2; }
    G=()
    for c in $(for o in "${ORDER[@]}"; do read -r _ ei <<<"$o"; read -r _ _ _ ec _ <<<"${ROTATION[$ei]}"; eff_code "$ec"; done | awk '!seen[$0]++'); do
        for p in 0 1; do
            for o in "${ORDER[@]}"; do
                read -r _ ei <<<"$o"; read -r _ _ _ ec _ <<<"${ROTATION[$ei]}"
                [ "$(eff_code "$ec")" = "$c" ] && G+=("$o $p")
            done
        done
    done
    ORDER=("${G[@]}")
fi
# smp_pass N PASS: is run N in the two-core pass (ROTATION_SMP=1; PASS from GROUP_PASSES's order, else from N)
smp_pass() { if [ -n "$2" ]; then [ "$2" = 1 ]; else [ $(( ($1 / ${#ORDER[@]}) % 2 )) = 1 ]; fi; }
# XCORE=1 (library 41, pxq's two-core form on the RP2350): its runs are built by the two-core copy of run.sh
# (run_xcore.sh) and summarized with its decode_xcore.py; the rest as without it (tools-v1.10.5: one campaign script)
RUNSH=run.sh; [ "${XCORE:-0}" = 1 ] && RUNSH=run_xcore.sh
# DRY_LIST=1: write the run order (run, flag set, mode, code) to OUTDIR/order.tsv and stop; no board, no build
if [ "${DRY_LIST:-0}" = 1 ]; then
    for n in $(seq 0 $(( ${MAX_RUNS:-${#ORDER[@]}} - 1 ))); do
        read -r fx ei pp <<<"${ORDER[$((n % ${#ORDER[@]}))]}"
        read -r mode _ _ code _ <<<"${ROTATION[$ei]}"
        if [ "${ROTATION_SMP:-0}" = 1 ] && smp_pass "$n" "${pp:-}"; then
            case $mode in single) mode=smp ;; block) mode=smp-block ;; sweep) mode=sweep-smp ;; sweep-block) mode=sweep-smp-block ;; esac
        fi
        printf '%s\t%s\t%s\t%s\n' "$n" "${FLAGS[$fx]}" "$mode" "$(eff_code "$code")" >> "$OUTDIR/order.tsv"
    done
    exit 0
fi
n=0; fails=0; stop=""
while [ "$(date +%s)" -lt "$END" ] && [ $n -lt ${MAX_RUNS:-1000000} ]; do
    read -r fx ei pp <<<"${ORDER[$((n % ${#ORDER[@]}))]}"
    read -r mode pre cache code transfers <<<"${ROTATION[$ei]}"
    code=$(eff_code "$code")
    # NO_CACHE_OFF=1: run cache-off entries with the cache on (the RP2350
    # without its XIP cache fetches every instruction over QSPI and is too
    # slow for a run to finish).
    [ "${NO_CACHE_OFF:-0}" = 1 ] && cache=1
    # ROTATION_SMP=1 (RP2350): every second pass through the rotation runs
    # single, block, sweep and sweep-block with the other side on core 1
    # instead of the interrupt (run.sh modes smp, smp-block, sweep-smp,
    # sweep-smp-block); dma and sweep-dma stay as they are.
    if [ "${ROTATION_SMP:-0}" = 1 ] && smp_pass "$n" "${pp:-}"; then
        case $mode in single) mode=smp ;; block) mode=smp-block ;;
            sweep) mode=sweep-smp ;; sweep-block) mode=sweep-smp-block ;; esac
    fi
    case $mode in
        sweep*) transfers=${SWEEP_REPS_OVERRIDE:-$transfers} ;;
        *) transfers=${TRANSFERS_OVERRIDE:-$transfers} ;;
    esac
    f=${FLAGS[$fx]}
    opt=${f%%+*}; lto=0; comp=gcc
    case "$f" in *+lto*) lto=1 ;; esac
    case "$f" in *+clang*) comp=clang ;; esac
    ms=$(seed); is=$(seed)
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
    # rc 4 (still running at run.sh's time limit): too slow for this board, not
    # a board failure: no power cycle, no retry, and it does not stop the campaign.
    if [ "$rc" = 2 ] || [ "$rc" = 3 ]; then fails=$((fails + 1)); else fails=0; fi
    n=$((n + 1))
    [ "$fails" -lt "$MAX_FAILS" ] || { stop="$fails failed runs in a row"; break; }
done
[ -z "$stop" ] || echo "CAMPAIGN STOPPED EARLY: $stop"
echo "campaign done after $n runs: $(date -u)"
if [ "${XCORE:-0}" = 1 ]; then   # summarize.py as it is, with decode_xcore.py as its "decode" (library 41's name and modes)
    python3 -c 'import runpy, sys, decode_xcore; sys.modules["decode"] = decode_xcore; sys.argv = sys.argv[1:]; runpy.run_path("summarize.py", run_name="__main__")' summarize.py "$OUTDIR" > "$OUTDIR/report.md" 2>&1
else
    python3 summarize.py "$OUTDIR" > "$OUTDIR/report.md" 2>&1
fi
echo "report: $OUTDIR/report.md"
[ -z "${CONFIGS:-}" ] || bash ../common/place_records.sh "$OUTDIR" "${RECORDS_TO:-../..}" $CONFIG_DIRS
