/* Adapter: MaJerle/lwrb with the application's lock its documentation asks for when there is more than one write
 * entry or read exit point (docs/user-manual/thread-safety.rst: "Write operation to same LwRB instance from main
 * loop and interrupt context. Write protection is necessary to ensure thread safety", and the same for reads).
 * The lock is ours, as in ETL queue_lockable + PRIMASK lock: PRIMASK saved and interrupts disabled around the call,
 * which makes every call safe from main and from the interrupts of one core. Every write AND every read is locked:
 * the form for several producers and several consumers (MPMC), which also serves MPSC and SPMC; each call is timed
 * alone, never contended. Default configuration (C11 atomics), the calls of adapter_lwrb.c (lwrb_write_byte /
 * lwrb_read_byte, lwrb_write / lwrb_read); no zero-copy calls, as in every MP row (a linear block held across
 * acquire and commit would need the lock across both). */
#include "lwrb/lwrb.h"
#include "bench.h"

static lwrb_t rb;
static uint8_t data[RB_SLOTS];

static inline uint32_t lk_take(void)
{
    uint32_t p;
    __asm volatile("mrs %0, primask\n cpsid i" : "=r"(p) :: "memory");
    return p;
}
static inline void lk_give(uint32_t p) { __asm volatile("msr primask, %0" :: "r"(p) : "memory"); }

BENCH_ALIGN static void lwrb_lock_reset(void) { lwrb_init(&rb, data, sizeof data); }
BENCH_ALIGN static uint32_t lwrb_lock_push(uintptr_t v, uintptr_t unused)
{
    (void)unused;
    uint32_t p = lk_take();
    uint32_t r = lwrb_write_byte(&rb, (uint8_t)v);
    lk_give(p);
    return r;
}
BENCH_ALIGN static uint32_t lwrb_lock_pop(uintptr_t a, uintptr_t unused)
{
    (void)unused;
    uint32_t p = lk_take();
    uint32_t r = lwrb_read_byte(&rb, (uint8_t *)a);
    lk_give(p);
    return r;
}
BENCH_ALIGN static uint32_t lwrb_lock_push_n(uintptr_t a, uintptr_t n)
{
    uint32_t p = lk_take();
    uint32_t r = (uint32_t)lwrb_write(&rb, (const void *)a, n);
    lk_give(p);
    return r;
}
BENCH_ALIGN static uint32_t lwrb_lock_pop_n(uintptr_t a, uintptr_t n)
{
    uint32_t p = lk_take();
    uint32_t r = (uint32_t)lwrb_read(&rb, (void *)a, n);
    lk_give(p);
    return r;
}

const rb_adapter adapter_lwrb_lock = { lwrb_lock_reset, lwrb_lock_push, lwrb_lock_pop, lwrb_lock_push_n,
                                       lwrb_lock_pop_n, 0, 0 };
