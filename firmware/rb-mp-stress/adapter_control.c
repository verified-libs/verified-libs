/* The two-interrupt test's control (MP index 7; tools-v1.7, the reviewer's ruling of 2026-12-10): a plain
 * single-producer, single-consumer byte queue owned by the tools, no lock. It is correct for ONE producer context and
 * ONE consumer context: the producer alone writes head and the consumer alone writes tail; each stores its index with a
 * release store after the bytes it covers and reads the other's with an acquire load. RB_SLOTS slots, all usable
 * (free-running 32-bit indices, RB_SLOTS a power of two).
 * The test runs it with two producers (MPSC) or two consumers (SPMC), which it does not support: a run counts only
 * when this misuse is caught (errors, or values lost and duplicated; decode.py). */
#include <stdatomic.h>
#include <stdint.h>
#include "bench.h"

#if (RB_SLOTS & (RB_SLOTS - 1)) != 0
#error "RB_SLOTS must be a power of two"
#endif

static uint8_t buf[RB_SLOTS];
static _Atomic uint32_t head, tail;   /* head: the producer's alone; tail: the consumer's alone */

BENCH_ALIGN static void ctl_reset(void)
{
    atomic_store_explicit(&head, 0u, memory_order_relaxed);
    atomic_store_explicit(&tail, 0u, memory_order_relaxed);
}

BENCH_ALIGN static uint32_t ctl_push_n(uintptr_t p, uintptr_t n)
{
    const uint8_t *src = (const uint8_t *)p;
    uint32_t h = atomic_load_explicit(&head, memory_order_relaxed);
    uint32_t t = atomic_load_explicit(&tail, memory_order_acquire);
    uint32_t k = RB_SLOTS - (h - t);                      /* free slots */
    if (k > n)
        k = (uint32_t)n;
    for (uint32_t i = 0; i < k; i++)
        buf[(h + i) & (RB_SLOTS - 1u)] = src[i];
    atomic_store_explicit(&head, h + k, memory_order_release);
    return k;
}

BENCH_ALIGN static uint32_t ctl_pop_n(uintptr_t p, uintptr_t n)
{
    uint8_t *dst = (uint8_t *)p;
    uint32_t t = atomic_load_explicit(&tail, memory_order_relaxed);
    uint32_t h = atomic_load_explicit(&head, memory_order_acquire);
    uint32_t k = h - t;                                   /* filled slots */
    if (k > n)
        k = (uint32_t)n;
    for (uint32_t i = 0; i < k; i++)
        dst[i] = buf[(t + i) & (RB_SLOTS - 1u)];
    atomic_store_explicit(&tail, t + k, memory_order_release);
    return k;
}

BENCH_ALIGN static uint32_t ctl_push(uintptr_t v, uintptr_t unused)
{
    (void)unused;
    uint8_t b = (uint8_t)v;
    return ctl_push_n((uintptr_t)&b, 1u);
}

BENCH_ALIGN static uint32_t ctl_pop(uintptr_t p, uintptr_t unused)
{
    (void)unused;
    return ctl_pop_n(p, 1u);
}

const rb_adapter adapter_control = { ctl_reset, ctl_push, ctl_pop, ctl_push_n, ctl_pop_n, 0, 0 };
