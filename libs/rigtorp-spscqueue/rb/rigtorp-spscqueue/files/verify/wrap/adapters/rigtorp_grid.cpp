/* rigtorp SPSCQueue for the wrap check. The configurations its documentation
 * permits: any T, any capacity ("No artificial type or capacity
 * restrictions", README.md:12); "Zero capacity becomes one" (README.md:70,
 * SPSCQueue.h:59); the actual capacity is capacity() (README.md:107-109,
 * SPSCQueue.h:61-62; std::allocator gives what is asked). No block API:
 * push_n/pop_n loop over try_push/try_pop; size() is the fill. */
#include <new>
#include <stdint.h>
#include <string.h>
#include "rigtorp/SPSCQueue.h"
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

template <class T, size_t REQ, int ID> struct RG {
    using Q = rigtorp::SPSCQueue<T>;
    alignas(Q) static unsigned char mem[sizeof(Q)];
    static Q *q;
    static void reset()
    {
        if (q) { q->~Q(); }
        q = new (mem) Q(REQ);
    }
    static uint32_t push(uintptr_t v, uintptr_t) { return q->try_push(El<T>::make((uint8_t)v)) ? 1u : 0u; }
    static uint32_t pop(uintptr_t p, uintptr_t)
    {
        T e{};
        if (!q->try_pop(e)) return 0;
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
    static uint32_t size(uintptr_t, uintptr_t) { return (uint32_t)q->size(); }
    static uint32_t room(uintptr_t, uintptr_t) { return (uint32_t)(q->capacity() - q->size()); }
    static const rb_adapter a;
    static const wrap_extra x;
};
template <class T, size_t R, int ID> alignas(typename RG<T, R, ID>::Q) unsigned char RG<T, R, ID>::mem[sizeof(typename RG<T, R, ID>::Q)];
template <class T, size_t R, int ID> typename RG<T, R, ID>::Q *RG<T, R, ID>::q;
template <class T, size_t R, int ID> const rb_adapter RG<T, R, ID>::a = { reset, push, pop, push_n, pop_n, 0, 0, 0, 0, 0, 0 };
template <class T, size_t R, int ID> const wrap_extra RG<T, R, ID>::x = { 0, 0, 0, 0, size, room, 0, 0 };
} // namespace

/* room() is capacity() less size(): a query built from two of the library's, checked like the others */
#define R_ROW(T, REQ, CAP, id) \
    { "rigtorp SPSCQueue<" #T ">(" #REQ ")", &RG<T, REQ, id>::a, CAP, 'p', 0, 1, 1, &RG<T, REQ, id>::x, nullptr }

extern "C" const wrap_target rigtorp_grid[] = {
    R_ROW(uint8_t, 0, 1, 1),
    R_ROW(uint8_t, 1, 1, 2),
    R_ROW(uint8_t, 2, 2, 3),
    R_ROW(uint8_t, 127, 127, 4),
    R_ROW(uint8_t, 128, 128, 5),
    R_ROW(uint8_t, 1000, 1000, 6),
    R_ROW(uint8_t, 65536, 65536, 7),
    R_ROW(uint32_t, 127, 127, 8),
    R_ROW(S12, 127, 127, 9),
};
extern "C" const int rigtorp_grid_n = sizeof(rigtorp_grid) / sizeof(rigtorp_grid[0]);
