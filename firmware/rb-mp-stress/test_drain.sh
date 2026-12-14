#!/bin/bash
# test_drain.sh (tools-v1.10.4): main.c's bounded drain (DRAIN_POP with DRAIN_BOUND=1), taken from main.c itself and
# run on the host: (1) a queue that never reads empty (a control broken for good) ends after RB_SLOTS + 1 pops, one
# counted as lost or duplicated; (2) a working queue holding RB_SLOTS values, the most a queue here holds, drains whole
# with none counted; (3) an empty one pops nothing; (4) DRAIN_BOUND=0 drains a finite queue whole, as before.
# Usage: bash test_drain.sh   exit 0: as expected
set -u
H=$(cd "$(dirname "$0")" && pwd); T=$(mktemp -d "${TMPDIR:-/tmp}/drain.XXXXXX"); trap 'rm -rf "${T:?}"' EXIT
# the macro block as main.c has it: from "#if DRAIN_BOUND" to its "#endif"
awk '/^#if DRAIN_BOUND$/ {on=1} on {print} on && /^#endif$/ {exit}' "$H/main.c" > "$T/drain.h"
grep -q 'define DRAIN_POP' "$T/drain.h" || { echo "FAIL: DRAIN_POP not found in main.c"; exit 1; }
cat > "$T/t.c" <<'EOF'
#include <stdint.h>
#include <stdio.h>
#define RB_SLOTS 128u
#include "drain.h"
struct libres { uint32_t mismatch; };
static uint32_t left;                         /* values the queue still holds; UINT32_MAX: never empty */
static int pop(uint8_t *v) { if (!left) return 0; if (left != UINT32_MAX) left--; *v = 7; return 1; }
static uint32_t run(uint32_t n, uint32_t *mm) {
    struct libres res = { 0 }, *r = &res; uint8_t v; uint32_t got = 0;
    left = n; (void)r;
    DRAIN_POP(pop(&v), got++, r);
    *mm = res.mismatch; return got;
}
int main(void) {
    uint32_t mm, got, bad = 0;
#if DRAIN_BOUND
    got = run(UINT32_MAX, &mm); printf("never empty: %u pops, %u counted\n", got, mm); bad += !(got == RB_SLOTS + 1u && mm == 1u);
    got = run(RB_SLOTS, &mm);   printf("RB_SLOTS held: %u pops, %u counted\n", got, mm); bad += !(got == RB_SLOTS && mm == 0u);
    got = run(0, &mm);          printf("empty: %u pops, %u counted\n", got, mm); bad += !(got == 0u && mm == 0u);
#else
    got = run(1000, &mm);       printf("unbounded, 1000 held: %u pops, %u counted\n", got, mm); bad += !(got == 1000u && mm == 0u);
#endif
    return bad != 0;
}
EOF
fails=0
for b in 1 0; do
    gcc -std=c11 -O2 -Wall -Werror -DDRAIN_BOUND=$b -I"$T" "$T/t.c" -o "$T/t$b" || { echo "FAIL: build DRAIN_BOUND=$b"; fails=$((fails + 1)); continue; }
    if timeout 10 "$T/t$b" | sed 's/^/  /'; [ "${PIPESTATUS[0]}" = 0 ]; then echo "ok   DRAIN_BOUND=$b"; else echo "FAIL DRAIN_BOUND=$b"; fails=$((fails + 1)); fi
done
echo "test_drain: $fails cases not as expected"; [ $fails = 0 ]
