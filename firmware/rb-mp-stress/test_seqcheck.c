/* Host test of seqcheck.h (the one-core SPMC order check with SEQ_CHECK=1; the reviewer's cases, 2026-12-09):
 * a long legal gap (the other consumer takes 128 and more values), a reorder past 128 in one consumer, a wrong value,
 * a stale value (a value popped before), a pop while a push is in hand (the count lagging by one), the window's edge
 * at exactly the capacity and one beyond it. Build: cc -O2 -Wall -o t test_seqcheck.c && ./t (exit 0: every case). */
#include <stdio.h>
#include "seqcheck.h"

#define CAP 128u
static int fails;
static void expect(const char *name, uint32_t got, uint32_t want)
{
    printf("%s %s (got %u, want %u)\n", got == want ? "ok  " : "FAIL", name, got, want);
    if (got != want) fails++;
}

int main(void)
{
    uint32_t last = 0, have = 0, s;
    /* a long legal gap: consumer A pops 10, the other consumer takes 11..300, A pops 301 (P = 301 when it pops) */
    expect("first pop", seq_check(11, 10, CAP, &last, &have, &s), SEQ_OK);
    expect("a gap of 290 values", seq_check(302, (uint8_t)301, CAP, &last, &have, &s), SEQ_OK);
    expect("  its number", s, 301);
    last = have = 0;
    seq_check(1000, (uint8_t)900, CAP, &last, &have, &s);
    expect("a gap of 209", seq_check(1109, (uint8_t)1109, CAP, &last, &have, &s), SEQ_OK);
    /* a reorder in one consumer: it pops 500, then a value 127 back (still in the window: P - s = 128) */
    last = have = 0;
    seq_check(501, (uint8_t)500, CAP, &last, &have, &s);
    expect("a reorder of 127 back (in the window)", seq_check(501, (uint8_t)373, CAP, &last, &have, &s), SEQ_NOT_INCREASING);
    last = have = 0;
    seq_check(501, (uint8_t)500, CAP, &last, &have, &s);
    expect("a reorder of 100 back", seq_check(501, (uint8_t)400, CAP, &last, &have, &s), SEQ_NOT_INCREASING);
    /* a reorder past 128: 200 back (the old 8-bit check read it as 56 forward); outside the window here */
    last = have = 0;
    seq_check(700, (uint8_t)699, CAP, &last, &have, &s);
    expect("a step back of 200 (hidden by the old check)", seq_check(700, (uint8_t)499, CAP, &last, &have, &s), SEQ_OUTSIDE_WINDOW);
    /* a wrong value: a number that cannot be in the queue now */
    last = have = 0;
    expect("a wrong value (200 behind the count)", seq_check(1000, (uint8_t)800, CAP, &last, &have, &s), SEQ_OUTSIDE_WINDOW);
    /* a stale value: one popped long before, again */
    last = have = 0;
    seq_check(451, (uint8_t)450, CAP, &last, &have, &s);
    expect("a stale value (450 again at count 600)", seq_check(600, (uint8_t)450, CAP, &last, &have, &s), SEQ_OUTSIDE_WINDOW);
    /* a pop while a push is in hand: the byte numbered P is in the queue, the count not yet raised */
    last = have = 0;
    expect("the count lagging by one (s = P)", seq_check(77, (uint8_t)77, CAP, &last, &have, &s), SEQ_OK);
    expect("  its number", s, 77);
    /* the window's edge: P - s = CAP is a byte the queue can hold, CAP + 1 is not */
    last = have = 0;
    expect("the window's edge (P - s = capacity)", seq_check(1000, (uint8_t)(1000 - CAP), CAP, &last, &have, &s), SEQ_OK);
    expect("  its number", s, 1000 - CAP);
    last = have = 0;
    expect("one beyond the edge (P - s = capacity + 1)", seq_check(1000, (uint8_t)(1000 - CAP - 1), CAP, &last, &have, &s), SEQ_OUTSIDE_WINDOW);
    /* a whole stream split unevenly between two consumers, every value once and in order: no error */
    uint32_t la = 0, ha = 0, lb = 0, hb = 0, errs = 0;
    for (uint32_t n = 0; n < 100000; n++) {
        int to_a = (n % 300) == 0;               /* A takes one value in 300, B the rest */
        errs += seq_check(n + 1, (uint8_t)n, CAP, to_a ? &la : &lb, to_a ? &ha : &hb, &s) != SEQ_OK;
    }
    expect("100000 values split 1 : 299, in order", errs, 0);
    printf("%s\n", fails ? "test_seqcheck: FAILED" : "test_seqcheck: every case as expected");
    return fails != 0;
}
