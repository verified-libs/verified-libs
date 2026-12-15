/* ETL bip_buffer_spsc_atomic<T, Size, Memory_Model> for the wrap check (tools-v1.10). What it permits: any T, Size
 * "The maximum capacity of the buffer" (bip_buffer_spsc_atomic.h:489), the memory models SMALL to HUGE for its counters
 * (:490-491, memory_model.h:43-74). Its API is the linear region: write_reserve(max) gives up to max contiguous
 * elements, write_commit publishes them; read_reserve / read_commit the same on the reading side. How many elements it
 * holds depends on where the reader is (get_write_reserve, :203-257): Size while the reader is at the start, Size - 1
 * once it has moved, so a row gives cap = Size - 1 and cap_hi = Size (the check's range: a push must succeed below
 * Size - 1 and fail at Size, order, loss and duplicates checked as always). Here:
 *   push / pop      write_reserve(1) + write_commit / read_reserve(1) + read_commit;
 *   push_n / pop_n  a loop of single calls ('p', as the benchmark's adapters of libraries without a block call);
 *   size(), clear() its own (:116, :447). A capacity range has no exact room or area to check against, so the
 *   zero-copy calls (the regions) are not run here (wrap.cpp refuses cap_hi with them); the ISR test's zero-copy mode
 *   and the benchmark run them. */
#include <new>
#include <stdint.h>
#include <string.h>
#include "etl/bip_buffer_spsc_atomic.h"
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

template <class Q, class T, int ID> struct EB {
    alignas(Q) static unsigned char mem[sizeof(Q)];
    static Q *q;
    static void reset() { if (!q) q = new (mem) Q(); q->clear(); }
    static void clear() { q->clear(); }
    static uint32_t push(uintptr_t v, uintptr_t)
    {
        etl::span<T> w = q->write_reserve(1);
        if (w.size() == 0) return 0;
        w[0] = El<T>::make((uint8_t)v);
        q->write_commit(w);
        return 1;
    }
    static uint32_t pop(uintptr_t p, uintptr_t)
    {
        etl::span<T> r = q->read_reserve(1);
        if (r.size() == 0) return 0;
        if (!El<T>::get(r[0], *(uint8_t *)p)) wrap_torn = wrap_torn + 1;
        q->read_commit(r);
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
    static const rb_adapter a;
    static const wrap_extra x;
};
template <class Q, class T, int ID> alignas(Q) unsigned char EB<Q, T, ID>::mem[sizeof(Q)];
template <class Q, class T, int ID> Q *EB<Q, T, ID>::q;
template <class Q, class T, int ID> const rb_adapter EB<Q, T, ID>::a = { reset, push, pop, push_n, pop_n, 0, 0, 0, 0, 0, 0 };
template <class Q, class T, int ID> const wrap_extra EB<Q, T, ID>::x = { clear, 0, 0, 0, size, 0, 0, 0 };

#define MM(m) etl::memory_model::MEMORY_MODEL_##m
template <class T, size_t N, size_t M> using QB = etl::bip_buffer_spsc_atomic<T, N, M>;
}   // namespace

#define B_ROW(T, N, M, id) \
    { "ETL bip_buffer_spsc_atomic<" #T ", " #N ", MEMORY_MODEL_" #M ">", &EB<QB<T, N, MM(M)>, T, id>::a, N - 1, 'p', 0, 1, 1, \
      &EB<QB<T, N, MM(M)>, T, id>::x, nullptr, N }
extern "C" const wrap_target etlbip_grid[] = {
    B_ROW(uint8_t, 2, SMALL, 1), B_ROW(uint8_t, 255, SMALL, 2), B_ROW(uint8_t, 1000, MEDIUM, 3),
    B_ROW(uint8_t, 128, LARGE, 4), B_ROW(uint8_t, 1000, LARGE, 5), B_ROW(uint8_t, 128, HUGE, 6),
    B_ROW(uint32_t, 128, LARGE, 7), B_ROW(S12, 128, LARGE, 8),
};
extern "C" const int etlbip_grid_n = sizeof(etlbip_grid) / sizeof(etlbip_grid[0]);
