/* DNedic lockfree spsc::RingBuf<T, size> (3.0.1) for the wrap check. What it
 * permits: size > 2 (ring_buf.hpp: static_assert), T trivial, size - 1
 * elements held; LOCKFREE_CACHE_COHERENT true or false and
 * LOCKFREE_CACHELINE_LENGTH, which the user defines (ring_buf.hpp: #error
 * otherwise; the benchmark builds false/64 as its README advises for
 * embedded systems). The read and write indices are reduced at size
 * (ring_buf_impl.hpp: "Wrap the index if necessary"): no free-running counter.
 * Write, Read, Peek and Skip move all of cnt or nothing ('a' here). Built twice (LF_COHERENT 0
 * and 1), each including the header in its own namespace so the two layouts
 * stay apart. */
#include <array>
#include <new>
#include <span>
#include <atomic>
#include <cstddef>
#include <cstring>
#include <stdint.h>
#include <string.h>
#include <type_traits>
#include "wrap.h"

#ifndef LF_COHERENT
#error "LF_COHERENT must be 0 or 1"
#endif
#if LF_COHERENT
#define LOCKFREE_CACHE_COHERENT true
#define LF_NS lf_coherent
#define LF_TAG "LOCKFREE_CACHE_COHERENT=true"
#else
#define LOCKFREE_CACHE_COHERENT false
#define LF_NS lf_noncoherent
#define LF_TAG "LOCKFREE_CACHE_COHERENT=false"
#endif
#define LOCKFREE_CACHELINE_LENGTH 64
namespace LF_NS {
#include "lockfree/spsc/ring_buf.hpp"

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
    using Q = lockfree::spsc::RingBuf<T, N>;
    static Q q;
    static T tmp[N];
    static void reset() { new (&q) Q(); }
    static uint32_t push(uintptr_t v, uintptr_t) { T e = El<T>::make((uint8_t)v); return q.Write(&e, 1) ? 1u : 0u; }
    static uint32_t pop(uintptr_t p, uintptr_t)
    {
        T e{};
        if (!q.Read(&e, 1)) return 0;
        if (!El<T>::get(e, *(uint8_t *)p)) wrap_torn = wrap_torn + 1;
        return 1;
    }
    /* all or nothing; a count of more than N never fits, and the bytes behind p are only min(n, N) long */
    static uint32_t push_n(uintptr_t p, uintptr_t n)
    {
        if (n > N) return q.Write(tmp, n) ? (uint32_t)n : 0u;   /* refused without reading tmp (n > size - 1) */
        for (uintptr_t i = 0; i < n; i++) tmp[i] = El<T>::make(((const uint8_t *)p)[i]);
        return q.Write(tmp, n) ? (uint32_t)n : 0u;
    }
    static uint32_t pop_n(uintptr_t p, uintptr_t n)
    {
        if (n > N) return q.Read(tmp, n) ? (uint32_t)n : 0u;
        if (!q.Read(tmp, n)) return 0;
        for (uintptr_t i = 0; i < n; i++)
            if (!El<T>::get(tmp[i], ((uint8_t *)p)[i])) wrap_torn = wrap_torn + 1;
        return (uint32_t)n;
    }
    static uint32_t peek_n(uintptr_t p, uintptr_t n)
    {
        if (n > N) return q.Peek(tmp, n) ? (uint32_t)n : 0u;   /* refused (n > size - 1) */
        if (!q.Peek(tmp, n)) return 0;
        for (uintptr_t i = 0; i < n; i++)
            if (!El<T>::get(tmp[i], ((uint8_t *)p)[i])) wrap_torn = wrap_torn + 1;
        return (uint32_t)n;
    }
    static uint32_t skip_n(uintptr_t n, uintptr_t) { return q.Skip(n) ? (uint32_t)n : 0u; }
    static uint32_t size(uintptr_t, uintptr_t) { return (uint32_t)q.GetAvailable(); }
    static uint32_t room(uintptr_t, uintptr_t) { return (uint32_t)q.GetFree(); }
    static const rb_adapter a;
    static const wrap_extra x;
};
template <class T, size_t N> typename D<T, N>::Q D<T, N>::q;
template <class T, size_t N> T D<T, N>::tmp[N];
template <class T, size_t N> const rb_adapter D<T, N>::a = { reset, push, pop, push_n, pop_n, 0, 0, 0, 0, 0, 0 };
template <class T, size_t N>
const wrap_extra D<T, N>::x = { nullptr, peek_n, skip_n, nullptr, size, room, nullptr, nullptr };
using ::uint8_t; using ::uint32_t;
}   // namespace LF_NS

#define CAT2(a, b) a##b
#define CAT(a, b) CAT2(a, b)
#define LFR(T, N) { "DNedic lockfree spsc::RingBuf<" #T ", " #N ">, " LF_TAG, &LF_NS::D<LF_NS::T, N>::a, N - 1, 'a', 0, 1, 1, \
                    &LF_NS::D<LF_NS::T, N>::x, nullptr }
extern "C" const wrap_target CAT(LF_NS, _grid)[] = {
    LFR(uint8_t, 3), LFR(uint8_t, 4), LFR(uint8_t, 128), LFR(uint8_t, 1000), LFR(uint8_t, 65536),
    LFR(uint32_t, 128), LFR(S12, 128),
};
extern "C" const int CAT(LF_NS, _grid_n) = sizeof(CAT(LF_NS, _grid)) / sizeof(wrap_target);
