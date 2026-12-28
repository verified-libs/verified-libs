#!/bin/bash
# Repeat our software-timers results (the interrupt sweep, bundle 400) on your own board, with one command. As
# the pools kind's kinds/pools/repeat.sh, for the timers concurrency series.
#
#   kinds/timers/repeat.sh                 quick: five images (our two controls, our reference with interrupts
#                                          off, the first C and the first Rust library of the board's bundle:
#                                          bench/smokelist.py) at 1 pending alarm, the cache off and on: about a
#                                          minute on five boards, up to about 40 minutes on the Pico 2
#   kinds/timers/repeat.sh --level full    every image of the board, as our series: 1, 10 and 100 pending alarms
#                                          (on the Pico 2: 1 only, as our series there); the time our series took
#                                          on the board is printed before it starts
#   kinds/timers/repeat.sh --board pico2   choose a board when more than one is connected (names as in
#                                          ../../repeat.sh)
#   kinds/timers/repeat.sh --out DIR       where the results go (default ~/verified-libs-repeat/timers-BOARD-TIME)
#   kinds/timers/repeat.sh --check         only check the tools and find the board
#   kinds/timers/repeat.sh --build-only B  only build bundle 400 of board directory B (rp2350, stm32g474 ...), no
#                                          board needed: prints the commit the build records
#
# What it does: finds the board as ../../repeat.sh --check does; builds bundle 400 of this tree in the toolchain
# image (bench/onebuild.sh; the libraries are fetched once at their pins, libs.lock, into build/libs); reads the
# board's option registers, zero-write (lab/tools/read-options.py: every record carries them); writes the bundle
# and our boot stub to the board if they are not on it, and runs its images (bench/run-timers.py --flash --boot);
# makes records of the runs (bench/records.py) and compares them with ours under records/timers-isr/400
# (bench/timerscompare.py: per configuration and scenario the class, the sweep and every judged verdict; what was
# observed outside a library's documentation is reported, not compared); packs everything into one archive to
# send us (site/content/reproduce.md).
# In a tree exported from our repository (no git history, EXPORTED_FROM), the images are built and run from a copy
# of the sources under OUT/src/<commit> whose COMMIT file holds the exported commit (lab/tools/source-commit.sh
# reads it), as ../pools/repeat.sh does. In a git checkout everything happens in this tree, at its HEAD.
#
# Needs: Linux, git, podman, jq, python3, probe-rs 0.32 (OpenOCD 0.12 for the SAM D20) and the toolchain image
# verified-libs/toolchain:2026-11-13, as ../../repeat.sh. Flash: at most two writes, the bundle (28 to 31 units of
# 4 KB) and our boot stub (one unit), each only if it is not on the board already; at the start of the flash and
# after it, so a board's other programs there are overwritten. Reading the option registers writes nothing.
set -uo pipefail
KIND=$(cd "$(dirname "$0")" && pwd)
REPO=$(cd "$KIND/../.." && pwd)
LEVEL=quick; BOARD=; OUT=; CHECK_ONLY=0; BUILD_ONLY=
while [ $# -gt 0 ]; do
    case $1 in
        --level) LEVEL=$2; shift ;;
        --board) BOARD=$2; shift ;;
        --out) OUT=$2; shift ;;
        --check) CHECK_ONLY=1 ;;
        --build-only) BUILD_ONLY=$2; shift ;;
        -h|--help) sed -n '2,34p' "$0"; exit 0 ;;
        *) echo "unknown argument $1 (--help)" >&2; exit 2 ;;
    esac
    shift
done
case $LEVEL in quick|full) ;; *) echo "--level quick|full" >&2; exit 2 ;; esac
say() { printf '%s\n' "$*"; }
die() { printf 'kinds/timers/repeat.sh: %s\n' "$*" >&2; exit 2; }

