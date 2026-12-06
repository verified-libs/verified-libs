/* wizard97 Embedded_RingBuf_CPP (RingBufCPP<Type, MaxElements>) for the wrap
 * check. What it permits: any Type and any MaxElements (RingBufCPP.h:6, a
 * size_t template parameter), MaxElements elements held (isFull:
 * _numElements >= MaxElements, RingBufCPP.h:102). Its indices are reduced
 * modulo MaxElements (RingBufCPP.h:39, :150), so no free-running counter
 * wraps. The calls: add(obj) and add(obj, true), which overwrites the oldest
 * when full (RingBufCPP.h:22-46), pull, peek(num) (:78-90), numElements;
 * no block call (the loops of bench.h stand in, as in the benchmark adapter)
 * and no clear (pulling until empty, as the benchmark adapter does).
 * Built twice: W97_LOCKED=0 as shipped for a non-Arduino target (the
 * RB_ATOMIC_START/END of RingBufHelpers.h:47-48 are empty) and W97_LOCKED=1
 * with them implemented as the header asks (:50), as save-and-mask with
 * host_irq.h. Each build includes the header in its own namespace, so the two
 * instantiations stay apart. */
#include <stddef.h>
#include <stdint.h>
#include <string.h>
#include "host_irq.h"
#include "wrap.h"

#ifndef W97_LOCKED
#error "W97_LOCKED must be 0 or 1"
#endif
#if W97_LOCKED
#include "RingBufHelpers.h"
#undef RB_ATOMIC_START
#undef RB_ATOMIC_END
#define RB_ATOMIC_START { uint32_t rb_saved_ = host_irq_save();
#define RB_ATOMIC_END host_irq_restore(rb_saved_); }
#define W97_NS w97_locked
#define W97_TAG "RB_ATOMIC_START/END implemented"
#else
#define W97_NS w97_plain
#define W97_TAG "as shipped"
#endif
namespace W97_NS {
#include "RingBufCPP.h"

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

template <class T, size_t N> struct G {
    static RingBufCPP<T, N> rb;
    static void reset() { T e; while (rb.pull(&e)) {} }
    static uint32_t push(uintptr_t v, uintptr_t) { return rb.add(El<T>::make((uint8_t)v)) ? 1u : 0u; }
    static uint32_t pop(uintptr_t p, uintptr_t)
    {
        T e{};
        if (!rb.pull(&e)) return 0;
        if (!El<T>::get(e, *(uint8_t *)p)) wrap_torn = wrap_torn + 1;
        return 1;
    }
    static uint32_t push_n(uintptr_t p, uintptr_t n)
    {
        uint32_t i = 0;
        while (i < n && push(((const uint8_t *)p)[i], 0)) i++;
        return i;
    }
    static uint32_t pop_n(uintptr_t p, uintptr_t n)
    {
        uint32_t i = 0;
        while (i < n && pop((uintptr_t)((uint8_t *)p + i), 0)) i++;
        return i;
    }
    static uint32_t peek_n(uintptr_t p, uintptr_t n)
    {
        uint32_t i = 0;
        T *e;
        while (i < n && (e = rb.peek(i)) != nullptr) {
            if (!El<T>::get(*e, ((uint8_t *)p)[i])) wrap_torn = wrap_torn + 1;
            i++;
        }
        return i;
    }
    static uint32_t over(uintptr_t v, uintptr_t) { rb.add(El<T>::make((uint8_t)v), true); return 1; }
    static uint32_t size(uintptr_t, uintptr_t) { return (uint32_t)rb.numElements(); }
    static const rb_adapter a;
    static const wrap_extra x;
};
template <class T, size_t N> RingBufCPP<T, N> G<T, N>::rb;
template <class T, size_t N> const rb_adapter G<T, N>::a = { reset, push, pop, push_n, pop_n, 0, 0, 0, 0, 0, 0 };
template <class T, size_t N> const wrap_extra G<T, N>::x = { nullptr, peek_n, nullptr, over, size, nullptr, nullptr, nullptr };
}   // namespace W97_NS

#define CAT2(a, b) a##b
#define CAT(a, b) CAT2(a, b)
#define W_ROW(T, N) { "wizard97 RingBufCPP<" #T ", " #N ">, " W97_TAG, &W97_NS::G<W97_NS::T, N>::a, N, 'p', 0, 1, 0, \
                      &W97_NS::G<W97_NS::T, N>::x, nullptr }
namespace W97_NS { using ::uint8_t; using ::uint32_t; }

extern "C" const wrap_target CAT(W97_NS, _grid)[] = {
    W_ROW(uint8_t, 1),   W_ROW(uint8_t, 2),    W_ROW(uint8_t, 3),    W_ROW(uint8_t, 127),
    W_ROW(uint8_t, 128), W_ROW(uint8_t, 1000), W_ROW(uint8_t, 65536),
    W_ROW(uint32_t, 127), W_ROW(S12, 127),
};
extern "C" const int CAT(W97_NS, _grid_n) = sizeof(CAT(W97_NS, _grid)) / sizeof(wrap_target);
