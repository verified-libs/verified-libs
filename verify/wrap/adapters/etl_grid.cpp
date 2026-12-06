/* ETL queue_spsc_isr, queue_spsc_atomic and queue_spsc_locked for the wrap
 * check. The configurations their headers permit: any T; SIZE up to the
 * memory model's counter range (queue_spsc_isr.h:875, :891; queue_spsc_locked.h:926, :942:
 * SIZE <= max; queue_spsc_atomic.h:555: Size <= max - 1, one slot reserved,
 * :551); the memory models SMALL, MEDIUM, LARGE, HUGE (memory_model.h:43-74).
 * Capacity SIZE. No block API: push_n/pop_n loop over single calls (as the
 * benchmark adapters); size(), available() and clear() are the queries. On
 * the host one context runs everything: the isr queue's access lock and the
 * locked queue's lock/unlock functions do nothing. */
#include <new>
#include <stdint.h>
#include <string.h>
#include "etl/queue_spsc_isr.h"
#include "etl/queue_spsc_atomic.h"
#include "etl/queue_spsc_locked.h"
#include "etl/function.h"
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

struct NoAccess { static void lock() {} static void unlock() {} };
void lk() {}
void ulk() {}
using LockFn = etl::function_fv<lk>;
using UnlockFn = etl::function_fv<ulk>;
alignas(LockFn) unsigned char lock_mem[sizeof(LockFn)];
alignas(UnlockFn) unsigned char unlock_mem[sizeof(UnlockFn)];
LockFn *lockp;
UnlockFn *unlockp;

template <class Q> Q *make(void *mem) { return new (mem) Q(); }
template <class Q> Q *make_locked(void *mem)
{
    if (!lockp) { lockp = new (lock_mem) LockFn(); unlockp = new (unlock_mem) UnlockFn(); }
    return new (mem) Q(*lockp, *unlockp);
}

template <class Q, class T, bool LOCKED, int ID> struct EG {
    alignas(Q) static unsigned char mem[sizeof(Q)];
    static Q *q;
    static void reset()
    {
        if (!q) {
            if constexpr (LOCKED) q = make_locked<Q>(mem);
            else q = make<Q>(mem);
        }
        q->clear();
    }
    static uint32_t push(uintptr_t v, uintptr_t) { return q->push(El<T>::make((uint8_t)v)) ? 1u : 0u; }
    static uint32_t pop(uintptr_t p, uintptr_t)
    {
        T e{};
        if (!q->pop(e)) return 0;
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
    static void clear() { q->clear(); }
    static uint32_t size(uintptr_t, uintptr_t) { return (uint32_t)q->size(); }
    static uint32_t room(uintptr_t, uintptr_t) { return (uint32_t)q->available(); }
    static const rb_adapter a;
    static const wrap_extra x;
};
template <class Q, class T, bool L, int ID> alignas(Q) unsigned char EG<Q, T, L, ID>::mem[sizeof(Q)];
template <class Q, class T, bool L, int ID> Q *EG<Q, T, L, ID>::q;
template <class Q, class T, bool L, int ID>
const rb_adapter EG<Q, T, L, ID>::a = { reset, push, pop, push_n, pop_n, 0, 0, 0, 0, 0, 0 };
template <class Q, class T, bool L, int ID>
const wrap_extra EG<Q, T, L, ID>::x = { clear, 0, 0, 0, size, room, 0, 0 };

using etl::memory_model;
#define MM(m) etl::memory_model::MEMORY_MODEL_##m
template <class T, size_t N, size_t M> using QI = etl::queue_spsc_isr<T, N, NoAccess, M>;
template <class T, size_t N, size_t M> using QA = etl::queue_spsc_atomic<T, N, M>;
template <class T, size_t N, size_t M> using QL = etl::queue_spsc_locked<T, N, M>;
} // namespace

#define E_ROW(cls, Q, L, T, N, M, id)                                                                      \
    { "ETL " cls "<" #T ", " #N ", MEMORY_MODEL_" #M ">", &EG<Q<T, N, MM(M)>, T, L, id>::a, N, 'p', 0, 1, 1, \
      &EG<Q<T, N, MM(M)>, T, L, id>::x, nullptr }

extern "C" const wrap_target etl_grid[] = {
    E_ROW("queue_spsc_isr", QI, false, uint8_t, 1, SMALL, 1),
    E_ROW("queue_spsc_isr", QI, false, uint8_t, 255, SMALL, 2),
    E_ROW("queue_spsc_isr", QI, false, uint8_t, 65535, MEDIUM, 3),
    E_ROW("queue_spsc_isr", QI, false, uint8_t, 127, LARGE, 4),
    E_ROW("queue_spsc_isr", QI, false, uint8_t, 1000, LARGE, 5),
    E_ROW("queue_spsc_isr", QI, false, uint8_t, 127, HUGE, 6),
    E_ROW("queue_spsc_isr", QI, false, uint32_t, 127, LARGE, 7),
    E_ROW("queue_spsc_isr", QI, false, S12, 127, LARGE, 8),
    E_ROW("queue_spsc_atomic", QA, false, uint8_t, 1, SMALL, 11),
    E_ROW("queue_spsc_atomic", QA, false, uint8_t, 254, SMALL, 12),
    E_ROW("queue_spsc_atomic", QA, false, uint8_t, 65534, MEDIUM, 13),
    E_ROW("queue_spsc_atomic", QA, false, uint8_t, 127, LARGE, 14),
    E_ROW("queue_spsc_atomic", QA, false, uint8_t, 1000, LARGE, 15),
    E_ROW("queue_spsc_atomic", QA, false, uint8_t, 127, HUGE, 16),
    E_ROW("queue_spsc_atomic", QA, false, uint32_t, 127, LARGE, 17),
    E_ROW("queue_spsc_atomic", QA, false, S12, 127, LARGE, 18),
    E_ROW("queue_spsc_locked", QL, true, uint8_t, 1, SMALL, 21),
    E_ROW("queue_spsc_locked", QL, true, uint8_t, 255, SMALL, 22),
    E_ROW("queue_spsc_locked", QL, true, uint8_t, 65535, MEDIUM, 23),
    E_ROW("queue_spsc_locked", QL, true, uint8_t, 127, LARGE, 24),
    E_ROW("queue_spsc_locked", QL, true, uint8_t, 1000, LARGE, 25),
    E_ROW("queue_spsc_locked", QL, true, uint8_t, 127, HUGE, 26),
    E_ROW("queue_spsc_locked", QL, true, uint32_t, 127, LARGE, 27),
    E_ROW("queue_spsc_locked", QL, true, S12, 127, LARGE, 28),
};
extern "C" const int etl_grid_n = sizeof(etl_grid) / sizeof(etl_grid[0]);
