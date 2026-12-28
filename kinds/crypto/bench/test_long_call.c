/* The counting of long calls (long_call.h counted()) on a Cortex-M0+ board, from its RAM: nothing is written to the
 * flash. A loop whose cycles are known (measured short, where no wrap can come) is timed at lengths one cycle apart, from
 * 160 cycles before one and two whole turns of the 24-bit counter to 400 after, so that the call ends at every distance
 * from the wrap: before it, on it, while the interrupt is waiting, after it. Each time the count less the loop's own
 * cycles must be 0 or the interrupt's few cycles; a wrap lost or counted twice would show as 16,777,216. The counter's
 * start needs no such sweep: counted() always starts it at its top. By hand, bench/test-long-call.sh. */
#include <stdint.h>
#include "board.h"
#include "long_call.h"

#define TURN 16777216u
#define BEFORE 160u
#define STEPS 560u
struct { uint32_t magic, done, clock_hz, linear, k0[3], steps, c[2][STEPS]; } volatile out __attribute__((section(".results")));

/* 3 cycles for each of a, and 0, 1 or 2 more */
#define LOOP(name, more) __attribute__((naked, noinline, aligned(32))) static uint32_t name(uintptr_t a, uintptr_t b) \
    { (void)a; (void)b; __asm volatile(".syntax unified\n1: subs r0, #1\n bne 1b\n" more " bx lr\n"); }
LOOP(loop0, "") LOOP(loop1, "nop\n") LOOP(loop2, "nop\n nop\n")
static const rb_op LOOPS[3] = { loop0, loop1, loop2 };

int main(void)
{
    uint32_t ret;
    board_init();
    out.magic = 0x564C4C43u;
    out.clock_hz = board_clock_hz();
    out.steps = STEPS;
    out.linear = 1;
    for (uint32_t m = 0; m < 3; m++) {
        out.k0[m] = counted(LOOPS[m], 1, 0, &ret) - 3u;
        for (uint32_t a = 2; a < 5000000u; a = a * 5u + 1u)
            if (counted(LOOPS[m], a, 0, &ret) != out.k0[m] + 3u * a)
                out.linear = 0;
    }
    for (uint32_t t = 0; t < 2; t++)
        for (uint32_t i = 0; i < STEPS; i++) {
            uint32_t want = (t + 1u) * TURN - BEFORE + i, m = (want - out.k0[0]) % 3u;
            uint32_t a = (want - out.k0[m]) / 3u;       /* k0[m] = k0[0] + m where the nops take a cycle each */
            out.c[t][i] = counted(LOOPS[m], a, 0, &ret) - (out.k0[m] + 3u * a) + ((out.k0[m] + 3u * a == want) ? 0u : 0x40000000u);
        }
    out.done = 1;
    for (;;) {}
}
