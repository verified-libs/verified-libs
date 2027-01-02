/* polycratia spscring for the wrap check. What it permits: ring<T, Capacity>
 * with Capacity a power of two (spscring.hpp:481), heap_ring<T>::create(n)
 * with n a power of two (:512-517), T move constructible and nothrow
 * destructible (:153-156), elements constructed on push and destroyed on pop
 * (README.md:242). Its indices are free-running size_t, masked at use
 * (README.md:98-99, spscring.hpp:457): they wrap at 2^64 on a 64-bit host,
 * which no run reaches, and at 2^32 on a 32-bit one (the i386 run). The
 * calls: try_push, try_pop, try_push_n (min(n, room), :216-234), try_pop_n,
 * size, and the producer and consumer handles of split() (README.md:196-206)
 * in one row. try_front (:294-310), a pointer to the element the next try_pop
 * returns or nullptr, is called before every pop and compared with what the pop
 * then gives: a difference counts as a torn element. No skip or clear: reset
 * pops until empty, as the benchmark adapter does. The header uses try/catch, so this file is built
 * with exceptions. */
#include <memory>
#include <new>
#include <stdint.h>
#include <string.h>
#include "spscring/spscring.hpp"
#include "wrap.h"

namespace {
struct S12 { uint8_t b[12]; };
long counted_alive;
struct Counted {
    uint8_t v = 0;
    uint32_t magic = 0x5eed;
    Counted() { counted_alive++; }
    Counted(const Counted &o) : v(o.v), magic(o.magic) { counted_alive++; }
    Counted(Counted &&o) noexcept : v(o.v), magic(o.magic) { counted_alive++; }
    Counted &operator=(const Counted &o) { v = o.v; magic = o.magic; return *this; }
    Counted &operator=(Counted &&o) noexcept { v = o.v; magic = o.magic; return *this; }
    ~Counted() { counted_alive--; magic = 0; }
};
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
template <> struct El<Counted> {
    static Counted make(uint8_t b) { Counted c; c.v = b; return c; }
    static bool get(const Counted &e, uint8_t &b) { b = e.v; return e.magic == 0x5eed; }
};

/* try_front before a pop, and after it: the same element, or none when the pop had none */
template <class T> struct Look {
    uint8_t b = 0;   /* before ok, whose initialiser sets it */
    bool any, ok;
    explicit Look(const T *f) : any(f != nullptr), ok(f && El<T>::get(*f, b)) {}
    void same(bool popped, uint8_t v) const { if (popped != any || (popped && (!ok || v != b))) wrap_torn = wrap_torn + 1; }
};

/* where the queue lives: a static ring<T, N>, or a heap_ring<T> made once */
template <class T, std::size_t N> struct Fixed {
    using Q = spscring::ring<T, N>;
    static Q &q() { static Q r; return r; }
};
template <class T, std::size_t N> struct Heap {
    using Q = spscring::heap_ring<T>;
    static Q &q() { static std::unique_ptr<Q> r = Q::create(N); return *r; }
};

template <class T, std::size_t N, class Where> struct P {
    static T tmp[N];
    static void reset() { while (Where::q().try_pop()) {} }
    static uint32_t push(uintptr_t v, uintptr_t) { return Where::q().try_push(El<T>::make((uint8_t)v)) ? 1u : 0u; }
    static uint32_t pop(uintptr_t p, uintptr_t)
    {
        Look<T> f(Where::q().try_front());
        auto e = Where::q().try_pop();
        if (!e) { f.same(false, 0); return 0; }
        if (!El<T>::get(*e, *(uint8_t *)p)) wrap_torn = wrap_torn + 1;
        f.same(true, *(uint8_t *)p);
        return 1;
    }
    static uint32_t push_n(uintptr_t p, uintptr_t n)
    {
        uintptr_t k = n < N ? n : N;   /* more than N never fits; the bytes behind p are only k long */
        for (uintptr_t i = 0; i < k; i++) tmp[i] = El<T>::make(((const uint8_t *)p)[i]);
        return (uint32_t)Where::q().try_push_n(tmp, k);
    }
    static uint32_t pop_n(uintptr_t p, uintptr_t n)
    {
        Look<T> f(Where::q().try_front());
        uint32_t got = (uint32_t)Where::q().try_pop_n(tmp, n < N ? n : N);
        for (uint32_t i = 0; i < got; i++)
            if (!El<T>::get(tmp[i], ((uint8_t *)p)[i])) wrap_torn = wrap_torn + 1;
        if (n) f.same(got != 0, got ? *(uint8_t *)p : 0);
        return got;
    }
    static uint32_t size(uintptr_t, uintptr_t) { return (uint32_t)Where::q().size(); }
    static long alive() { return counted_alive; }
    static const rb_adapter a;
    static const wrap_extra x;
};
template <class T, std::size_t N, class W> T P<T, N, W>::tmp[N];
template <class T, std::size_t N, class W>
const rb_adapter P<T, N, W>::a = { reset, push, pop, push_n, pop_n, 0, 0, 0, 0, 0, 0 };
template <class T, std::size_t N, class W>
const wrap_extra P<T, N, W>::x = { nullptr, nullptr, nullptr, nullptr, size, nullptr, nullptr,
                                   std::is_same<T, Counted>::value ? alive : nullptr };

/* the producer and consumer handles of split(), on a ring<uint8_t, 128> of their own */
struct Split {
    using Q = spscring::ring<uint8_t, 128>;
    static Q q;
    static decltype(q.split()) &h() { static auto s = q.split(); return s; }
    static void reset() { while (h()->second.try_pop()) {} }
    static uint32_t push(uintptr_t v, uintptr_t) { return h()->first.try_push((uint8_t)v) ? 1u : 0u; }
    static uint32_t pop(uintptr_t p, uintptr_t)
    {
        Look<uint8_t> f(h()->second.try_front());
        auto e = h()->second.try_pop();
        f.same(e.has_value(), e ? *e : 0);
        if (!e) return 0;
        *(uint8_t *)p = *e;
        return 1;
    }
    static uint32_t push_n(uintptr_t p, uintptr_t n) { return (uint32_t)h()->first.try_push_n((const uint8_t *)p, n); }
    static uint32_t pop_n(uintptr_t p, uintptr_t n)
    {
        Look<uint8_t> f(h()->second.try_front());
        uint32_t got = (uint32_t)h()->second.try_pop_n((uint8_t *)p, n);
        if (n) f.same(got != 0, got ? *(uint8_t *)p : 0);
        return got;
    }
    static uint32_t size(uintptr_t, uintptr_t) { return (uint32_t)h()->second.size(); }
    static const rb_adapter a;
    static const wrap_extra x;
};
Split::Q Split::q;
const rb_adapter Split::a = { reset, push, pop, push_n, pop_n, 0, 0, 0, 0, 0, 0 };
const wrap_extra Split::x = { nullptr, nullptr, nullptr, nullptr, size, nullptr, nullptr, nullptr };
}   // namespace

#define IDX (sizeof(std::size_t) == 8 ? 64 : 32)
#define PF(T, N) { "polycratia spscring ring<" #T ", " #N ">", &P<T, N, Fixed<T, N>>::a, N, 'p', IDX, 1, 0, &P<T, N, Fixed<T, N>>::x, nullptr }
#define PH(T, N) { "polycratia spscring heap_ring<" #T ">::create(" #N ")", &P<T, N, Heap<T, N>>::a, N, 'p', IDX, 1, 0, &P<T, N, Heap<T, N>>::x, nullptr }

extern "C" const wrap_target polycratia_grid[] = {
    PF(uint8_t, 1), PF(uint8_t, 2), PF(uint8_t, 128), PF(uint8_t, 4096), PF(uint8_t, 65536),
    PF(uint32_t, 128), PF(S12, 128), PF(Counted, 128),
    PH(uint8_t, 2), PH(uint8_t, 128), PH(Counted, 128),
    { "polycratia spscring ring<uint8_t, 128>, split() producer and consumer", &Split::a, 128, 'p', IDX, 1, 0, &Split::x, nullptr },
};
extern "C" const int polycratia_grid_n = sizeof(polycratia_grid) / sizeof(wrap_target);
