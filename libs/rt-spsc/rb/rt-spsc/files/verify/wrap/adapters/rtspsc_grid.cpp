/* rt-spsc (rtq::SpscQueue<T, Capacity>) for the wrap check. What it permits:
 * Capacity >= 2 and a power of two (spsc_queue.hpp:44-46), T trivially
 * copyable (:47-49), Capacity elements held (push refuses when
 * next - tail > Capacity, :65). Its indices are free-running size_t, masked
 * at use (:59-67, :99): they wrap at 2^64 on a 64-bit host, which no run
 * reaches, and at 2^32 on a 32-bit one (the i386 run). The calls: push, pop,
 * size; no block call (the loops stand in, as in the benchmark adapter), no
 * peek or clear (reset pops until empty, as the benchmark adapter does). */
#include <stdint.h>
#include <string.h>
#include "rtq/spsc_queue.hpp"
#include "wrap.h"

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

template <class T, std::size_t N> struct R {
    static rtq::SpscQueue<T, N> q;
    static void reset() { T e; while (q.pop(e)) {} }
    static uint32_t push(uintptr_t v, uintptr_t) { return q.push(El<T>::make((uint8_t)v)) ? 1u : 0u; }
    static uint32_t pop(uintptr_t p, uintptr_t)
    {
        T e{};
        if (!q.pop(e)) return 0;
        if (!El<T>::get(e, *(uint8_t *)p)) wrap_torn = wrap_torn + 1;
        return 1;
    }
    static uint32_t push_n(uintptr_t p, uintptr_t n) { uint32_t i = 0; while (i < n && push(((const uint8_t *)p)[i], 0)) i++; return i; }
    static uint32_t pop_n(uintptr_t p, uintptr_t n) { uint32_t i = 0; while (i < n && pop(p + i, 0)) i++; return i; }
    static uint32_t size(uintptr_t, uintptr_t) { return (uint32_t)q.size(); }
    static const rb_adapter a;
    static const wrap_extra x;
};
template <class T, std::size_t N> rtq::SpscQueue<T, N> R<T, N>::q;
template <class T, std::size_t N> const rb_adapter R<T, N>::a = { reset, push, pop, push_n, pop_n, 0, 0, 0, 0, 0, 0 };
template <class T, std::size_t N>
const wrap_extra R<T, N>::x = { nullptr, nullptr, nullptr, nullptr, size, nullptr, nullptr, nullptr };
}   // namespace

#define IDX (sizeof(std::size_t) == 8 ? 64 : 32)
#define RT(T, N) { "rt-spsc SpscQueue<" #T ", " #N ">", &R<T, N>::a, N, 'p', IDX, 1, 0, &R<T, N>::x, nullptr }
extern "C" const wrap_target rtspsc_grid[] = {
    RT(uint8_t, 2), RT(uint8_t, 4), RT(uint8_t, 128), RT(uint8_t, 4096), RT(uint8_t, 65536),
    RT(uint32_t, 128), RT(S12, 128),
};
extern "C" const int rtspsc_grid_n = sizeof(rtspsc_grid) / sizeof(wrap_target);
