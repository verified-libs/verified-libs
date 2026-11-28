#!/bin/bash
# Build the timers kind's concurrency images and bundle(s) for one or more boards (build.py), in the toolchain
# image of benchmark version 2, as kinds/pools-isr/onebuild.sh does. Step 2a: no board is touched.
#   bash bench/onebuild.sh [BOARD...]      (default: the six boards)
# Environment: LIBS (default ~/vl-scratch/kind-timers-libs, fetched by ../fetch.sh).
# Output: build/b400/<board>/ (build.py), with build.json: the board, the commit (lab/tools/source-commit.sh),
# the toolchain image and the libraries' pins.
set -euo pipefail
cd "$(dirname "$0")/.."
export LC_ALL=C
boards=${*:-nrf5340 stm32g0b1 stm32g474 stm32h723 samd20 rp2350}
IMG=verified-libs/toolchain:2026-11-13
LIBS=${LIBS:-$HOME/vl-scratch/kind-timers-libs}
libs=$(LIBS="$LIBS" bash fetch.sh)
toolchain=$(podman run --rm "$IMG" cat /etc/verified-libs/toolchain.json)
commit=$(bash ../../lab/tools/source-commit.sh .)
mkdir -p build/b400
for b in $boards; do
    [ -d "../../firmware/common/$b" ] || { echo "unknown board $b" >&2; exit 2; }
    podman run --rm -v "$PWD/../..":/work:Z -v "$LIBS":/libs:ro,Z -w /work/kinds/timers "$IMG" \
        sh -c "make --no-print-directory LIBS=/libs build/zgen/ok build/nuttx_inc/arch >/dev/null && LIBS=/libs python3 -I bench/build.py $b" \
        > "build/b400/make-$b.log" 2>&1 \
        || { echo "$b: build failed, see build/b400/make-$b.log" >&2; tail -n 8 "build/b400/make-$b.log" >&2; exit 1; }
    tail -n 1 "build/b400/make-$b.log"
    jq -n --arg board "$b" --arg bench_commit "$commit" --arg img "$IMG" --argjson toolchain "$toolchain" \
        --arg libs "$libs" \
        '{board: $board, kind: "timers-isr", bench_commit: $bench_commit, toolchain_image: $img, toolchain: $toolchain,
          libs_pinned: ($libs | split("\n"))}' > "build/b400/$b/build.json"
done
