/* Adapter for the DMA test only: pxq-dk/RingBuffer-Cortex, RingBuffer_PackedState,
 * Topology::CacheAligned<Topology::SPSC<>> (since 1.7.0; line size 32, the default).
 * Its README ("DMA on a core with a data cache", v1.7.0): CacheAligned gives the
 * indices a cache line of their own, starts the slots on a new line and makes the
 * object a whole number of lines, for DMA with the buffer in cacheable memory and
 * the cache maintained: invalidate the area from its line boundary after the
 * transfer, then commit (DMA_CACHE=2 in main.c). The calls are those of
 * ../nrf5340-rb-bench/adapter_pxq.cpp (the default layout, which stays in the
 * test as library 0). */
#include <stdint.h>


#include "RingBuffer_PackedState.h"
#include "bench.h"

using Rb = RingBuffer_PackedState<uint8_t, RB_SLOTS, Topology::CacheAligned<Topology::SPSC<>>>;
static Rb rb;

extern "C" {

BENCH_ALIGN static void pxq_ca_reset(void) { rb.clear(); }

BENCH_ALIGN static uint32_t pxq_ca_push(uintptr_t v, uintptr_t)
{
    return rb.push(static_cast<uint8_t>(v)) ? 1u : 0u;
}

BENCH_ALIGN static uint32_t pxq_ca_pop(uintptr_t p, uintptr_t)
{
    return rb.pop(*reinterpret_cast<uint8_t *>(p)) ? 1u : 0u;
}

BENCH_ALIGN static uint32_t pxq_ca_push_n(uintptr_t p, uintptr_t n)
{
    return static_cast<uint32_t>(rb.push_n(reinterpret_cast<const uint8_t *>(p), n));
}

BENCH_ALIGN static uint32_t pxq_ca_pop_n(uintptr_t p, uintptr_t n)
{
    return static_cast<uint32_t>(rb.pop_n(reinterpret_cast<uint8_t *>(p), n));
}

/* Zero-copy: get_contiguous_push_area / commit_push and
 * get_contiguous_pop_area / commit_pop. The areas are volatile-qualified for
 * the SPSC topology; a DMA engine writes them as plain memory. */
BENCH_ALIGN static uint32_t pxq_ca_dma_wr_acquire(uintptr_t pp, uintptr_t max)
{
    auto area = rb.get_contiguous_push_area(max);
    *reinterpret_cast<uint8_t **>(pp) = const_cast<uint8_t *>(area.ptr);
    return static_cast<uint32_t>(area.count);
}
BENCH_ALIGN static uint32_t pxq_ca_dma_wr_commit(uintptr_t n, uintptr_t) { rb.commit_push(n); return static_cast<uint32_t>(n); }
BENCH_ALIGN static uint32_t pxq_ca_dma_rd_acquire(uintptr_t pp, uintptr_t max)
{
    auto area = rb.get_contiguous_pop_area(max);
    *reinterpret_cast<const uint8_t **>(pp) = const_cast<const uint8_t *>(area.ptr);
    return static_cast<uint32_t>(area.count);
}
BENCH_ALIGN static uint32_t pxq_ca_dma_rd_release(uintptr_t n, uintptr_t) { rb.commit_pop(n); return static_cast<uint32_t>(n); }

/* bench.h declares the bench's adapters; this one is the DMA test's own: declared here, so that the const object
 * has external linkage (C++ gives a namespace-scope const internal linkage otherwise). */
extern const rb_adapter adapter_pxq_ca;
const rb_adapter adapter_pxq_ca = { pxq_ca_reset, pxq_ca_push, pxq_ca_pop, pxq_ca_push_n, pxq_ca_pop_n, 0, 0,
                                    pxq_ca_dma_wr_acquire, pxq_ca_dma_wr_commit, pxq_ca_dma_rd_acquire, pxq_ca_dma_rd_release };

}
