#!/bin/bash
# Build the timers kind's one-context images (onetimer.py) for one or more boards, in the toolchain image of
# benchmark version 2, as kinds/pools/bench/onebuild.sh does (lab/plans/2026-11-28-timers-cost.md, step A). No
# board is touched.
#   bash bench/costbuild.sh sizes [BOARD...]   every configuration once, at the largest placement (timerslots.py)
#   bash bench/costbuild.sh table [BOARD...]   the images of ../slots.txt, the bundles, and sizes-c1.json
# Environment: BUNDLE=N[,N...] (table: only these bundles); LIBS (default ~/vl-scratch/kind-timers-libs, fetched
#   by ../fetch.sh).
# Output: build/c1/<board>/ (onetimer.py), with build.json: the board, the commit (lab/tools/source-commit.sh), the
#   toolchain image and the libraries' pins.
set -euo pipefail
cd "$(dirname "$0")/.."
export LC_ALL=C
mode=${1:-}; shift || true
case "$mode" in table|sizes) ;; *) sed -n '2,11p' "$0" >&2; exit 2 ;; esac
boards=${*:-nrf5340 stm32g0b1 stm32g474 stm32h723 samd20 rp2350}
IMG=verified-libs/toolchain:2026-11-13
LIBS=${LIBS:-$HOME/vl-scratch/kind-timers-libs}
libs=$(LIBS="$LIBS" bash fetch.sh)
toolchain=$(podman run --rm "$IMG" cat /etc/verified-libs/toolchain.json)
commit=$(bash ../../lab/tools/source-commit.sh .)
for b in $boards; do
    [ -d "../../firmware/common/$b" ] || { echo "unknown board $b" >&2; exit 2; }
    opt=""
    [ "$mode" != table ] || [ -z "${BUNDLE:-}" ] || opt="--bundle $BUNDLE"
    mkdir -p "build/c1/$b"
    podman run --rm -v "$PWD/../..":/work:Z -v "$LIBS":/libs:ro,Z -w /work/kinds/timers "$IMG" \
        sh -c "make --no-print-directory LIBS=/libs build/zgen/ok build/nuttx_inc/arch >/dev/null && LIBS=/libs python3 -I bench/onetimer.py $mode $b $opt" \
        > "build/c1/$b/make-$mode.log" 2>&1 \
        || { echo "$b: build failed, see build/c1/$b/make-$mode.log" >&2; tail -n 8 "build/c1/$b/make-$mode.log" >&2; exit 1; }
    tail -n 1 "build/c1/$b/make-$mode.log"
    jq -n --arg board "$b" --arg bench_commit "$commit" --arg img "$IMG" --argjson toolchain "$toolchain" \
        --arg libs "$libs" \
        '{board: $board, kind: "timers", bench_commit: $bench_commit, toolchain_image: $img, toolchain: $toolchain,
          libs_pinned: ($libs | split("\n"))}' > "build/c1/$b/build.json"
done
