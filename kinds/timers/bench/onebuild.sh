#!/bin/bash
# Build the timers kind's concurrency images and bundle(s) for one or more boards (build.py), in the toolchain
# image of benchmark version 2, as kinds/pools-isr/onebuild.sh does. Step 2a: no board is touched.
#   bash bench/onebuild.sh [BOARD...]      (default: the six boards; with BUNDLE, the boards that have that bundle)
# Environment: LIBS (default ~/vl-scratch/kind-timers-libs, fetched by ../fetch.sh); BUNDLE (default 400; 401: the
#   SAM D20's second bundle, isr-slots.txt; the reviewer, 2026-12-17).
# Output: build/b<BUNDLE>/<board>/ (build.py), with build.json: the board, the commit (lab/tools/source-commit.sh),
# the toolchain image and the libraries' pins.
set -euo pipefail
cd "$(dirname "$0")/.."
export LC_ALL=C
BUNDLE=${BUNDLE:-400}
if [ "$BUNDLE" = 400 ]; then boards=${*:-nrf5340 stm32g0b1 stm32g474 stm32h723 samd20 rp2350}
else boards=${*:-$(awk -v n="$BUNDLE" '!/^#/ && $3 == n {print $2}' isr-slots.txt | sort -u | tr '\n' ' ')}; fi
IMG=verified-libs/toolchain:2026-11-13
LIBS=${LIBS:-$HOME/vl-scratch/kind-timers-libs}
libs=$(LIBS="$LIBS" bash fetch.sh)
toolchain=$(podman run --rm "$IMG" cat /etc/verified-libs/toolchain.json)
commit=$(bash ../../lab/tools/source-commit.sh .)
mkdir -p "build/b$BUNDLE"
# --bundle only for another bundle than 400: the call for 400 stays the one an older build.py takes
[ "$BUNDLE" = 400 ] && BARG= || BARG="--bundle $BUNDLE"
for b in $boards; do
    [ -d "../../firmware/common/$b" ] || { echo "unknown board $b" >&2; exit 2; }
    podman run --rm -v "$PWD/../..":/work:Z -v "$LIBS":/libs:ro,Z -w /work/kinds/timers "$IMG" \
        sh -c "make --no-print-directory LIBS=/libs gen >/dev/null && LIBS=/libs python3 -I bench/build.py $BARG $b" \
        > "build/b$BUNDLE/make-$b.log" 2>&1 \
        || { echo "$b: build failed, see build/b$BUNDLE/make-$b.log" >&2; tail -n 8 "build/b$BUNDLE/make-$b.log" >&2; exit 1; }
    tail -n 1 "build/b$BUNDLE/make-$b.log"
    jq -n --arg board "$b" --arg bench_commit "$commit" --arg img "$IMG" --argjson toolchain "$toolchain" \
        --arg libs "$libs" \
        '{board: $board, kind: "timers-isr", bench_commit: $bench_commit, toolchain_image: $img, toolchain: $toolchain,
          libs_pinned: ($libs | split("\n"))}' > "build/b$BUNDLE/$b/build.json"
done
