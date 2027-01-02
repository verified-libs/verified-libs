#!/bin/bash
# Build and run the one-core contract check (contract.cpp) for the libraries
# pinned in ../../firmware/nrf5340-rb-bench/libs.lock (fetch-libs.sh). The
# fetch and hostify.py's copy run on the host (git and our own Python: no
# library code); everything that compiles or runs library code runs in the
# toolchain image (podman --network none), which also builds the Rust
# adapters. It single-steps with the x86 trap flag: x86-64 only. No board.
# Usage: bash run.sh [ADAPTER ...]   e.g. bash run.sh "pxq SPSC"
# Environment: RB_SLOTS (default 8: slots of the buffers checked; every
#   start position and fill level is tried, so keep it small); CONTRACT_DEFS
#   (default empty): extra -D options for every library build, e.g.
#   -DRB_ATOMIC_INDEX=0 for pxq's volatile build (its Cortex-M0/M0+/M23 code);
#   CONTRACT_DOUBLE=0 (one interrupt per call), CONTRACT_VERBOSE, IMG.
set -euo pipefail
cd "$(dirname "$0")"
[ "$(uname -m)" = x86_64 ] || { echo "needs x86-64 (trap flag)" >&2; exit 2; }
R=$(cd ../.. && pwd)
bash ../../firmware/nrf5340-rb-bench/fetch-libs.sh >/dev/null
S=../../firmware/nrf5340-rb-stress
SL=${RB_SLOTS:-8}
IMG=${IMG:-localhost/verified-libs/toolchain:2026-11-29}
mkdir -p build
rm -rf build/host build/rust build/*.o build/contract
# the benchmark tree with PRIMASK as host_irq.h's flag (hostify.py), and
# every library object built from it with the benchmark's own rules
python3 -I hostify.py ../../firmware/nrf5340-rb-bench build/host/nrf5340-rb-bench > build/hostify.txt
tail -n 1 build/hostify.txt
# mutants.c and broken.c as on the boards, PRIMASK likewise
python3 -I hostify.py $S build/host/nrf5340-rb-stress >> build/hostify.txt
H=build/host/nrf5340-rb-bench
V=   # the libraries' commits, each from its own line
V="$V; pxq $(git -C $H/build/libs/pxq-ringbuffer-cortex log --oneline -1 | cut -c1-60)"
echo "RB_SLOTS=$SL${CONTRACT_DEFS:+; $CONTRACT_DEFS}$V; image $IMG ($(podman image inspect --format '{{.Id}}' "$IMG" | cut -c1-12))"
# the tree read only, build/ writable; the Rust adapters' critical section on
# the same flag (rust-adapters/src/cs.rs, --cfg vl_host), cargo offline on
# the crates fetch-libs.sh checked out
podman run --rm --network none -e CONTRACT_DOUBLE -e CONTRACT_VERBOSE \
    -v "$R:/work:ro,z" -v "$PWD/build:/work/verify/contract/build:Z" -w /work/verify/contract "$IMG" bash -c "
set -e
make -s -f Makefile.host RB_SLOTS=$SL CONTRACT_DEFS='${CONTRACT_DEFS:-}' libs
F='-O2 -g -mno-red-zone ${CONTRACT_DEFS:-} -DRB_SLOTS=$SL -DBENCH_NO_ALIGN -I. -I$H -include host_irq.h'
gcc \$F -std=c11 -c build/host/nrf5340-rb-stress/mutants.c -o build/mutants.o
gcc \$F -std=c11 -c build/host/nrf5340-rb-stress/broken.c -o build/broken.o
gcc \$F -std=c11 -c mutant_block.c -o build/mutant_block.o
g++ \$F -std=c++20 -I$H/build/libs/pxq-ringbuffer-cortex/RingBuffer_PackedState -c pxq_host.cpp -o build/pxq_host.o
g++ \$F -std=c++20 -fno-exceptions -fno-rtti -I$H/build/libs/pxq-ringbuffer-cortex/RingBuffer_PackedState -c $H/adapters_own/adapter_pxq_crosscore.cpp -o build/adapter_pxq_xcore.o
g++ \$F -std=c++20 -c contract.cpp -o build/contract.o
# one crate per library (firmware/rust-adapters/<crate>, as common/rust.mk builds them for the boards), each with its
# own C table (adapters.c)
RLIBS=
for c in \$(cd ../../firmware/rust-adapters && ls -d */Cargo.toml 2>/dev/null | sed 's|/Cargo.toml||'); do
    (cd ../../firmware/rust-adapters/\$c && VL_RB_SLOTS=$SL RUSTFLAGS='--cfg vl_host' cargo build -q --offline --locked --release \
        --target x86_64-unknown-linux-gnu --target-dir /work/verify/contract/build/rust/\$c)
    gcc \$F -std=c11 -c ../../firmware/rust-adapters/\$c/adapters.c -o build/rust_\$c.o
    RLIBS=\"\$RLIBS build/rust/\$c/x86_64-unknown-linux-gnu/release/libvl_rust_\$c.a\"
done
# the crates share the toolchain's and their dependencies' code and common/'s named symbols (head.rs, cs.rs): those
# defined by more than one crate are taken once (made weak in every archive); a double definition in the crates' own
# code stops the link (rust_shared.py)
python3 -I rust_shared.py build/rust-shared-syms.txt \$RLIBS
# (none shared, with one crate or none: nothing to weaken; objcopy --weaken-symbols fails on an empty list)
[ ! -s build/rust-shared-syms.txt ] || for a in \$RLIBS; do objcopy --weaken-symbols=build/rust-shared-syms.txt \$a; done
g++ -o build/contract build/*.o \$RLIBS
build/contract \"\$@\"
" _ "$@"
