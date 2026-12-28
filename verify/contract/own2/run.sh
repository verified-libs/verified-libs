#!/bin/bash
# The one-core contract check for the configurations measured on 2026-12-08/09: contract.cpp with own2/targets.inc as
# its table, nothing else changed (the table block is replaced in a copy under build/own2/, contract.cpp itself is
# never written; ../own/ and its stored run stay as they are), built
# and run like ../run.sh, on the host (x86-64 Linux, the trap flag), with the library commits of
# ../../../firmware/nrf5340-rb-bench/libs.lock. No board, no toolchain image (no Rust row is checked).
# Usage: bash own2/run.sh [ADAPTER ...]    Environment: RB_SLOTS (default 8), CONTRACT_DEFS, as ../run.sh
set -euo pipefail
cd "$(dirname "$0")/.."
[ "$(uname -m)" = x86_64 ] || { echo "needs x86-64 (trap flag)" >&2; exit 2; }
bash ../../firmware/nrf5340-rb-bench/fetch-libs.sh >/dev/null
SL=${RB_SLOTS:-8}
B=build/own2
rm -rf "${B:?}"; mkdir -p "$B"
python3 -I hostify.py ../../firmware/nrf5340-rb-bench "$B/host/nrf5340-rb-bench" > "$B/hostify.txt"
python3 -I hostify.py ../../firmware/nrf5340-rb-stress "$B/host/nrf5340-rb-stress" >> "$B/hostify.txt"
H=$B/host/nrf5340-rb-bench
# contract.cpp with the table of own/targets.inc: exactly one block from its "static const Target targets[] = {"
# line to the first "};" after it is replaced; anything else in the file stays byte for byte
python3 -I - contract.cpp "$B/contract_own2.cpp" <<'PY'
import sys
src, dst = sys.argv[1:3]
lines = open(src).read().split("\n")
start = [i for i, l in enumerate(lines) if l == "static const Target targets[] = {"]
if len(start) != 1:
    sys.exit(f"contract.cpp: {len(start)} table starts, one expected")
end = next(i for i in range(start[0], len(lines)) if lines[i] == "};")
out = lines[:start[0]] + ['#include "targets.inc"'] + lines[end + 1:]
open(dst, "w").write("\n".join(out))
print(f"contract_own2.cpp: contract.cpp lines {start[0] + 1}-{end + 1} replaced by own2/targets.inc")
PY
F="-O2 -g -mno-red-zone ${CONTRACT_DEFS:-} -DRB_SLOTS=$SL -DBENCH_NO_ALIGN -I. -Iown2 -I$H -include host_irq.h"
P=$H/build/libs/pxq-ringbuffer-cortex/RingBuffer_PackedState
gcc $F -std=c11 -c $B/host/nrf5340-rb-stress/mutants.c -o $B/mutants.o
gcc $F -std=c11 -c $B/host/nrf5340-rb-stress/broken.c -o $B/broken.o
g++ $F -std=c++20 -fno-exceptions -fno-rtti -I$P -c own2/pxq_xcore_host.cpp -o $B/pxq_xcore_host.o   # the benchmark adapter with HostLock
LW=$H/build/libs/lwrb/lwrb/src
gcc $F -std=c11 -I$LW/include -c $H/adapters_own/adapter_lwrb_lock.c -o $B/adapter_lwrb_lock.o
gcc $F -std=c11 -I$LW/include -c $LW/lwrb/lwrb.c -o $B/lwrb.o
FR="-I$H/shims/freertos -I$H/build/libs/freertos-kernel/include"
gcc $F -std=c11 $FR -c $H/adapters_own/adapter_freertos_sb_crit.c -o $B/adapter_freertos_sb_crit.o
gcc $F -std=c11 $FR -c $H/build/libs/freertos-kernel/stream_buffer.c -o $B/freertos_stream_buffer.o
gcc $F -std=c11 $FR -c $H/shims/freertos/freertos_shim.c -o $B/freertos_shim.o
g++ $F -std=c++20 -c $B/contract_own2.cpp -o $B/contract_own2.o
g++ -o $B/contract_own2 $B/*.o
V=   # the other libraries' commits, each from its own line
V="$V; lwrb $(git -C $H/build/libs/lwrb log --oneline -1 | cut -c1-40)"
V="$V; freertos-kernel $(git -C $H/build/libs/freertos-kernel log --oneline -1 | cut -c1-40)"
echo "RB_SLOTS=$SL${CONTRACT_DEFS:+; $CONTRACT_DEFS}; pxq $(git -C $H/build/libs/pxq-ringbuffer-cortex log --oneline -1 | cut -c1-60)$V"
$B/contract_own2 "$@"
