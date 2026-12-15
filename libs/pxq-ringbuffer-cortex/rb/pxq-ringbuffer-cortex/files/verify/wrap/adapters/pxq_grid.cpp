/* pxq RingBuffer_PackedState for the wrap check: the permitted configurations
 * of its README ("Template Parameters": T any default-constructible type, Size
 * 2..65535 with capacity Size-1; the topologies; RB_ATOMIC_INDEX 0 or 1), each
 * as an rb_adapter plus its optional calls (peek, skip, getCount/getSpace,
 * clear). Built twice, with -DRB_ATOMIC_INDEX=0 and =1 and PXQ_SUFFIX set, so
 * both builds' names differ. HostLock (host_irq.h) stands in for PrimaskLock. */
#include <stdint.h>
#include <string.h>
#include "host_irq.h"
#include "RingBuffer_PackedState.h"
#include "wrap.h"

#ifndef PXQ_SUFFIX
#error "PXQ_SUFFIX must be set"
#endif
#define CAT2(a, b) a##b
#define CAT(a, b) CAT2(a, b)

/* element types: every byte of an element carries the byte pushed */
struct S12 { uint8_t b[12]; };
static long counted_alive;
struct Counted {
    uint8_t v = 0;
    uint32_t magic = 0x5eed;
    Counted() { counted_alive++; }
    Counted(const Counted &o) : v(o.v), magic(o.magic) { counted_alive++; }
    Counted &operator=(const Counted &o) { v = o.v; magic = o.magic; return *this; }
    ~Counted() { counted_alive--; magic = 0; }
};
struct alignas(64) A64 { uint8_t v; uint8_t pad[7]; };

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
template <> struct El<A64> {
    static A64 make(uint8_t b) { A64 a; a.v = b; memset(a.pad, b, sizeof a.pad); return a; }
    static bool get(const A64 &e, uint8_t &b)
    {
        b = e.v;
        if ((uintptr_t)&e % 64) return false;
        for (uint8_t x : e.pad) if (x != b) return false;
        return true;
    }
};

template <class T, unsigned N, class Topo, int ID> struct G {
    using Rb = RingBuffer_PackedState<T, N, Topo>;
    static Rb rb, fresh;
    static T tmp[N];
    static void reset() { rb.clear(); }
    static void clear() { rb.clear(); }
    template <Rb *P> static uint32_t push(uintptr_t v, uintptr_t) { return P->push(El<T>::make((uint8_t)v)) ? 1u : 0u; }
    template <Rb *P> static uint32_t pop(uintptr_t p, uintptr_t)
    {
        T e{};
        if (!P->pop(e)) return 0;
        if (!El<T>::get(e, *(uint8_t *)p)) wrap_torn = wrap_torn + 1;
        return 1;
    }
    template <Rb *P> static uint32_t push_n(uintptr_t p, uintptr_t n)
    {
        if constexpr (sizeof(T) == 1 && !__is_class(T)) return (uint32_t)P->push_n((const T *)p, n);
        else {
            uintptr_t k = n < N ? n : N;   /* more than N never fits; the bytes behind p are only k long */
            for (uintptr_t i = 0; i < k; i++) tmp[i] = El<T>::make(((const uint8_t *)p)[i]);
            return (uint32_t)P->push_n(tmp, n < N ? n : k);
        }
    }
    template <Rb *P> static uint32_t pop_n(uintptr_t p, uintptr_t n)
    {
        if constexpr (sizeof(T) == 1 && !__is_class(T)) return (uint32_t)P->pop_n((T *)p, n);
        else {
            uint32_t got = (uint32_t)P->pop_n(tmp, n < N ? n : N);
            for (uint32_t i = 0; i < got; i++)
                if (!El<T>::get(tmp[i], ((uint8_t *)p)[i])) wrap_torn = wrap_torn + 1;
            return got;
        }
    }
    static uint32_t peek_n(uintptr_t p, uintptr_t n)
    {
        uint32_t i = 0;
        T e{};
        while (i < n && rb.peek(e, i)) {
            if (!El<T>::get(e, ((uint8_t *)p)[i])) wrap_torn = wrap_torn + 1;
            i++;
        }
        return i;
    }
    static uint32_t skip_n(uintptr_t n, uintptr_t) { uint32_t c = (uint32_t)rb.getCount(); rb.skip(n); return c - (uint32_t)rb.getCount(); }
    static uint32_t size(uintptr_t, uintptr_t) { return (uint32_t)rb.getCount(); }
    static uint32_t room(uintptr_t, uintptr_t) { return (uint32_t)rb.getSpace(); }
    static long alive() { return counted_alive; }
    static const rb_adapter fresh_a;
    static const rb_adapter a;
    static const wrap_extra x;
};
template <class T, unsigned N, class Topo, int ID> typename G<T, N, Topo, ID>::Rb G<T, N, Topo, ID>::rb;
template <class T, unsigned N, class Topo, int ID> typename G<T, N, Topo, ID>::Rb G<T, N, Topo, ID>::fresh;
template <class T, unsigned N, class Topo, int ID> T G<T, N, Topo, ID>::tmp[N];
template <class T, unsigned N, class Topo, int ID>
const rb_adapter G<T, N, Topo, ID>::a = { reset, push<&rb>, pop<&rb>, push_n<&rb>, pop_n<&rb>, 0, 0, 0, 0, 0, 0 };
template <class T, unsigned N, class Topo, int ID>
const rb_adapter G<T, N, Topo, ID>::fresh_a = { reset, push<&fresh>, pop<&fresh>, push_n<&fresh>, pop_n<&fresh>, 0, 0, 0, 0, 0, 0 };
template <class T, unsigned N, class Topo, int ID>
const wrap_extra G<T, N, Topo, ID>::x = { clear, peek_n, skip_n, 0, size, room, &fresh_a,
                                          std::is_same<T, Counted>::value ? alive : nullptr };

