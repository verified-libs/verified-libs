#!/bin/bash
# The ring-buffer library update's benchmark jobs (lab/plans/2026-12-01-rb-campaign-plan.md, section 5; the reviewer's
# OK of 2026-12-01, point 5): per board and bundle that holds a changed image (rigtorp segment 5, polycratia segment 6,
# heapless segment 16), a smoke job that writes the bundle once and runs its first image, then the full run of the
# changed configurations, two passes, no write. The Pico 2's bundle is written in parts by lab/tools/pico2-write.py
# (alone, under the exclusive write lock), as for pxq 1.7.0. Enqueues one board's jobs:
#   OK="who gave it" bash lab/tools/rb-update-enqueue.sh BOARD     BOARD: stm32g474 stm32g0b1 stm32h723 nrf5340 rp2350 samd20
# Worktree ~/vl-wt-rb-series at the series commit (built there: onebuild.sh table, BUNDLE= the bundles below).
# Output ~/lab-runs/rbupd/<board>/b<N>[-smoke]/.
set -eu
W=${W:-$HOME/vl-wt-rb-series}
# the lab's pre-flight gate (2026-12-04): run only where lab/tools/preflight-gate.sh is, so a tree without it (the public one) runs as before
G="$(dirname "$0")/preflight-gate.sh"; [ ! -f "$G" ] || bash "$G" "$W" "$(basename "$0")" ${NO_PREFLIGHT:+--no-preflight "$NO_PREFLIGHT"} || exit 3
C=$(git -C "$W" rev-parse HEAD)
[ -z "$(git -C "$W" status --porcelain)" ] || { echo "$W is not clean"; exit 2; }
BQ="python3 -I $HOME/vl-wt-kind-pools/lab/tools/boardqueue.py"
OUT=$HOME/lab-runs/rbupd
OK="${OK:?set OK to who gave it}"
b=${1:?board}
case $b in
  stm32g474) lab=nucleo-g474re; jobs="2:adapter_rigtorp 3:adapter_polycratia 8:adapter_heapless" ;;
  stm32g0b1) lab=nucleo-g0b1re; jobs="2:adapter_rigtorp 3:adapter_polycratia 8:adapter_heapless" ;;
  stm32h723) lab=nucleo-h723zg; jobs="1:adapter_rigtorp,adapter_polycratia 4:adapter_heapless" ;;
  nrf5340)   lab=nrf5340dk;     jobs="1:adapter_rigtorp,adapter_polycratia 4:adapter_heapless" ;;
  rp2350)    lab=pico2;         jobs="0:adapter_rigtorp,adapter_polycratia 1:adapter_heapless" ;;
  samd20)    lab=sam-d20-xpro;  jobs="5:adapter_rigtorp 6:adapter_polycratia 16:adapter_heapless" ;;
  *) echo "no board $b"; exit 2 ;;
esac
opts=../../lab/tools/read-options.py
for j in $jobs; do
    n=${j%%:*}; a=${j#*:}
    [ -f "$W/firmware/nrf5340-rb-bench/build/v2/$b/bundle$n.elf" ] || { echo "no bundle $n of $b built in $W"; exit 2; }
    na=$(echo "$a" | tr ',' '\n' | grep -c .)
    full=$(( na * 8 * 2 ))   # eight placements per configuration, two passes
    ds=$OUT/$b/b$n-smoke; df=$OUT/$b/b$n
    if [ $b = rp2350 ]; then
        $BQ add $lab --worktree "$W" --commit "$C" --cwd firmware/nrf5340-rb-bench --timeout 3600 --writes 1 --ok "$OK" \
            --note "rbupd $b bundle $n smoke (write in parts)" \
            --expect "bundle $n: FLASH WRITE 1 of this run" --expect "done: 1 runs, 0 without a file, 0 flash writes" \
            --refuse "errors [1-9]" --refuse "NOT on the board" --refuse "stopped" \
            -- bash -c "mkdir -p '$ds' && python3 -I $opts $b '$ds/options.json' && python3 -I ../../lab/tools/pico2-write.py build/v2/$b/bundle$n.elf && python3 run-one.py $b '$ds' --bundle $n --adapter $a --only 1"
    else
        $BQ add $lab --worktree "$W" --commit "$C" --cwd firmware/nrf5340-rb-bench --timeout 3600 --writes 1 --ok "$OK" \
            --note "rbupd $b bundle $n smoke" \
            --expect "done: 1 runs, 0 without a file, 1 flash writes" --refuse "errors [1-9]" \
            -- bash -c "mkdir -p '$ds' && python3 -I $opts $b '$ds/options.json' && python3 run-one.py $b '$ds' --bundle $n --flash --adapter $a --only 1"
    fi
    $BQ add $lab --worktree "$W" --commit "$C" --cwd firmware/nrf5340-rb-bench --timeout 7200 --writes 0 --ok "$OK" \
        --note "rbupd $b bundle $n" \
        --expect "done: $full runs, 0 without a file, 0 flash writes" --refuse "errors [1-9]" --refuse "FLASH WRITE" \
        -- bash -c "mkdir -p '$df' && python3 -I $opts $b '$df/options.json' && python3 run-one.py $b '$df' --bundle $n --adapter $a --passes 2"
done
