/* Adapters: pxq-dk/RingBuffer-Cortex, RingBuffer_PackedState in its documented two-core forms with a lock on one
 * side (README "Two cores", README.md:165-170 and "Choosing a topology", :358; :526 at 1.7.0):
 *   Topology::CrossCore<Topology::MPSC<Topology::OneCoreLock<PrimaskLock>>>: several producers (main and its
 *     interrupts) on core A, one consumer on core B;
 *   Topology::CrossCore<Topology::SPMC<Topology::OneCoreLock<PrimaskLock>>>: one producer on one core, several
 *     consumers all on the other.
 * PrimaskLock is enough because every context that takes the lock runs on one core (OneCoreLock, the README's own
 * form); MPMC under OneCoreLock is refused by the library at compile time, so it is not here.
 *
 * Timed like every other adapter, from one context on one core (as adapter_pxq_crosscore.cpp): the numbers are the
 * cost of the form's own code (the ordering instructions CrossCore adds where the core needs them, and the lock on
 * the locked side), not of traffic between two cores. As the README prescribes: Dmb at its default (Auto), constinit.
 * The buffer lies where every adapter's lies (on the STM32H723 in the DTCM, which the core does not cache).
 * The calls are those of the pxq MP adapters (push, pop, push_n, pop_n); no zero-copy calls, as in every MP row. */
#include <stdint.h>

#include "RingBuffer_PackedState.h"
#include "bench.h"

using RbMpsc = RingBuffer_PackedState<uint8_t, RB_SLOTS, Topology::CrossCore<Topology::MPSC<Topology::OneCoreLock<PrimaskLock>>>>;
using RbSpmc = RingBuffer_PackedState<uint8_t, RB_SLOTS, Topology::CrossCore<Topology::SPMC<Topology::OneCoreLock<PrimaskLock>>>>;
constinit static RbMpsc rb_mpsc;
constinit static RbSpmc rb_spmc;

#define PXQ_XCORE_MP(tag, rb)                                                                                     \
    BENCH_ALIGN static void pxq_xc_##tag##_reset(void) { rb.clear(); }                                            \
    BENCH_ALIGN static uint32_t pxq_xc_##tag##_push(uintptr_t v, uintptr_t)                                       \
    {                                                                                                             \
        return rb.push(static_cast<uint8_t>(v)) ? 1u : 0u;                                                        \
    }                                                                                                             \
    BENCH_ALIGN static uint32_t pxq_xc_##tag##_pop(uintptr_t p, uintptr_t)                                        \
    {                                                                                                             \
        return rb.pop(*reinterpret_cast<uint8_t *>(p)) ? 1u : 0u;                                                 \
    }                                                                                                             \
    BENCH_ALIGN static uint32_t pxq_xc_##tag##_push_n(uintptr_t p, uintptr_t n)                                   \
    {                                                                                                             \
        return static_cast<uint32_t>(rb.push_n(reinterpret_cast<const uint8_t *>(p), n));                        \
    }                                                                                                             \
    BENCH_ALIGN static uint32_t pxq_xc_##tag##_pop_n(uintptr_t p, uintptr_t n)                                    \
    {                                                                                                             \
        return static_cast<uint32_t>(rb.pop_n(reinterpret_cast<uint8_t *>(p), n));                                \
    }                                                                                                             \
    extern const rb_adapter adapter_pxq_xcore_##tag = { pxq_xc_##tag##_reset, pxq_xc_##tag##_push,                \
        pxq_xc_##tag##_pop, pxq_xc_##tag##_push_n, pxq_xc_##tag##_pop_n, 0, 0 };

extern "C" {
PXQ_XCORE_MP(mpsc, rb_mpsc)
PXQ_XCORE_MP(spmc, rb_spmc)
}
