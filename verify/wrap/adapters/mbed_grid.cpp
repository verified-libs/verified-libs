/* Mbed CE CircularBuffer (platform/include/platform/CircularBuffer.h, mbed-os-7.1.0, header only) for the wrap
 * check, outside Mbed with the benchmark's shims (shims/mbed; its critical section's two variables are defined by
 * the benchmark adapter, adapter_mbed_cb.cpp, linked in the same build). What it permits:
 * CircularBuffer<T, uint32_t BufferSize, CounterType = uint32_t> (CircularBuffer.h:68), any T, CounterType
 * unsigned (:73-76: unsigned char, short, int, long, long long, :29-53) with BufferSize below 2^bits when it is
 * narrower than 32 bits (:78-82), all BufferSize slots usable (a _full flag, :101-105, :325-338). _head and _tail
 * are CounterType reduced at BufferSize (incrementCounter, :346-357): no free-running counter. "Synchronization
 * level: Interrupt safe" (:65): every call in Mbed's critical section.
 * The calls: push(T) (it overwrites when full, :89-108: as the plain push the adapter asks full() first, as the
 * benchmark adapter does; as the overwrite it is called as it is), push(T *, len) (the block; as the plain block
 * the adapter clamps len to the room first, as the benchmark adapter does; as the block overwrite it is called with
 * pieces of at most the CounterType's range, :115-156, keeping the last BufferSize items of a longer piece), pop(T)
 * and pop(T *, len) (:172-242), peek (checked against the element pop then gives: a difference counts as a torn
 * element), size, empty and full (empty and full checked inside the size query, which returns 0xFFFFFFFF where
 * either disagrees), reset (the clear). */
#include <stdint.h>
#include <string.h>
#include <algorithm>   /* CircularBuffer.h uses std::copy without including it */
#include <limits>
#include "platform/CircularBuffer.h"
#include "wrap.h"

namespace {
struct S12 { uint8_t b[12]; };
template <class T> struct El;
template <> struct El<uint8_t> {
    static uint8_t make(uint8_t b) { return b; }
    static bool get(const uint8_t &e, uint8_t &b) { b = e; return true; }
    static bool same(const uint8_t &x, const uint8_t &y) { return x == y; }
};
template <> struct El<uint32_t> {
    static uint32_t make(uint8_t b) { return 0x01010101u * b; }
    static bool get(const uint32_t &e, uint8_t &b) { b = (uint8_t)e; return e == 0x01010101u * b; }
    static bool same(const uint32_t &x, const uint32_t &y) { return x == y; }
};
template <> struct El<S12> {
    static S12 make(uint8_t b) { S12 s; memset(s.b, b, sizeof s.b); return s; }
    static bool get(const S12 &e, uint8_t &b) { b = e.b[0]; for (uint8_t x : e.b) if (x != b) return false; return true; }
    static bool same(const S12 &x, const S12 &y) { return memcmp(x.b, y.b, sizeof x.b) == 0; }
};

template <class T, uint32_t N, class C> struct M {
    static mbed::CircularBuffer<T, N, C> cb;
    static T tmp[N];
    static constexpr uintptr_t CMAX = (uintptr_t)std::numeric_limits<C>::max();
    static void reset() { cb.reset(); }
    static uint32_t push(uintptr_t v, uintptr_t)
    {
        if (cb.full()) return 0;
        cb.push(El<T>::make((uint8_t)v));
        return 1;
    }
    static uint32_t pop(uintptr_t p, uintptr_t)
    {
        T k{}, e{};
        bool had = cb.peek(k);
        if (!cb.pop(e)) return had ? (wrap_torn = wrap_torn + 1, 0u) : 0u;
        if (!had || !El<T>::same(k, e)) wrap_torn = wrap_torn + 1;
        if (!El<T>::get(e, *(uint8_t *)p)) wrap_torn = wrap_torn + 1;
        return 1;
    }
    static uint32_t push_n(uintptr_t p, uintptr_t n)
    {
        uintptr_t room = N - (uintptr_t)cb.size();
        if (n > room) n = room;
        for (uintptr_t i = 0; i < n; i++) tmp[i] = El<T>::make(((const uint8_t *)p)[i]);
        if (n) cb.push(tmp, (C)n);
        return (uint32_t)n;
    }
    static uint32_t pop_n(uintptr_t p, uintptr_t n)
    {
        if (n > N) n = N;   /* more than N are never there; tmp holds N */
        if (!n) return 0;
        uint32_t got = (uint32_t)cb.pop(tmp, (C)n);
        for (uint32_t i = 0; i < got; i++)
            if (!El<T>::get(tmp[i], ((uint8_t *)p)[i])) wrap_torn = wrap_torn + 1;
        return got;
    }
    static uint32_t over(uintptr_t v, uintptr_t) { cb.push(El<T>::make((uint8_t)v)); return 1; }
    static uint32_t over_n(uintptr_t p, uintptr_t n)
    {
        static T big[(size_t)N + 1];
        uintptr_t done = 0;
        while (done < n) {   /* pieces of at most the counter's range and N + 1 items (one past full) */
            uintptr_t k = n - done;
            if (k > CMAX) k = CMAX;
            if (k > (uintptr_t)N + 1) k = (uintptr_t)N + 1;
            for (uintptr_t i = 0; i < k; i++) big[i] = El<T>::make(((const uint8_t *)p)[done + i]);
            cb.push(big, (C)k);
            done += k;
        }
        return (uint32_t)n;
    }
    static uint32_t size(uintptr_t, uintptr_t)
    {
        uint32_t s = (uint32_t)cb.size();
        if (cb.empty() != (s == 0) || cb.full() != (s == N)) return 0xFFFFFFFFu;
        return s;
    }
    static const rb_adapter a;
    static const wrap_extra x;
};
template <class T, uint32_t N, class C> mbed::CircularBuffer<T, N, C> M<T, N, C>::cb;
template <class T, uint32_t N, class C> T M<T, N, C>::tmp[N];
template <class T, uint32_t N, class C> const rb_adapter M<T, N, C>::a = { reset, push, pop, push_n, pop_n, 0, 0, 0, 0, 0, 0 };
template <class T, uint32_t N, class C>
const wrap_extra M<T, N, C>::x = { reset, nullptr, nullptr, over, size, nullptr, nullptr, nullptr, over_n };
}   // namespace

#define MB(T, N, C) { "Mbed CE CircularBuffer<" #T ", " #N ", " #C ">", &M<T, N, C>::a, N, 'p', 0, 1, 1, &M<T, N, C>::x, nullptr }
extern "C" const wrap_target mbed_grid[] = {
    MB(uint8_t, 1, uint8_t), MB(uint8_t, 2, uint8_t), MB(uint8_t, 127, uint8_t), MB(uint8_t, 255, uint8_t),
    MB(uint8_t, 1, uint16_t), MB(uint8_t, 255, uint16_t), MB(uint8_t, 1000, uint16_t), MB(uint8_t, 65535, uint16_t),
    MB(uint8_t, 1, uint32_t), MB(uint8_t, 2, uint32_t), MB(uint8_t, 128, uint32_t), MB(uint8_t, 1000, uint32_t),
    MB(uint8_t, 65536, uint32_t), MB(uint8_t, 128, unsigned long long),
    MB(uint32_t, 127, uint32_t), MB(S12, 127, uint32_t), MB(S12, 127, uint8_t),
};
extern "C" const int mbed_grid_n = sizeof(mbed_grid) / sizeof(wrap_target);
