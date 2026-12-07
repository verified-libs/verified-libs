#!/bin/bash
# The one-core contract check for the own rows of 2026-12-05: contract.cpp with targets.inc as its table, nothing
# else changed (the table block is replaced in a copy under build/own/, contract.cpp itself is never written), built
# and run like ../run.sh, on the host (x86-64 Linux, the trap flag), with the library commits of
# ../../../firmware/nrf5340-rb-bench/libs.lock. No board, no toolchain image (no Rust row is checked).
# Usage: bash own/run.sh [ADAPTER ...]    Environment: RB_SLOTS (default 8), CONTRACT_DEFS, as ../run.sh
set -euo pipefail
cd "$(dirname "$0")/.."
[ "$(uname -m)" = x86_64 ] || { echo "needs x86-64 (trap flag)" >&2; exit 2; }
bash ../../firmware/nrf5340-rb-bench/fetch-libs.sh >/dev/null
SL=${RB_SLOTS:-8}
B=build/own
rm -rf "${B:?}"; mkdir -p "$B"
python3 -I hostify.py ../../firmware/nrf5340-rb-bench "$B/host/nrf5340-rb-bench" > "$B/hostify.txt"
python3 -I hostify.py ../../firmware/nrf5340-rb-stress "$B/host/nrf5340-rb-stress" >> "$B/hostify.txt"
H=$B/host/nrf5340-rb-bench
# contract.cpp with the table of own/targets.inc: exactly one block from its "static const Target targets[] = {"
# line to the first "};" after it is replaced; anything else in the file stays byte for byte
python3 -I - contract.cpp "$B/contract_own.cpp" <<'PY'
import sys
src, dst = sys.argv[1:3]
lines = open(src).read().split("\n")
start = [i for i, l in enumerate(lines) if l == "static const Target targets[] = {"]
if len(start) != 1:
    sys.exit(f"contract.cpp: {len(start)} table starts, one expected")
end = next(i for i in range(start[0], len(lines)) if lines[i] == "};")
out = lines[:start[0]] + ['#include "targets.inc"'] + lines[end + 1:]
open(dst, "w").write("\n".join(out))
print(f"contract_own.cpp: contract.cpp lines {start[0] + 1}-{end + 1} replaced by own/targets.inc")
PY
F="-O2 -g -mno-red-zone ${CONTRACT_DEFS:-} -DRB_SLOTS=$SL -DBENCH_NO_ALIGN -I. -Iown -I$H -include host_irq.h"
P=$H/build/libs/pxq-ringbuffer-cortex/RingBuffer_PackedState
gcc $F -std=c11 -c $B/host/nrf5340-rb-stress/mutants.c -o $B/mutants.o
gcc $F -std=c11 -c $B/host/nrf5340-rb-stress/broken.c -o $B/broken.o
g++ $F -std=c++20 -fno-exceptions -fno-rtti -I$P -c $H/adapters_own/adapter_pxq_crosscore.cpp -o $B/adapter_pxq_xcore.o
g++ $F -std=c++20 -fno-exceptions -fno-rtti -I$H/build/libs/etl/include -c $H/adapters_own/adapter_etl_mp.cpp \
    -o $B/adapter_etl_mp.o
g++ $F -std=c++20 -c $B/contract_own.cpp -o $B/contract_own.o
g++ -o $B/contract_own $B/*.o
echo "RB_SLOTS=$SL${CONTRACT_DEFS:+; $CONTRACT_DEFS}; pxq $(git -C $H/build/libs/pxq-ringbuffer-cortex log --oneline -1 | cut -c1-60); etl $(git -C $H/build/libs/etl log --oneline -1 | cut -c1-40)"
$B/contract_own "$@"