src_kind() {   # the kind's directory to build and run in, printed (see the head of this file)
    local c w
    if [ ! -f "$REPO/EXPORTED_FROM" ]; then echo "$KIND"; return; fi
    c=$(cut -c1-12 "$REPO/EXPORTED_FROM"); w=$OUT/src/$c
    if [ ! -d "$w" ]; then
        mkdir -p "$w" && cp -a "$REPO/kinds" "$REPO/firmware" "$REPO/lab" "$w/" || die "could not copy the sources to $w"
        rm -rf "${w:?}/kinds/timers/build"
        echo "$c" > "$w/COMMIT"
    fi
    echo "$w/kinds/timers"
}

drop_src() {   # the copies of the sources (src_kind), with their libraries and images: not for the archive
    local c
    for c in "$OUT"/src/*; do
        [ -d "$c" ] && [ -f "$c/COMMIT" ] && rm -rf "${c:?}"
    done
    rmdir "$OUT/src" 2>/dev/null
    return 0
}

build() {   # SRC FWB LOG: bundle 400 of board directory FWB
    ( cd "$1" && LIBS=$1/build/libs bash bench/onebuild.sh "$2" ) > "$3" 2>&1
}

if [ -n "$BUILD_ONLY" ]; then   # the build step alone, without a board
    [ -d "$REPO/firmware/common/$BUILD_ONLY" ] || die "--build-only: no board directory $BUILD_ONLY"
    OUT=${OUT:-$HOME/verified-libs-repeat/timers-build-$BUILD_ONLY-$(date -u +%Y%m%dT%H%M%SZ)}
    mkdir -p "$OUT/logs" && OUT=$(cd "$OUT" && pwd)
    SRC=$(src_kind) || exit 2
    build "$SRC" "$BUILD_ONLY" "$OUT/logs/build.log" || die "the build failed ($OUT/logs/build.log)"
    say "build: $BUILD_ONLY, bundle 400, commit $(jq -r .bench_commit "$SRC/build/b400/$BUILD_ONLY/build.json"), in $SRC"
    exit 0
fi

# the board, its probe and the tools: as the repository's repeat.sh finds them
found=$(bash "$REPO/repeat.sh" --check --only stress ${BOARD:+--board "$BOARD"}) || exit 2
line=$(grep -m1 '^board: ' <<<"$found")
BOARD=$(sed -n 's/^board: \([^ ]*\) (probe \([^)]*\)).*/\1/p' <<<"$line")
PROBE=$(sed -n 's/^board: \([^ ]*\) (probe \([^)]*\)).*/\2/p' <<<"$line")
[ -n "$BOARD" ] && [ -n "$PROBE" ] || die "no board found: $found"
case $BOARD in
    nrf5340dk) FWB=nrf5340 ;; nucleo-g0b1re) FWB=stm32g0b1 ;; nucleo-g474re) FWB=stm32g474 ;;
    nucleo-h723zg) FWB=stm32h723 ;; sam-d20-xpro) FWB=samd20 ;; pico2) FWB=rp2350 ;;
