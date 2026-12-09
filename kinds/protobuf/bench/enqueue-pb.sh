#!/bin/bash
# The Protocol Buffers kind's board jobs (lab/plans/2026-11-29-protobuf-kind.md, steps C and D): enqueues ONE job given
# by its name, so that each job is enqueued only with the reviewer's OK, as the timers kind's enqueue-cost.sh.
# Lab-run: the job queue (lab/tools/boardqueue.py) is in the lab's checkout (VL_LAB), not in this tree; a reader runs run-pb.py directly.
#   OK="who gave it" C=<series commit, 40 hex> bash kinds/protobuf/bench/enqueue-pb.sh JOB
# Every job: worktree ~/vl-wt-protobuf-series at the series commit (detached, clean, built there with
# kinds/protobuf/bench/pbbuild.sh table); read-options.py first, into the job's run directory; then run-pb.py.
# Output ~/vl-wt-protobuf-runs/<board>/<job>/.
# Smoke jobs (step C, the reviewer's OK of 2026-11-30: three writes on the NUCLEO-G474RE, bundles 304, 309, 310, each a
# series bundle, written once): <B>S<N> writes bundle N if it is not on the board (one write, compared after), runs
# every image in it once in smoke mode (M1 and M2, 16 calls), and checks the runs with bench/smoke-pb.sh in the same
# job. Any failed check, a STOPPED board or a mismatch after the write fails the job; the queue then stops that board.
# Step D (each job only with the reviewer's OK): per bundle <B>S<N> as above (the bundle's one write, then its smoke),
# then <B>F<N>, the full run of the bundle, zero-write: every image in series mode (all messages, 256 calls), passes 1
# and 2, checked by smoke-pb.sh ... series in the same job. <B>: G NUCLEO-G474RE, B NUCLEO-G0B1RE, H NUCLEO-H723ZG,
# N nRF5340 DK, P Pico 2, D SAM D20 (last, decided after the other five).
# ADAPTER=<configuration> (2026-12-03, for a configuration's new version): a <B>S<N> or <B>F<N> job runs
# that configuration's images of the bundle only (run-pb.py --adapter; the bundle is still written whole, once), into
# <job>-<configuration>/, and checks as many runs as it has images there. The bundles are the slots' (pbslots.py):
# G474 and G0B1 304 to 310, H723 and nRF5340 152 to 155, Pico 2 38 (written in parts), SAM D20 608 to 621.
set -eu
W=${W:-$HOME/vl-wt-protobuf-series}   # the series worktree (W= another one, for a board's jobs at another commit)
# the lab's pre-flight gate (2026-12-04): run only where lab/tools/preflight-gate.sh is, so a tree without it (the public one) runs as before
G="$(cd "$(dirname "$0")/../../.." && pwd)/lab/tools/preflight-gate.sh"; [ ! -f "$G" ] || bash "$G" "$W" "$(basename "$0")" ${NO_PREFLIGHT:+--no-preflight "$NO_PREFLIGHT"} || exit 3
C="${C:?set C to the series commit (40 hex digits)}"
BQ="python3 -I ${VL_LAB:-$HOME/vl-wt-kind-pools}/lab/tools/boardqueue.py"   # the lab's checkout (VL_LAB)
OUT=$HOME/vl-wt-protobuf-runs
OK="${OK:?set OK to who gave it}"
MAN() { echo "$W/kinds/protobuf/build/p1/$1/bundle$2.json"; }
smoke() {   # JOB LAB BOARD BUNDLE WAIT TIMEOUT
    local j=$1 lab=$2 b=$3 n=$4 wait=$5 to=$6 m d runs
    m=$(MAN "$b" "$n"); [ -f "$m" ] || { echo "no bundle $n of $b built in $W"; exit 2; }
    runs=$(jq --arg a "${ADAPTER:-}" '[.images[] | select($a == "" or .adapter == $a)] | length' "$m")
    [ "$runs" -gt 0 ] || { echo "no image of ${ADAPTER:-any configuration} in bundle $n of $b"; exit 2; }
    d="$OUT/$b/$j${ADAPTER:+-$ADAPTER}"
    $BQ add "$lab" --worktree "$W" --commit "$C" --cwd kinds/protobuf --timeout "$to" --writes 1 --ok "$OK" \
        --note "protobuf smoke $j: bundle $n${ADAPTER:+ ($ADAPTER only)}, $runs images" \
        --expect "done: $runs runs, 0 without a file, [01] flash writes" --expect "smoke check: as expected" \
        --refuse "STOPPED" --refuse "NO RUN FILE" --refuse "FAIL" \
        -- bash -c "mkdir -p '$d' && python3 -I ../../lab/tools/read-options.py $b '$d/options.json' && python3 -I bench/run-pb.py $b '$d' --bundle $n${ADAPTER:+ --adapter $ADAPTER} --smoke --flash --wait $wait && bash bench/smoke-pb.sh '$d' $runs"
}
full() {    # JOB LAB BOARD BUNDLE WAIT TIMEOUT
    local j=$1 lab=$2 b=$3 n=$4 wait=$5 to=$6 m d runs
    m=$(MAN "$b" "$n"); [ -f "$m" ] || { echo "no bundle $n of $b built in $W"; exit 2; }
    runs=$(( 2 * $(jq --arg a "${ADAPTER:-}" '[.images[] | select($a == "" or .adapter == $a)] | length' "$m") ))
    [ "$runs" -gt 0 ] || { echo "no image of ${ADAPTER:-any configuration} in bundle $n of $b"; exit 2; }
    d="$OUT/$b/$j${ADAPTER:+-$ADAPTER}"
    $BQ add "$lab" --worktree "$W" --commit "$C" --cwd kinds/protobuf --timeout "$to" --writes 0 --ok "$OK" \
        --note "protobuf full $j: bundle $n${ADAPTER:+ ($ADAPTER only)}, $runs runs" \
        --expect "done: $runs runs, 0 without a file, 0 flash writes" --expect "series check: as expected" \
        --refuse "STOPPED" --refuse "NO RUN FILE" --refuse "FAIL" --refuse "FLASH WRITE" \
        -- bash -c "mkdir -p '$d' && python3 -I ../../lab/tools/read-options.py $b '$d/options.json' && python3 -I bench/run-pb.py $b '$d' --bundle $n${ADAPTER:+ --adapter $ADAPTER} --passes 2 --wait $wait && bash bench/smoke-pb.sh '$d' $runs series"
}
board_of() {   # the job's letter -> lab name, board, smoke wait, full wait, smoke timeout, full timeout
    case $1 in
      G) echo "nucleo-g474re stm32g474 10 20 3600 21600" ;;
      B) echo "nucleo-g0b1re stm32g0b1 20 40 3600 43200" ;;
      H) echo "nucleo-h723zg stm32h723 10 20 3600 21600" ;;
      N) echo "nrf5340dk nrf5340 10 20 3600 21600" ;;
      P) echo "pico2 rp2350 30 60 5400 86400" ;;
      D) echo "sam-d20-xpro samd20 20 60 3600 43200" ;;
      *) echo "" ;;
    esac
}
j=${1:?job}
if [ "$j" = PF38R ]; then
    # the Pico 2's rerun of whole images whose two passes disagreed in PF38 (the reviewer's OK of 2026-11-30, option
    # (b), as the timers cost PF32R): zero-write, every message, both passes, on the bundle 38 that PS38 wrote; the
    # records take these images from it whole (pbrecords.py --rerun). ADAPTER=a PLACES=p,q name them.
    a=${ADAPTER:?set ADAPTER to the configuration}; pl=${PLACES:?set PLACES to its placements, p,q}
    runs=$(( 2 * $(echo "$pl" | tr ',' '\n' | wc -l) ))
    d="$OUT/rp2350/PF38R"
    [ -f "$(MAN rp2350 38)" ] || { echo "no bundle 38 of rp2350 built in $W"; exit 2; }
    $BQ add pico2 --worktree "$W" --commit "$C" --cwd kinds/protobuf --timeout 7200 --writes 0 --ok "$OK" \
        --note "protobuf full PF38R: rerun of $a placements $pl, both passes ($runs runs)" \
        --expect "done: $runs runs, 0 without a file, 0 flash writes" --expect "series check: as expected" \
        --refuse "STOPPED" --refuse "NO RUN FILE" --refuse "FAIL" --refuse "FLASH WRITE" \
        -- bash -c "mkdir -p '$d' && python3 -I ../../lab/tools/read-options.py rp2350 '$d/options.json' && python3 -I bench/run-pb.py rp2350 '$d' --bundle 38 --adapter $a --place $pl --passes 2 --wait 60 && bash bench/smoke-pb.sh '$d' $runs series"
    exit 0
fi
set -- $(board_of "${j:0:1}")
[ $# = 6 ] || { echo "no job $j"; exit 2; }
n=${j:2}
case "${j:1:1}" in
  S) smoke "$j" "$1" "$2" "$n" "$3" "$5" ;;
  F) full "$j" "$1" "$2" "$n" "$4" "$6" ;;
  *) echo "no job $j"; exit 2 ;;
esac
