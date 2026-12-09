/* Adapter: pxq-dk/RingBuffer-Cortex, RingBuffer_PackedState in its documented two-core form,
 * Topology::CrossCore<Topology::SPSC<>> (README "Two cores" and "Choosing a topology": one context on core A,
 * one on core B). Its own row of the benchmark (lab/plans/2026-12-04-capability-inventory.md, rule 1): timed like
 * every other adapter, from one context on one core, so the numbers are the cost of the form's own code (the
 * ordering instructions CrossCore adds where the core needs them), not of traffic between two cores. The two-core
 * runs of this form are the ISR stress test's on the Pico 2 (../rb-xcore-stress, ../nrf5340-rb-stress/*_xcore).
 *
 * As the README prescribes: Dmb left at its default (Topology::Dmb::Auto: a DMB where the core needs one, none on
 * M0/M0+/M3 and none with load-acquire/store-release on ARMv8-M Mainline), no lock (SPSC needs none), constinit (no
 * start-up code constructs the buffer). The buffer lies where every adapter's lies: on the STM32H723 in the DTCM,
 * which the core does not cache (the README's rule of non-cacheable memory is for two cores; here one core uses it).
 * The calls are adapter_pxq's (push, pop, push_n, pop_n, the contiguous areas). */
#include <stdint.h>

#include "RingBuffer_PackedState.h"
#include "bench.h"

using Rb = RingBuffer_PackedState<uint8_t, RB_SLOTS, Topology::CrossCore<Topology::SPSC<>>>;
constinit static Rb rb;

extern "C" {

BENCH_ALIGN static void pxq_xcore_reset(void) { rb.clear(); }

BENCH_ALIGN static uint32_t pxq_xcore_push(uintptr_t v, uintptr_t)
{
    return rb.push(static_cast<uint8_t>(v)) ? 1u : 0u;
}

BENCH_ALIGN static uint32_t pxq_xcore_pop(uintptr_t p, uintptr_t)
{
    return rb.pop(*reinterpret_cast<uint8_t *>(p)) ? 1u : 0u;
}

BENCH_ALIGN static uint32_t pxq_xcore_push_n(uintptr_t p, uintptr_t n)
{
    return static_cast<uint32_t>(rb.push_n(reinterpret_cast<const uint8_t *>(p), n));
}

BENCH_ALIGN static uint32_t pxq_xcore_pop_n(uintptr_t p, uintptr_t n)
{
    return static_cast<uint32_t>(rb.pop_n(reinterpret_cast<uint8_t *>(p), n));
}

BENCH_ALIGN static uint32_t pxq_xcore_dma_wr_acquire(uintptr_t pp, uintptr_t max)
{
    auto area = rb.get_contiguous_push_area(max);
    *reinterpret_cast<uint8_t **>(pp) = const_cast<uint8_t *>(area.ptr);
    return static_cast<uint32_t>(area.count);
}
BENCH_ALIGN static uint32_t pxq_xcore_dma_wr_commit(uintptr_t n, uintptr_t) { rb.commit_push(n); return static_cast<uint32_t>(n); }
BENCH_ALIGN static uint32_t pxq_xcore_dma_rd_acquire(uintptr_t pp, uintptr_t max)
{
    auto area = rb.get_contiguous_pop_area(max);
    *reinterpret_cast<const uint8_t **>(pp) = const_cast<const uint8_t *>(area.ptr);
    return static_cast<uint32_t>(area.count);
}
BENCH_ALIGN static uint32_t pxq_xcore_dma_rd_release(uintptr_t n, uintptr_t) { rb.commit_pop(n); return static_cast<uint32_t>(n); }

extern const rb_adapter adapter_pxq_xcore = { pxq_xcore_reset, pxq_xcore_push, pxq_xcore_pop, pxq_xcore_push_n,
                                       pxq_xcore_pop_n, 0, 0, pxq_xcore_dma_wr_acquire, pxq_xcore_dma_wr_commit,
                                       pxq_xcore_dma_rd_acquire, pxq_xcore_dma_rd_release };

}