esac
ours=$REPO/records/timers-isr/400/$FWB
ls "$ours"/*.json >/dev/null 2>&1 || die "no timers records of ours for $BOARD (records/timers-isr/400/$FWB)"
took=$(jq -s '[.[].seconds] | add / 60 | floor' "$ours"/*.json)
say "board: $BOARD (probe $PROBE), level $LEVEL, timers kind; our series took about $took minutes on this board"
[ "$CHECK_ONLY" = 1 ] && { say "tools and board OK"; exit 0; }

STAMP=$(date -u +%Y%m%dT%H%M%SZ)
OUT=${OUT:-$HOME/verified-libs-repeat/timers-$BOARD-$STAMP}
mkdir -p "$OUT/logs" && OUT=$(cd "$OUT" && pwd)
: > "$OUT/summary.txt"
note() { say "$*"; printf '%s\n' "$*" >> "$OUT/summary.txt"; }
note "verified-libs repeat, timers kind, on $BOARD, level $LEVEL, $STAMP; from $(git -C "$REPO" rev-parse --short=12 HEAD 2>/dev/null || cut -c1-12 "$REPO/EXPORTED_FROM" 2>/dev/null || echo unknown)$([ -f "$REPO/RELEASE" ] && awk '$1 == "tools" {printf ", a release on %s (the ground of each record: its ledger, records/ledger/libs)", $2}' "$REPO/RELEASE")"

say "building bundle 400 (once: fetching the pinned libraries) ..."
SRC=$(src_kind) || exit 2
build "$SRC" "$FWB" "$OUT/logs/build.log" || { note "FAILED: the build (logs/build.log)"; drop_src; exit 1; }
# the mode of the run: the quick level is a smoke (1 pending alarm, five images); the full level is the board's
# series (on the Pico 2 at 1 pending alarm, as ours there)
if [ "$LEVEL" = quick ]; then
    SMOKE=$(python3 -I "$KIND/bench/smokelist.py" "$FWB" 2> "$OUT/logs/smokelist.log") \
        || { note "FAILED: the quick level's list of images (logs/smokelist.log)"; drop_src; exit 1; }
    while read -r l; do note "$l"; done < "$OUT/logs/smokelist.log"
    MODE="--smoke --adapter $SMOKE"; PART=--part
elif [ "$FWB" = rp2350 ]; then MODE=--n1; PART=
else MODE=; PART=; fi
mkdir -p "$OUT/runs"
say "reading the board's option registers (zero-write) ..."
locked=; [ -d "$HOME/vl-dev" ] || locked=1
env PROBE="$PROBE" ${locked:+VL_BOARD_LOCKED=1} python3 -I "$REPO/lab/tools/read-options.py" "$FWB" "$OUT/runs/options.json" \
    > "$OUT/logs/options.log" 2>&1 \
    || { note "FAILED: the option registers could not be read (logs/options.log)"; drop_src; exit 1; }
say "running ($LEVEL level); the bundle and our boot stub are written if they are not on the board ..."
( cd "$SRC" && env PROBE="$PROBE" ${locked:+VL_BOARD_LOCKED=1} python3 bench/run-timers.py "$FWB" "$OUT/runs" --flash --boot $MODE ) \
    > "$OUT/logs/run.log" 2>&1
rc=$?
python3 -I "$KIND/bench/records.py" --out "$OUT/records" --images "$SRC/build/b400" "$OUT/runs" > "$OUT/logs/records.log" 2>&1
if [ $rc -ne 0 ] || ! ls "$OUT/records/400/$FWB"/*.json >/dev/null 2>&1; then
    note "FAILED (run-timers.py exit $rc: 1 a run without a result, 2 probe or board; logs/run.log, logs/records.log)"
else
    note "runs: $(grep -o '[0-9]* runs, .* flash writes' "$OUT/runs/run.log" | tail -n 1); $(tail -n 1 "$OUT/logs/records.log")"
    python3 -I "$KIND/bench/timerscompare.py" $PART "$ours" "$OUT/records/400/$FWB" > "$OUT/compare.txt" 2>&1
    case $? in 0) note "same as ours ($(sed -n 2p "$OUT/compare.txt"))" ;;
               1) note "DIFFERS from ours, see compare.txt" ;;
               *) note "could not be compared, see compare.txt" ;; esac
fi
{
    echo "board: $BOARD ($FWB)"; echo "probe: $PROBE"
    echo "host: $(uname -srm)"; echo "podman: $(podman --version)"
    [ "$FWB" = samd20 ] && echo "openocd: $(openocd --version 2>&1 | head -1)" || echo "probe-rs: $(probe-rs --version 2>/dev/null | head -1)"
    echo "Fill in: board revision printed on the board, how the board was powered, anything changed:"
} > "$OUT/info.txt"
drop_src
tar -czf "$OUT.tar.gz" -C "$(dirname "$OUT")" "$(basename "$OUT")"
say ""
cat "$OUT/summary.txt"
say ""
say "Everything is in $OUT.tar.gz. Add the board revision to info.txt"
say "if you can, and send it to contact@verified-libs.org (site/content/reproduce.md)."
grep -q "FAILED\|DIFFERS\|could not" "$OUT/summary.txt" && exit 1
exit 0
