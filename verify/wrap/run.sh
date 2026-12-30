#!/bin/bash
# Build and run the index wrap and configuration check (wrap.cpp) in the toolchain container (podman --network none):
# downloaded code runs only there. The library sources are a fetch-libs.sh checkout at the pins of libs.lock
# (BENCHSRC, read only), copied by verify/contract/hostify.py so that the Cortex-M interrupt masking becomes
# host_irq.h's flag, as in the contract check.
# One build and one run per library (tools-v1.20.0; the sets are gone): the controls (mutants.c, every build) and that
# library's configurations: verify/wrap/units/<lib>.sh (its compile lines) and verify/wrap/units/<lib>.inc (its
# registrations), both on the library's branch, so a tree of the tools and one library checks that library alone.
# A Rust library is the unit rust-<lib>, its crate verify/wrap/rust/<lib>/ on its branch, with the Rust controls beside
# the others (verify/wrap/rust/common.rs, rust_grid.c); plain runs only: ASan does not instrument Rust code. With
# WITH_HELD=1 also each held unit verify/wrap/held/set<N>/ (an embargo path), and the held control in every build.
# Usage: bash run.sh [UNIT ...]   (default: every unit of the tree, in name order; a unit is a library's branch name
#   after lib/, "rust-<lib>", "rust" for every Rust unit of the tree, or "held-set<N>")
# Environment: OUT (default $BUILD/logs): one log per unit, OUT/<unit>.log; RB_SLOTS (default 128, the benchmark
#   adapters' size), WITH_HELD=1, FLAVOUR (plain: -O2, the full run; asan: -O1 with ASan and UBSan, run with
#   WRAP_FAST=1, which stops after 2^16: the sanitizer run, a kind of its own, wrap.cpp's header), BUILD (under
#   ~/vl-scratch), ARCH (x86_64, or i386: -m32, in the image with the 32-bit libraries), WRAP_JOBS, IMG.
# Each log becomes its unit's results file with results.py (see there): verify/wrap/results/<date>-<lib>-<arch>-<flavour>.tsv
# on the library's branch. Exit: 0 every unit's run ended (its gate line in its log), 1 one did not, 2 could not run.
set -euo pipefail
cd "$(dirname "$0")"
R=$(git rev-parse --show-toplevel)
BENCHSRC=${BENCHSRC:-$R/firmware/nrf5340-rb-bench}
ARCH=${ARCH:-x86_64}
FL=${FLAVOUR:-plain}
B=${BUILD:-$HOME/vl-scratch/rb-wrap/build-$FL-$ARCH}
SL=${RB_SLOTS:-128}
case $ARCH in
    x86_64) M=; IMG=${IMG:-localhost/verified-libs/toolchain:2026-11-29} ;;
    i386) M=-m32; IMG=${IMG:-localhost/verified-libs/toolchain:2026-12-02} ;;
    *) echo "ARCH: x86_64 or i386" >&2; exit 2 ;;
esac
case $FL in
    plain) OPT="-O2" ;;
    asan)  OPT="-O1 -fsanitize=address,undefined -fno-sanitize-recover=undefined -fno-omit-frame-pointer" ;;
    *) echo "FLAVOUR: plain or asan" >&2; exit 2 ;;
esac
[ -d "$BENCHSRC/build/libs" ] || { echo "no fetch-libs.sh checkout in $BENCHSRC/build/libs" >&2; exit 2; }
# the checkout must be at the pins of this tree's libs.lock
while read -r n _ c _; do
    case $n in \#*|"") continue ;; esac
    h=$(git -C "$BENCHSRC/build/libs/$n" rev-parse HEAD 2>/dev/null || echo none)
    [ "$h" = "$c" ] || { echo "$n: $h, not the pin $c" >&2; exit 2; }
done < "$R/firmware/nrf5340-rb-bench/libs.lock"
HELD=; [ "${WITH_HELD:-0}" = 1 ] && HELD=1
crates=(); for f in rust/*/Cargo.toml; do [ -e "$f" ] && crates+=("rust-$(basename "$(dirname "$f")")"); done
units=()
for u in "$@"; do
    if [ "$u" = rust ]; then
        [ ${#crates[@]} -gt 0 ] || { echo "rust: no crate verify/wrap/rust/<lib> in this tree" >&2; exit 2; }
        units+=("${crates[@]}")
    else units+=("$u"); fi
done
if [ ${#units[@]} = 0 ]; then
    for f in units/*.sh; do [ -e "$f" ] && units+=("$(basename "$f" .sh)"); done
    [ "$FL" = plain ] && units+=("${crates[@]}")
    if [ -n "$HELD" ]; then for d in held/set*/; do [ -f "$d/build.sh" ] && units+=("held-$(basename "$d")"); done; fi
