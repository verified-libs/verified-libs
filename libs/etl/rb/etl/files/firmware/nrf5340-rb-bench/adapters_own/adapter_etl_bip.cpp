/* Adapter: ETLCPP/etl, etl::bip_buffer_spsc_atomic<uint8_t, RB_SLOTS> ("A fixed capacity bipartite buffer. This
 * buffer supports concurrent access by one producer and one consumer.", include/etl/bip_buffer_spsc_atomic.h:486-487).
 * A bipartite buffer hands out linear regions: write_reserve(max) a writable region of up to max elements,
 * write_commit(region) publishes it (trimmed to what was written); read_reserve(max) / read_commit(region) the same on
 * the reading side.
 *   push / pop      one element: write_reserve(1), write, write_commit; read_reserve(1), read, read_commit.
 *   push_n / pop_n  one region of up to n contiguous elements: write_reserve(n), copy, write_commit; read_reserve(n),
 *                   copy, read_commit. One library call pair each, so a block call moves one contiguous region: where
 *                   the region ends at the end of the buffer it moves fewer elements than asked, and returns that count.
 *   zero-copy       the library's own calls, the region used in place: dma_wr_acquire = write_reserve(max),
 *                   dma_wr_commit = write_commit of the region trimmed to what was written, dma_rd_acquire =
 *                   read_reserve(max), dma_rd_release = read_commit of the region trimmed to what was read.
 * Constructed with placement new in static storage (a plain static would register its destructor with atexit), as
 * the other ETL adapters. */
#include <stdint.h>
#include <string.h>
#include <new>
#include "etl/bip_buffer_spsc_atomic.h"
#include "bench.h"

namespace {
using Bip = etl::bip_buffer_spsc_atomic<uint8_t, RB_SLOTS>;
alignas(Bip) unsigned char bip_mem[sizeof(Bip)];
Bip *bip;
etl::span<uint8_t> wr_region, rd_region;   /* the regions handed out by the zero-copy acquire calls */
}

extern "C" {

BENCH_ALIGN static void etlb_reset(void) { bip = new (bip_mem) Bip(); }
BENCH_ALIGN static uint32_t etlb_push(uintptr_t v, uintptr_t)
{
    etl::span<uint8_t> w = bip->write_reserve(1);
    if (w.size() == 0) return 0u;
    w[0] = static_cast<uint8_t>(v);
    bip->write_commit(w);
    return 1u;
}
BENCH_ALIGN static uint32_t etlb_pop(uintptr_t p, uintptr_t)
{
    etl::span<uint8_t> r = bip->read_reserve(1);
    if (r.size() == 0) return 0u;
    *reinterpret_cast<uint8_t *>(p) = r[0];
    bip->read_commit(r);
    return 1u;
}
BENCH_ALIGN static uint32_t etlb_push_n(uintptr_t p, uintptr_t n)
{
    etl::span<uint8_t> w = bip->write_reserve(n);
    if (w.size() == 0) return 0u;
    memcpy(w.data(), reinterpret_cast<const uint8_t *>(p), w.size());
    bip->write_commit(w);
    return static_cast<uint32_t>(w.size());
}
BENCH_ALIGN static uint32_t etlb_pop_n(uintptr_t p, uintptr_t n)
{
    etl::span<uint8_t> r = bip->read_reserve(n);
    if (r.size() == 0) return 0u;
    memcpy(reinterpret_cast<uint8_t *>(p), r.data(), r.size());
    bip->read_commit(r);
    return static_cast<uint32_t>(r.size());
}
BENCH_ALIGN static uint32_t etlb_dma_wr_acquire(uintptr_t pp, uintptr_t max)
{
    wr_region = bip->write_reserve(max);
    *reinterpret_cast<uint8_t **>(pp) = wr_region.data();
    return static_cast<uint32_t>(wr_region.size());
}
BENCH_ALIGN static uint32_t etlb_dma_wr_commit(uintptr_t n, uintptr_t)
{
    bip->write_commit(wr_region.first(n));
    return static_cast<uint32_t>(n);
}
BENCH_ALIGN static uint32_t etlb_dma_rd_acquire(uintptr_t pp, uintptr_t max)
{
    rd_region = bip->read_reserve(max);
    *reinterpret_cast<const uint8_t **>(pp) = rd_region.data();
    return static_cast<uint32_t>(rd_region.size());
}
BENCH_ALIGN static uint32_t etlb_dma_rd_release(uintptr_t n, uintptr_t)
{
    bip->read_commit(rd_region.first(n));
    return static_cast<uint32_t>(n);
}

extern const rb_adapter adapter_etl_bip = {
    etlb_reset, etlb_push, etlb_pop, etlb_push_n, etlb_pop_n, 0, 0,
    etlb_dma_wr_acquire, etlb_dma_wr_commit, etlb_dma_rd_acquire, etlb_dma_rd_release
};
}
