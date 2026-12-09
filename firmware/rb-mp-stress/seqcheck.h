/* SEQ_CHECK=1 (main.c; the reviewer's design, with the owner's yes of 2026-12-09): the one-core SPMC order check made
 * exact. Each consumer reconstructs the full sequence number s of the byte v it popped from the producer's count of
 * pushes P (pushed_total, written by main after each push that succeeded):
 *     s = P - (uint8_t)(P - v), the one number congruent to v (mod 256) in (P - 256, P].
 * It is the byte's true sequence number, for any split of the values between the consumers, under these premises:
 *   - one core; the producer is main and both consumers are interrupts that preempt it, so while a consumer runs P is
 *     fixed and lags the true count by at most the one push in hand (pushed, not yet counted);
 *   - the queue holds at most CAP bytes, so a byte popped now has s in [P - CAP, P];
 *   - CAP + 1 < 256, so that window holds one number of each value mod 256.
 * main.c refuses SEQ_CHECK at compile time for a two-core build (SMP_MODE) and for RB_SLOTS + 1 >= 256; it is used in
 * the SPMC mode only, where main is the producer (the lowest context) and the consumers preempt it.
 * The checks: (1) s must exceed the consumer's previous s (a 32-bit order check: any gap is legal, any step back is an
 * error); (2) a byte whose s is outside [P - CAP, P] cannot be in the queue (a wrong or stale value) and is an error;
 * (3) the drain's exact count per value, as before (main.c).
 * seq_check() is a pure function so that a host test can drive it (test_seqcheck.c). */
#pragma once
#include <stdint.h>

enum { SEQ_OK = 0, SEQ_NOT_INCREASING = 1, SEQ_OUTSIDE_WINDOW = 2 };

/* p: the producer's count read at the pop; v: the byte popped; cap: the queue's largest content; *last, *have: the
 * consumer's previous s; *s_out: the reconstructed s. Returns SEQ_OK or the error found (the window first). */
static inline uint32_t seq_check(uint32_t p, uint8_t v, uint32_t cap, uint32_t *last, uint32_t *have, uint32_t *s_out)
{
    uint32_t s = p - (uint8_t)(p - v);
    *s_out = s;
    if (p - s > cap) return SEQ_OUTSIDE_WINDOW;
    uint32_t r = (*have && s <= *last) ? SEQ_NOT_INCREASING : SEQ_OK;
    *last = s;
    *have = 1;
    return r;
}
