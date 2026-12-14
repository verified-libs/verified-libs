#!/bin/bash
# The timers cost series' board jobs (lab/plans/2026-11-28-timers-cost.md, sections 4 and 5): enqueues ONE job given
# by its name, so that each job is enqueued only with the reviewer's OK. As enqueue.sh for the concurrency series.
# Lab-run: the job queue (lab/tools/boardqueue.py) is in the lab's checkout (VL_LAB), not in this tree; a reader runs run-cost.py directly.
#   OK="who gave it" C=<series commit, 40 hex> bash kinds/timers/bench/enqueue-cost.sh JOB      JOB e.g. GC0S
# Every job: worktree ~/vl-wt-timers-cost-series at the series commit (detached, clean, built there with
# kinds/timers/bench/costbuild.sh table); read-options.py first, into the job's run directory; then run-cost.py.
# Output ~/vl-wt-timers-cost-runs/<board>/<job>/.
# The first smoke (GC0S, the reviewer's B, done 2026-11-28): the NUCLEO-G474RE's bundle 256 written (one write, 101
# units), then every configuration in it at placement 0, N = 1 (--smoke), both passes; checked after with
# bench/smoke-cost.sh.
set -eu
W=$HOME/vl-wt-timers-cost-series
# the lab's pre-flight gate (2026-12-04): run only where lab/tools/preflight-gate.sh is, so a tree without it (the public one) runs as before
G="$(cd "$(dirname "$0")/../../.." && pwd)/lab/tools/preflight-gate.sh"; [ ! -f "$G" ] || bash "$G" "$W" "$(basename "$0")" ${NO_PREFLIGHT:+--no-preflight "$NO_PREFLIGHT"} || exit 3
C="${C:?set C to the series commit (40 hex digits)}"
BQ="python3 -I ${VL_LAB:-$HOME/vl-wt-kind-pools}/lab/tools/boardqueue.py"   # the lab's checkout (VL_LAB)
OUT=$HOME/vl-wt-timers-cost-runs
OK="${OK:?set OK to who gave it}"
job() {   # JOB LAB BOARD WRITES RUNS WAIT TIMEOUT RUNNER-ARGS AFTER EXPECT2
    local j=$1 lab=$2 b=$3 w=$4 runs=$5 wait=$6 to=$7 extra=$8 after=$9 exp2=${10} d
    d="$OUT/$b/$j"
    local nowrite=() more=()
    [ $w = 0 ] && nowrite=(--refuse "FLASH WRITE")
    [ -n "$exp2" ] && more=(--expect "$exp2")
    $BQ add $lab --worktree $W --commit $C --cwd kinds/timers --timeout $to --writes $w --ok "$OK" --note "timers cost $j" \
        --expect "done: $runs runs, 0 without a file, [01] flash writes" "${more[@]}" --refuse "STOPPED" --refuse "NO RUN FILE" \
        --refuse "FAIL" "${nowrite[@]}" \
        -- bash -c "mkdir -p '$d' && python3 -I ../../lab/tools/read-options.py $b '$d/options.json' && python3 -I bench/run-cost.py $b '$d' --wait $wait $([ $w = 1 ] && echo --flash) $extra $after"
}
# Per bundle, two jobs (the reviewer's OKs of 2026-11-29, at the series commit 287f9a9):
#   <B>S<N>  the bundle written if it is not on the board (one write), then a smoke on it: the first placement of
#            every configuration in it, --smoke, one pass; checked by bench/smoke-cost.sh in the same job
#   <B>F<N>  the full run of the bundle, zero-write: every image, N = 1, 10 and 100, passes 1 and 2
# <B>: G NUCLEO-G474RE, B NUCLEO-G0B1RE, H NUCLEO-H723ZG, N nRF5340 DK, D SAM D20, P Pico 2. A write job holds the
# queue's write lock (exclusive on the Pico 2) for the job only: the full runs are separate so that they do not hold it.
MAN() { echo "$W/kinds/timers/build/c1/$1/bundle$2.json"; }
smoke() {   # JOB LAB BOARD BUNDLE WAIT TIMEOUT
    local m set k s
    m=$(MAN $3 $4); [ -f "$m" ] || { echo "no bundle $4 of $3 built in $W"; exit 2; }
    set=$(jq -r '[.images | group_by(.adapter)[] | min_by(.place).place] | unique | map(tostring) | join(",")' "$m")
    k=$(jq '[.images[].adapter] | unique | length' "$m")
    s=$(jq --arg set ",$set," '[.images[] | . as $i | select($set | contains("," + ($i.place | tostring) + ","))] | length' "$m")
    job "$1" "$2" "$3" 1 "$s" "$5" "$6" "--bundle $4 --smoke --place $set" "&& bash bench/smoke-cost.sh '$OUT/$3/$1' $k" "smoke check: as expected"
}
full() {    # JOB LAB BOARD BUNDLE WAIT TIMEOUT
    local m n
    m=$(MAN $3 $4); [ -f "$m" ] || { echo "no bundle $4 of $3 built in $W"; exit 2; }
    n=$(jq '.images | length' "$m")
    job "$1" "$2" "$3" 0 $((2 * n)) "$5" "$6" "--bundle $4 --passes 2" "" ""
}
case "${1:?job}" in
  GC0S) job GC0S nucleo-g474re stm32g474 1 8 10 1800 "--bundle 256 --smoke --place 0 --passes 2" "" "" ;;
  GF256) full GF256 nucleo-g474re stm32g474 256 20 21600 ;;
  GS257) smoke GS257 nucleo-g474re stm32g474 257 10 1800 ;;  GF257) full GF257 nucleo-g474re stm32g474 257 20 21600 ;;
  GS258) smoke GS258 nucleo-g474re stm32g474 258 10 1800 ;;  GF258) full GF258 nucleo-g474re stm32g474 258 20 21600 ;;
  HS128) smoke HS128 nucleo-h723zg stm32h723 128 10 1800 ;;  HF128) full HF128 nucleo-h723zg stm32h723 128 20 21600 ;;
  HS129) smoke HS129 nucleo-h723zg stm32h723 129 10 1800 ;;  HF129) full HF129 nucleo-h723zg stm32h723 129 20 21600 ;;
  NS128) smoke NS128 nrf5340dk     nrf5340   128 10 1800 ;;  NF128) full NF128 nrf5340dk     nrf5340   128 20 21600 ;;
  NS129) smoke NS129 nrf5340dk     nrf5340   129 10 1800 ;;  NF129) full NF129 nrf5340dk     nrf5340   129 20 21600 ;;
  BS256) smoke BS256 nucleo-g0b1re stm32g0b1 256 20 3600 ;;  BF256) full BF256 nucleo-g0b1re stm32g0b1 256 40 43200 ;;
  BS257) smoke BS257 nucleo-g0b1re stm32g0b1 257 20 3600 ;;  BF257) full BF257 nucleo-g0b1re stm32g0b1 257 40 43200 ;;
  BS258) smoke BS258 nucleo-g0b1re stm32g0b1 258 20 3600 ;;  BF258) full BF258 nucleo-g0b1re stm32g0b1 258 40 43200 ;;
  DS51[2-7]) smoke "$1" sam-d20-xpro samd20 "${1#DS}" 20 3600 ;;
  DF51[2-7]) full "$1" sam-d20-xpro samd20 "${1#DF}" 60 43200 ;;
  PS32) smoke PS32 pico2 rp2350 32 30 5400 ;;  PF32) full PF32 pico2 rp2350 32 60 86400 ;;
  # the Pico 2's rerun of the configurations PF32 gave no run file for (the reviewer's OK of 2026-11-29, option (a)):
  # zero-write, both passes, --wait 480, through the wrapper beside the run directories that raises the longest wait
  # before a read to 1200 s (wrap-max-wait.py, copied into the job's directory). ADAPTERS=a,b names them.
  PF32R)
    a=${ADAPTERS:?set ADAPTERS to the configurations to rerun}
    n=$(jq --arg a ",$a," '[.images[] | . as $i | select($a | contains("," + $i.adapter + ","))] | length' "$(MAN rp2350 32)")
    d="$OUT/rp2350/PF32R"
    $BQ add pico2 --worktree $W --commit $C --cwd kinds/timers --timeout 43200 --writes 0 --ok "$OK" \
        --note "timers cost PF32R: rerun of $a, wait limit 1200 s through wrap-max-wait.py (run-cost.py unchanged)" \
        --expect "done: $((2 * n)) runs, 0 without a file, 0 flash writes" --expect "wrap-max-wait.py: the longest wait" \
        --refuse "STOPPED" --refuse "NO RUN FILE" --refuse "FAIL" --refuse "FLASH WRITE" \
        -- bash -c "mkdir -p '$d' && cp '$OUT/rp2350/wrap-max-wait.py' '$d/' && python3 -I ../../lab/tools/read-options.py rp2350 '$d/options.json' && python3 -I '$d/wrap-max-wait.py' bench/run-cost.py rp2350 '$d' --bundle 32 --passes 2 --wait 480 --adapter $a"
    ;;
  *) echo "no job $1"; exit 2 ;;
esac
