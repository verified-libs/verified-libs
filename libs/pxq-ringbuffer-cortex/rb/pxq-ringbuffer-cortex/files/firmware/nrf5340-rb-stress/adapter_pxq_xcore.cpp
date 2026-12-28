/* Adapter: pxq-dk/RingBuffer-Cortex 1.7.0, RingBuffer_PackedState in its documented two-core form,
 * Topology::CrossCore<Topology::SPSC<>> (README "Two cores" and "Choosing a topology": one context on core A,
 * one on core B). Library 41 of the ring-buffer stress test, the RP2350 only (main.c: in its own image alone,
 * so that no other library's image changes); the plain-SPSC configuration (adapter_pxq, library 0) stays.
 *
 * As the README prescribes for two cores of an RP2350 (two Cortex-M33):
 *  - Dmb left at its default, Topology::Dmb::Auto: on ARMv8-M Mainline the ordering is on the index accesses
 *    (load-acquire / store-release), no DMB;
 *  - no lock: SPSC needs none;
 *  - constinit: no start-up code constructs the buffer (uint8_t is trivial). Here one image runs on both cores,
 *    so the start-up code runs once, before core 1 starts (the README: harmless there, the check applies alike);
 *  - clear() by core 0 while core 1 does not use the buffer: main.c calls reset before it releases core 1 for a
 *    part (smp_run / smp_stop, ordered by a DMB) and after core 1 has stopped;
 *  - memory both cores reach: the RP2350's SRAM (no data cache; marked Shareable in SMP builds,
 *    board_sram_shareable).
 * The calls are the same as adapter_pxq's (push, pop, push_n, pop_n, and the contiguous areas for the zero-copy
 * mode, which runs on one core only). */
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

/* declared here, not in bench.h (which every image includes): external linkage for a const object in C++ */
extern const rb_adapter adapter_pxq_xcore;
const rb_adapter adapter_pxq_xcore = { pxq_xcore_reset, pxq_xcore_push, pxq_xcore_pop, pxq_xcore_push_n,
                                       pxq_xcore_pop_n, 0, 0,
                                       pxq_xcore_dma_wr_acquire, pxq_xcore_dma_wr_commit,
                                       pxq_xcore_dma_rd_acquire, pxq_xcore_dma_rd_release };

}
