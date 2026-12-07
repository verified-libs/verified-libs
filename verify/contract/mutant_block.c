/* Mutant pop_n_nocopy: the class of a block read that moves the read index and returns the count but does not copy
 * the bytes out (the destination keeps what it held). Single-byte push and pop, and push_n, are a correct one-core
 * SPSC ring (sacrificed slot, volatile indices, each index written by one side only), so every interrupt point and
 * every order of the calls gives the same result: the contract check's sequential comparison cannot tell it from a
 * correct library. Only the ideal FIFO's bytes for a block call can (contract.cpp, ideal_ok). Its own file: the
 * stress test's mutants (firmware/nrf5340-rb-stress/mutants.c) are frozen with the firmware. */
#include "bench.h"

#define MASK (RB_SLOTS - 1)

static volatile uint16_t nc_head, nc_tail;
static volatile uint8_t nc_buf[RB_SLOTS];

static void nc_reset(void) { nc_head = nc_tail = 0; }
static uint32_t nc_push(uintptr_t v, uintptr_t u)
{
    (void)u;
    uint16_t h = nc_head;
    if (((h + 1) & MASK) == nc_tail) return 0;
    nc_buf[h] = (uint8_t)v;
    nc_head = (h + 1) & MASK;
    return 1;
}
static uint32_t nc_pop(uintptr_t p, uintptr_t u)
{
    (void)u;
    uint16_t t = nc_tail;
    if (t == nc_head) return 0;
    *(uint8_t *)p = nc_buf[t];
    nc_tail = (t + 1) & MASK;
    return 1;
}
static uint32_t nc_push_n(uintptr_t p, uintptr_t n)
{
    const uint8_t *s = (const uint8_t *)p;
    uint32_t k = 0;
    while (k < n && nc_push(s[k], 0)) k++;
    return k;
}
static uint32_t nc_pop_n(uintptr_t p, uintptr_t n)
{
    (void)p;                                       /* BUG: the bytes are never copied to p */
    uint16_t t = nc_tail;
    uint32_t avail = (uint16_t)(nc_head - t) & MASK;
    uint32_t k = n < avail ? (uint32_t)n : avail;
    nc_tail = (t + k) & MASK;
    return k;
}
const rb_adapter adapter_mut_popn_nocopy = {
    nc_reset, nc_push, nc_pop, nc_push_n, nc_pop_n, 0, 0, 0, 0, 0, 0,
};
