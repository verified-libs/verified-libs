#!/bin/bash
# The timers concurrency series' board jobs (lab/plans/2026-11-28-timers-step2-boards.md, section 4): enqueues
# ONE job given by its name, so that each job is enqueued only with the reviewer's OK. As
# kinds/pools-isr/enqueue.sh.
# Lab-run: the job queue (lab/tools/boardqueue.py) is in the lab's checkout (VL_LAB), not in this tree; a reader runs run-timers.py directly.
#   OK="who gave it" C=<series commit, 40 hex> bash kinds/timers/bench/enqueue.sh JOB     JOB e.g. GS
# Every job: worktree ~/vl-wt-timers-series at the series commit (detached, clean, built there with
# kinds/timers/bench/onebuild.sh); read-options.py first, into the job's run directory; then run-timers.py.
# Output ~/vl-wt-timers-runs/<board>/<job>/.
# A smoke (xS) writes the board's bundle 400 if it is not there (beside bundle 301; on the SAM D20 in its place)
# and runs, at N = 1 (--smoke): the two controls, the reference with interrupts off, one C configuration (NuttX)
# and one Rust configuration (embassy). The series jobs are added after the smoke: their waits and timeouts
# come from its measured rate, and the sweep at 100 pending (T7) is the owner's decision (2026-11-28: full on five
# boards, N = 1 only on the Pico 2; a rate run on each of the five first: xR).
set -eu
W=$HOME/vl-wt-timers-series
# the lab's pre-flight gate (2026-12-04): run only where lab/tools/preflight-gate.sh is, so a tree without it (the public one) runs as before
G="$(cd "$(dirname "$0")/../../.." && pwd)/lab/tools/preflight-gate.sh"; [ ! -f "$G" ] || bash "$G" "$W" "$(basename "$0")" ${NO_PREFLIGHT:+--no-preflight "$NO_PREFLIGHT"} || exit 3
C="${C:?set C to the series commit (40 hex digits)}"
BQ="python3 -I ${VL_LAB:-$HOME/vl-wt-kind-pools}/lab/tools/boardqueue.py"   # the lab's checkout (VL_LAB)
OUT=$HOME/vl-wt-timers-runs
OK="${OK:?set OK to who gave it}"
SMOKE=adapter_ref,adapter_broken_unmask,adapter_ref_primask,adapter_nuttx,adapter_embassy
job() {   # JOB LAB BOARD WRITES RUNS WAIT TIMEOUT EXTRA
    local j=$1 lab=$2 b=$3 w=$4 runs=$5 wait=$6 to=$7 extra=$8 d
    d="$OUT/$b/$j"
    local nowrite=()
    [ $w = 0 ] && nowrite=(--refuse "FLASH WRITE")
    $BQ add $lab --worktree $W --commit $C --cwd kinds/timers --timeout $to --writes $w --ok "$OK" --note "timers-isr $j" \
        --expect "done: $runs runs, 0 without a file, $w flash writes" --refuse "NOT CAUGHT" --refuse "STOPPED" \
        --refuse "NOT AS EXPECTED" --refuse "stopped at" --refuse "(within): FAIL" --refuse "(ours): FAIL" \
        "${nowrite[@]}" \
        -- bash -c "mkdir -p '$d' && python3 -I ../../lab/tools/read-options.py $b '$d/options.json' && python3 -I bench/run-timers.py $b '$d' --wait $wait $([ $w = 1 ] && echo --flash) $extra"
}
case "${1:?job}" in
  GS) job GS nucleo-g474re stm32g474 1 5 10 1500 "--smoke --adapter $SMOKE" ;;
  BS) job BS nucleo-g0b1re stm32g0b1 1 5 10 1500 "--smoke --adapter $SMOKE" ;;
  DS) job DS sam-d20-xpro  samd20    1 5 10 1500 "--smoke --adapter $SMOKE" ;;
  HS) job HS nucleo-h723zg stm32h723 1 5 10 1500 "--smoke --adapter $SMOKE" ;;
  NS) job NS nrf5340dk     nrf5340   1 5 10 1500 "--smoke --adapter $SMOKE" ;;
  PS) job PS pico2         rp2350    1 5 60 5000 "--smoke --adapter $SMOKE" ;;
  # the same smokes without a write, for a board that holds bundle 400 already (verified first, as every run)
  GS0) job GS0 nucleo-g474re stm32g474 0 5 10 1500 "--smoke --adapter $SMOKE" ;;
  BS0) job BS0 nucleo-g0b1re stm32g0b1 0 5 10 1500 "--smoke --adapter $SMOKE" ;;
  DS0) job DS0 sam-d20-xpro  samd20    0 5 10 1500 "--smoke --adapter $SMOKE" ;;
  HS0) job HS0 nucleo-h723zg stm32h723 0 5 10 1500 "--smoke --adapter $SMOKE" ;;
  NS0) job NS0 nrf5340dk     nrf5340   0 5 10 1500 "--smoke --adapter $SMOKE" ;;
  PS0) job PS0 pico2         rp2350    0 5 60 5000 "--smoke --adapter $SMOKE" ;;
  # the rate runs (decided 2026-11-28): the reference with interrupts off in series mode, zero-write, a short look
  GR) job GR nucleo-g474re stm32g474 0 1 10 10800 "--adapter adapter_ref_primask --poll 2" ;;
  BR) job BR nucleo-g0b1re stm32g0b1 0 1 10 10800 "--adapter adapter_ref_primask --poll 2" ;;
  DR) job DR sam-d20-xpro  samd20    0 1 10 10800 "--adapter adapter_ref_primask --poll 2" ;;
  HR) job HR nucleo-h723zg stm32h723 0 1 10 10800 "--adapter adapter_ref_primask --poll 2" ;;
  NR) job NR nrf5340dk     nrf5340   0 1 10 10800 "--adapter adapter_ref_primask --poll 2" ;;
  # the series (decided 2026-11-28): every image, zero-write; full on five boards, N = 1 only on the Pico 2.
  # Timeouts from the estimate (twice its upper end plus 30 min), to be tightened from the rate runs.
  H1) job H1 nucleo-h723zg stm32h723 0 13 10 9000  "" ;;
  G1) job G1 nucleo-g474re stm32g474 0 13 10 16200 "" ;;
  N1) job N1 nrf5340dk     nrf5340   0 13 10 30600 "" ;;
  B1) job B1 nucleo-g0b1re stm32g0b1 0 13 10 59400 "" ;;
  D1) job D1 sam-d20-xpro  samd20    0 13 10 88200 "" ;;
  P1) job P1 pico2         rp2350    0 13 60 19800 "--n1" ;;
  *) echo "no job $1"; exit 2 ;;
esac
