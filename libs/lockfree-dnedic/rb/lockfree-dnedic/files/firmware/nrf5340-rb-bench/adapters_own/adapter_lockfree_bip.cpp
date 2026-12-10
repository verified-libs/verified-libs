/* Adapter: DNedic/lockfree 3.0.1, lockfree::spsc::BipartiteBuf<uint8_t, RB_SLOTS> (header only, C++11 atomics;
 * "Lock-free for single consumer single producer scenarios", lockfree/spsc/bipartite_buf.hpp:6; README.md:25 "whenever
 * there is only one thread/interrupt pushing data and another one retrieving it"). A bipartite buffer hands out linear
 * regions: WriteAcquire(n) returns a region of n free elements or nullptr, ReadAcquire() the readable linear region.
 *   push / pop      one element: WriteAcquire(1), write, WriteRelease(1); ReadAcquire(), read one, ReadRelease(1).
 *   push_n          WriteAcquire(n) (all of n, or nothing: the library's own contract for a write), copy, WriteRelease.
 *   pop_n           up to n from the readable region, and once more if the data continues at the start (a region
 *                   ends where the writer wrapped), which is what a user of the library does.
 *   zero-copy       the library's own calls, the region used in place: dma_wr_acquire = WriteAcquire(max),
 *                   dma_wr_commit = WriteRelease, dma_rd_acquire = ReadAcquire (at most max), dma_rd_release =
 *                   ReadRelease. A write region is all of what is asked or nothing (WriteAcquire's contract).
 * Constructed in place in reset() (placement new), as the RingBuf adapter does. */
#include <new>
#include <string.h>
#include "lockfree/lockfree.hpp"
#include "bench.h"

using LBip = lockfree::spsc::BipartiteBuf<uint8_t, RB_SLOTS>;
static LBip lbb;

BENCH_ALIGN static void lfb_reset(void) { new (&lbb) LBip(); }
BENCH_ALIGN static uint32_t lfb_push(uintptr_t v, uintptr_t)
{
    uint8_t *p = lbb.WriteAcquire(1);
    if (!p) return 0u;
    *p = static_cast<uint8_t>(v);
    lbb.WriteRelease(1);
    return 1u;
}
BENCH_ALIGN static uint32_t lfb_pop(uintptr_t p, uintptr_t)
{
    auto r = lbb.ReadAcquire();
    if (r.second == 0) return 0u;
    *reinterpret_cast<uint8_t *>(p) = r.first[0];
    lbb.ReadRelease(1);
    return 1u;
}
BENCH_ALIGN static uint32_t lfb_push_n(uintptr_t p, uintptr_t n)
{
    uint8_t *w = lbb.WriteAcquire(n);
    if (!w) return 0u;
    memcpy(w, reinterpret_cast<const uint8_t *>(p), n);
    lbb.WriteRelease(n);
    return static_cast<uint32_t>(n);
}
BENCH_ALIGN static uint32_t lfb_pop_n(uintptr_t p, uintptr_t n)
{
    uint8_t *d = reinterpret_cast<uint8_t *>(p);
    size_t got = 0;
    for (int part = 0; part < 2 && got < n; part++) {
        auto r = lbb.ReadAcquire();
        if (r.second == 0) break;
        size_t k = r.second < n - got ? r.second : n - got;
        memcpy(d + got, r.first, k);
        lbb.ReadRelease(k);
        got += k;
    }
    return static_cast<uint32_t>(got);
}
BENCH_ALIGN static uint32_t lfb_dma_wr_acquire(uintptr_t pp, uintptr_t max)
{
    uint8_t *w = lbb.WriteAcquire(max);
    *reinterpret_cast<uint8_t **>(pp) = w;
    return w ? static_cast<uint32_t>(max) : 0u;
}
BENCH_ALIGN static uint32_t lfb_dma_wr_commit(uintptr_t n, uintptr_t) { lbb.WriteRelease(n); return static_cast<uint32_t>(n); }
BENCH_ALIGN static uint32_t lfb_dma_rd_acquire(uintptr_t pp, uintptr_t max)
{
    auto r = lbb.ReadAcquire();
    *reinterpret_cast<const uint8_t **>(pp) = r.first;
    return static_cast<uint32_t>(r.second < max ? r.second : max);
}
BENCH_ALIGN static uint32_t lfb_dma_rd_release(uintptr_t n, uintptr_t) { lbb.ReadRelease(n); return static_cast<uint32_t>(n); }

extern "C" const rb_adapter adapter_lockfree_bip = {
    lfb_reset, lfb_push, lfb_pop, lfb_push_n, lfb_pop_n, 0, 0,
    lfb_dma_wr_acquire, lfb_dma_wr_commit, lfb_dma_rd_acquire, lfb_dma_rd_release
};