/* the zero-copy calls (the benchmark adapter's), for byte elements */
template <unsigned N, class Topo, int ID> struct Z {
    using B = G<uint8_t, N, Topo, ID>;
    static uint32_t wa(uintptr_t pp, uintptr_t max)
    {
        auto ar = B::rb.get_contiguous_push_area(max);
        *(uint8_t **)pp = const_cast<uint8_t *>(ar.ptr);
        return (uint32_t)ar.count;
    }
    static uint32_t wc(uintptr_t n, uintptr_t) { B::rb.commit_push(n); return (uint32_t)n; }
    static uint32_t ra(uintptr_t pp, uintptr_t max)
    {
        auto ar = B::rb.get_contiguous_pop_area(max);
        *(const uint8_t **)pp = const_cast<const uint8_t *>(ar.ptr);
        return (uint32_t)ar.count;
    }
    static uint32_t rr(uintptr_t n, uintptr_t) { B::rb.commit_pop(n); return (uint32_t)n; }
    static const rb_adapter a;
};
template <unsigned N, class Topo, int ID>
const rb_adapter Z<N, Topo, ID>::a = { B::reset, B::template push<&B::rb>, B::template pop<&B::rb>, B::template push_n<&B::rb>,
                                       B::template pop_n<&B::rb>, 0, 0, wa, wc, ra, rr };

using SPSC = Topology::SPSC<>;
using NONE = Topology::None<>;
using MPSC = Topology::MPSC<HostLock>;
using SPMC = Topology::SPMC<HostLock>;
using MPMC = Topology::MPMC<HostLock>;
using XC = Topology::CrossCore<Topology::SPSC<>>;
using CA = Topology::CacheAligned<Topology::SPSC<>>;

#define STR2(x) #x
#define STR(x) STR2(x)
#define AI " RB_ATOMIC_INDEX=" STR(RB_ATOMIC_INDEX)
/* name, element, Size, topology, zero-copy (byte elements only) */
#define T_ROW(nm, T, N, Topo, zc, id)                                                                     \
    { "pxq " nm " " #T " Size " #N AI, zc ? &Z<N, Topo, id>::a : &G<T, N, Topo, id>::a, N - 1, 'p', 0, 1, \
      sizeof(T) == 1 && !__is_class(T), &G<T, N, Topo, id>::x }

extern "C" const wrap_target CAT(pxq_grid_, PXQ_SUFFIX)[] = {
    /* SPSC, byte elements, every size class of the README's range */
    T_ROW("SPSC", uint8_t, 2, SPSC, 1, 1),
    T_ROW("SPSC", uint8_t, 3, SPSC, 1, 2),
    T_ROW("SPSC", uint8_t, 128, SPSC, 1, 3),
    T_ROW("SPSC", uint8_t, 255, SPSC, 1, 4),
    T_ROW("SPSC", uint8_t, 1000, SPSC, 1, 5),
    T_ROW("SPSC", uint8_t, 65535, SPSC, 1, 6),
    /* the other topologies, in one context */
    T_ROW("None", uint8_t, 3, NONE, 0, 10),
    T_ROW("None", uint8_t, 128, NONE, 0, 11),
    T_ROW("MPSC", uint8_t, 3, MPSC, 0, 12),
    T_ROW("MPSC", uint8_t, 128, MPSC, 0, 13),
    T_ROW("SPMC", uint8_t, 3, SPMC, 0, 14),
    T_ROW("SPMC", uint8_t, 128, SPMC, 0, 15),
    T_ROW("MPMC", uint8_t, 3, MPMC, 0, 16),
    T_ROW("MPMC", uint8_t, 128, MPMC, 0, 17),
    T_ROW("CrossCore<SPSC>", uint8_t, 3, XC, 1, 18),
    T_ROW("CrossCore<SPSC>", uint8_t, 128, XC, 1, 19),
    T_ROW("CacheAligned<SPSC>", uint8_t, 3, CA, 1, 20),
    T_ROW("CacheAligned<SPSC>", uint8_t, 1000, CA, 1, 21),
    /* element types */
    T_ROW("SPSC", uint32_t, 3, SPSC, 0, 30),
    T_ROW("SPSC", uint32_t, 128, SPSC, 0, 31),
    T_ROW("SPSC", uint32_t, 1000, SPSC, 0, 32),
    T_ROW("SPSC", S12, 3, SPSC, 0, 33),
    T_ROW("SPSC", S12, 128, SPSC, 0, 34),
    T_ROW("SPSC", Counted, 3, SPSC, 0, 35),
    T_ROW("SPSC", Counted, 128, SPSC, 0, 36),
    T_ROW("SPSC", A64, 3, SPSC, 0, 37),
    T_ROW("SPSC", A64, 128, SPSC, 0, 38),
};
extern "C" const int CAT(pxq_grid_n_, PXQ_SUFFIX) = sizeof(CAT(pxq_grid_, PXQ_SUFFIX)) / sizeof(wrap_target);
