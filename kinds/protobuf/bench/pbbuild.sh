#!/bin/bash
# Build the Protocol Buffers kind's board images (onepb.py) for one or more boards, in the toolchain image of the kind
# (verified-libs/toolchain:2026-11-29), as kinds/timers/bench/costbuild.sh does it (lab/plans/2026-11-29-protobuf-kind.md,
# step B). No board is touched.
#   bash bench/pbbuild.sh sizes [BOARD...]   every configuration once, at the largest placement (pbslots.py assign)
#   bash bench/pbbuild.sh table [BOARD...]   the images of ../slots.txt, the bundles, and sizes-p1.json
# Environment: BUNDLE=N[,N...] (table: only these bundles); LIBS (default ~/vl-scratch/kind-protobuf-libs, fetched by
#   ../fetch.sh and ../fetch-py.sh, the Rust crates vendored into LIBS/vendor).
# The generated code: gen/gen-all.sh into build/gen first, in the same image (its gen.sha256 goes into every record).
# Output: build/p1/<board>/ (onepb.py), with build.json: the board, the commit (lab/tools/source-commit.sh), the
#   toolchain image and the libraries' pins.
set -euo pipefail
cd "$(dirname "$0")/.."
export LC_ALL=C
mode=${1:-}; shift || true
case "$mode" in table|sizes) ;; *) sed -n '2,12p' "$0" >&2; exit 2 ;; esac
boards=${*:-nrf5340 stm32g0b1 stm32g474 stm32h723 samd20 rp2350}
IMG=verified-libs/toolchain:2026-11-29
LIBS=${LIBS:-$HOME/vl-scratch/kind-protobuf-libs}
libs=$(LIBS="$LIBS" bash fetch.sh)
toolchain=$(podman run --rm "$IMG" cat /etc/verified-libs/toolchain.json)
commit=$(bash ../../lab/tools/source-commit.sh .)
mkdir -p build/gen
podman run --rm --network none -v "$PWD":/k:ro,Z -v "$LIBS":/libs:ro,Z -v "$PWD/build/gen":/o:Z "$IMG" \
    sh /k/gen/gen-all.sh /o > build/gen/gen.log 2>&1 || { echo "gen-all failed, see build/gen/gen.log" >&2; exit 1; }
tail -n 1 build/gen/gen.log
for b in $boards; do
    [ -d "../../firmware/common/$b" ] || { echo "unknown board $b" >&2; exit 2; }
    opt=""
    [ "$mode" != table ] || [ -z "${BUNDLE:-}" ] || opt="--bundle $BUNDLE"
    mkdir -p "build/p1/$b"
    podman run --rm --network none -v "$PWD/../..":/work:Z -v "$LIBS":/libs:ro,Z -w /work/kinds/protobuf "$IMG" \
        sh -c "LIBS=/libs PBGEN=/work/kinds/protobuf/build/gen python3 -I bench/onepb.py $mode $b $opt" \
        > "build/p1/$b/make-$mode.log" 2>&1 \
        || { echo "$b: build failed, see build/p1/$b/make-$mode.log" >&2; tail -n 12 "build/p1/$b/make-$mode.log" >&2; exit 1; }
    tail -n 1 "build/p1/$b/make-$mode.log"
    jq -n --arg board "$b" --arg bench_commit "$commit" --arg img "$IMG" --argjson toolchain "$toolchain" \
        --arg libs "$libs" --arg gen "$(sha256sum build/gen/gen.sha256 | cut -d' ' -f1)" \
        '{board: $board, kind: "protobuf", bench_commit: $bench_commit, toolchain_image: $img, toolchain: $toolchain,
          libs_pinned: ($libs | split("\n")), gen_sha256: $gen}' > "build/p1/$b/build.json"
done