fi
[ ${#units[@]} -gt 0 ] || { echo "no unit to run (no verify/wrap/units/*.sh in this tree)" >&2; exit 2; }
case $B in "$HOME"/vl-scratch/*) rm -rf -- "$B" ;; *) echo "BUILD must be under ~/vl-scratch" >&2; exit 2 ;; esac
mkdir -p "$B"
O=${OUT:-$B/logs}; mkdir -p "$O"
python3 -I "$R/verify/contract/hostify.py" "$BENCHSRC" "$B/bench" > "$B/hostify.txt"
RTGT=; case $ARCH in x86_64) RTGT=x86_64-unknown-linux-gnu ;; i386) RTGT=i686-unknown-linux-gnu ;; esac
if printf '%s\n' "${units[@]}" | grep -q '^rust-'; then
    # a Rust unit: plain only (the image's rustc is stable, without Rust's sanitizers); the crates beside the checkout
    # copy in the build directory, with firmware/rust-adapters' placeholder crates (a crate's Cargo.toml names their paths)
    [ "$FL" = plain ] || { echo "a Rust unit runs plain only: the sanitizer run leaves it out" >&2; exit 2; }
    cp -r "$R/verify/wrap/rust" "$B/rust"
    [ ! -d "$R/firmware/rust-adapters/stubs" ] || cp -r "$R/firmware/rust-adapters/stubs" "$B/stubs"
fi
# the build script the container runs for one unit (UNIT in its environment): the controls, then the unit's objects
cat > "$B/unit.sh" <<'EOS'
set -e
H=/b/bench; L=$H/build/libs
F="$M $OPT -g -mno-red-zone -DRB_SLOTS=$SL -DBENCH_NO_ALIGN ${HELD:+-DWITH_HELD} -I/v/wrap -I/v/contract -I$H -include host_irq.h"
RUSTLIB=
case $UNIT in
    rust-*) F="$F -DWRAP_RUST -DWRAP_GRID_INC=\"/v/wrap/rust/${UNIT#rust-}/grid.inc\"" ;;
    held-*) ;;
    *) F="$F -DWRAP_LIB_INC=\"/v/wrap/units/$UNIT.inc\"" ;;
esac
CC="gcc $F -std=gnu11"; CXX="g++ $F -std=c++20"
rm -rf "o-$UNIT"; mkdir -p "o-$UNIT"; cd "o-$UNIT"; mkdir -p o
$CXX -c /v/wrap/wrap.cpp -o o/wrap.o
$CXX -c /v/wrap/targets.cpp -o o/targets.o
$CC -c /v/wrap/mutants.c -o o/mutants.o
$CC -c /v/wrap/host_stubs.c -o o/host_stubs.o
if [ -n "$HELD" ]; then for h in /v/wrap/held/*.c; do [ -e "$h" ] || continue; $CC -c $h -o o/held_$(basename $h .c).o; done; fi
case $UNIT in
    rust-*)
        $CC -c /v/wrap/rust/rust_grid.c -o o/rust_grid.o
        (cd /b/rust/${UNIT#rust-} && cargo build -q --offline --locked --release --target $RTGT --target-dir /b/$UNIT-target)
        RUSTLIB=/b/$UNIT-target/$RTGT/release/libvl_wrap_rust.a ;;
    held-*) . /v/wrap/held/${UNIT#held-}/build.sh ;;
    *) . /v/wrap/units/$UNIT.sh ;;
esac
g++ $M $OPT -o wrap o/*.o $RUSTLIB
echo "wrap check: set -, RB_SLOTS=$SL, $ARCH, $FL${WRAP_FAST:+, fast}"
./wrap "$@"
EOS
worst=0
for u in "${units[@]}"; do
    case $u in
        rust-*) [ -f "rust/${u#rust-}/Cargo.toml" ] || { echo "$u: no verify/wrap/rust/${u#rust-} in this tree" >&2; exit 2; } ;;
        held-*) [ -f "held/${u#held-}/build.sh" ] || { echo "$u: no verify/wrap/held/${u#held-}/build.sh" >&2; exit 2; } ;;
        *) [ -f "units/$u.sh" ] && [ -f "units/$u.inc" ] || { echo "$u: no verify/wrap/units/$u.sh and units/$u.inc" >&2; exit 2; } ;;
    esac
    {
        # the run's source, for results.py: the commit (+dirty if verify/ differs from it), the image id, the flags
        echo "wrap meta: unit=$u"
        echo "wrap meta: commit=$(git rev-parse --short HEAD)$(git diff --quiet HEAD -- "$R/verify" || echo +dirty)"
        echo "wrap meta: image=$IMG ($(podman image inspect --format '{{.Id}}' "$IMG" | cut -c1-12))"
        echo "wrap meta: flags=${M:+$M }$OPT"
        podman run --rm --network none -e WRAP_FAST -e WRAP_JOBS -e ASAN_OPTIONS=exitcode=86 \
            -e UBSAN_OPTIONS=halt_on_error=1:exitcode=87:print_stacktrace=1 \
            -e UNIT="$u" -e M="$M" -e OPT="$OPT" -e SL="$SL" -e HELD="$HELD" -e ARCH="$ARCH" -e FL="$FL" -e RTGT="$RTGT" \
            -v "$R/verify:/v:ro,z" -v "$B:/b:Z" -w /b "$IMG" bash /b/unit.sh
    } > "$O/$u.log" 2>&1 || true
    if grep -qE '^(sanitizer )?gate (met|NOT met)' "$O/$u.log"; then echo "$u: $(grep -E '^(sanitizer )?gate (met|NOT met)' "$O/$u.log" | tail -n 1 | cut -c1-120)"
    else echo "$u: no gate line (log $O/$u.log): $(tail -n 1 "$O/$u.log" | cut -c1-160)"; worst=1; fi
done
exit $worst
