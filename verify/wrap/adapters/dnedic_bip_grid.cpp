/* DNedic lockfree spsc::BipartiteBuf<T, size> (3.0.1) for the wrap check (tools-v1.10). What it permits: size > 2
 * (bipartite_buf.hpp: static_assert), T trivial (:61), LOCKFREE_CACHE_COHERENT and LOCKFREE_CACHELINE_LENGTH defined
 * by the user (:44-47; false/64 as the benchmark). The indices are reduced at size (bipartite_buf_impl.hpp CalcFree:
 * size - 1 elements free on an empty buffer, wherever the indices are), so a single element always fits below
 * size - 1. Its API is the linear region: WriteAcquire(n) gives n contiguous free elements or nullptr, WriteRelease(n);
 * ReadAcquire() the readable region, ReadRelease(n). Here:
 *   push / pop      WriteAcquire(1) / ReadAcquire() of one element;
 *   push_n / pop_n  a loop of single calls (no block call of its own beyond the regions; 'p', as the benchmark's
 *                   adapters of libraries without one);
 *   zero-copy       the regions themselves: write acquire asks WriteAcquire for the area wanted and, when that is not
 *                   free in one piece, for half of it, down to one element (a region is all of what is asked or
 *                   nothing, its contract); read acquire = ReadAcquire, at most what is asked.
 * The benchmark's adapter (adapters_own/adapter_lockfree_bip.cpp) is not run here: its block calls take one region of
 * all n (the library's contract), which the check's models ('p', 'a') do not describe; its zero-copy calls are these. */
#include <atomic>
#include <cstddef>
#include <cstring>
#include <new>
#include <stdint.h>
#include <string.h>
#include <type_traits>
#include "wrap.h"
#define LOCKFREE_CACHE_COHERENT false
#define LOCKFREE_CACHELINE_LENGTH 64
#include "lockfree/spsc/bipartite_buf.hpp"

namespace {
struct S12 { uint8_t b[12]; };
template <class T> struct El;
template <> struct El<uint8_t> {
    static uint8_t make(uint8_t b) { return b; }
    static bool get(const uint8_t &e, uint8_t &b) { b = e; return true; }
};
template <> struct El<uint32_t> {
    static uint32_t make(uint8_t b) { return 0x01010101u * b; }
    static bool get(const uint32_t &e, uint8_t &b) { b = (uint8_t)e; return e == 0x01010101u * b; }
};
template <> struct El<S12> {
    static S12 make(uint8_t b) { S12 s; memset(s.b, b, sizeof s.b); return s; }
    static bool get(const S12 &e, uint8_t &b) { b = e.b[0]; for (uint8_t x : e.b) if (x != b) return false; return true; }
};

template <class T, size_t N> struct D {
    using Q = lockfree::spsc::BipartiteBuf<T, N>;
    static Q q;
    static void reset() { new (&q) Q(); }
    static uint32_t push(uintptr_t v, uintptr_t)
    {
        T *p = q.WriteAcquire(1);
        if (!p) return 0;
        *p = El<T>::make((uint8_t)v);
        q.WriteRelease(1);
        return 1;
    }
    static uint32_t pop(uintptr_t p, uintptr_t)
    {
        auto r = q.ReadAcquire();
        if (r.second == 0) return 0;
        if (!El<T>::get(r.first[0], *(uint8_t *)p)) wrap_torn = wrap_torn + 1;
        q.ReadRelease(1);
        return 1;
    }
    static uint32_t push_n(uintptr_t p, uintptr_t n)
    {
        uintptr_t i = 0;
        for (; i < n && push(((const uint8_t *)p)[i], 0); i++) {}
        return (uint32_t)i;
    }
    static uint32_t pop_n(uintptr_t p, uintptr_t n)
    {
        uintptr_t i = 0;
        for (; i < n && pop((uintptr_t)((uint8_t *)p + i), 0); i++) {}
        return (uint32_t)i;
    }
    /* zero-copy (uint8_t rows only: the area is bytes) */
    static uint32_t wr_acq(uintptr_t pp, uintptr_t max)
    {
        for (size_t k = max; k >= 1; k /= 2) {
            T *w = q.WriteAcquire(k);
            if (w) { *(uint8_t **)pp = (uint8_t *)w; return (uint32_t)k; }
        }
        *(uint8_t **)pp = nullptr;
        return 0;
    }
    static uint32_t wr_com(uintptr_t n, uintptr_t) { q.WriteRelease(n); return (uint32_t)n; }
    static uint32_t rd_acq(uintptr_t pp, uintptr_t max)
    {
        auto r = q.ReadAcquire();
        *(const uint8_t **)pp = (const uint8_t *)r.first;
        return (uint32_t)(r.second < max ? r.second : max);
    }
    static uint32_t rd_rel(uintptr_t n, uintptr_t) { q.ReadRelease(n); return (uint32_t)n; }
    static const rb_adapter a;
};
template <class T, size_t N> typename D<T, N>::Q D<T, N>::q;
template <class T, size_t N> const rb_adapter D<T, N>::a = std::is_same<T, uint8_t>::value
    ? rb_adapter{ reset, push, pop, push_n, pop_n, 0, 0, wr_acq, wr_com, rd_acq, rd_rel }
    : rb_adapter{ reset, push, pop, push_n, pop_n, 0, 0, 0, 0, 0, 0 };
}   // namespace

#define LFB(T, N) { "DNedic lockfree spsc::BipartiteBuf<" #T ", " #N ">", &D<T, N>::a, N - 1, 'p', 0, 1, 1, nullptr, nullptr }
extern "C" const wrap_target lfb_grid[] = {
    LFB(uint8_t, 3), LFB(uint8_t, 4), LFB(uint8_t, 128), LFB(uint8_t, 1000), LFB(uint8_t, 65536),
    LFB(uint32_t, 128), LFB(S12, 128),
};
extern "C" const int lfb_grid_n = sizeof(lfb_grid) / sizeof(wrap_target);
