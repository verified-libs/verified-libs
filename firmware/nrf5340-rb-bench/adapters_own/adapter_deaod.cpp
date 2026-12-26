/* Adapter: deaod/spsc_queue at 16aaae9, deaod::spsc_queue<uint8_t, RB_SLOTS - 1> with its default alignment
 * (128 bytes between producer and consumer data). Since 16aaae9 the queue holds exactly queue_size elements (spare
 * slots of its own keep head and tail apart, README.md:35), so queue_size RB_SLOTS - 1 gives the capacity every
 * adapter of the bench has. Native block calls: write(count, ptr) / read(count, ptr). The queue lives in static
 * storage, built with placement new (no atexit destructor). */
#include <string.h>
#include <new>
#include <stdint.h>
#include "deaod/spsc_queue.hpp"
#include "bench.h"

namespace {
using Q = deaod::spsc_queue<uint8_t, RB_SLOTS - 1>;
alignas(Q) unsigned char q_mem[sizeof(Q)];
Q *q;
}

extern "C" {

BENCH_ALIGN static void dq_reset(void)
{
    if (!q) q = new (q_mem) Q();
    uint8_t b;
    while (q->pop(b)) {}
}
BENCH_ALIGN static uint32_t dq_push(uintptr_t v, uintptr_t) { return q->push(static_cast<uint8_t>(v)) ? 1u : 0u; }
BENCH_ALIGN static uint32_t dq_pop(uintptr_t p, uintptr_t) { return q->pop(*reinterpret_cast<uint8_t *>(p)) ? 1u : 0u; }
BENCH_ALIGN static uint32_t dq_push_n(uintptr_t p, uintptr_t n)
{
    return static_cast<uint32_t>(q->write(n, reinterpret_cast<const uint8_t *>(p)));
}
BENCH_ALIGN static uint32_t dq_pop_n(uintptr_t p, uintptr_t n)
{
    return static_cast<uint32_t>(q->read(n, reinterpret_cast<uint8_t *>(p)));
}

extern const rb_adapter adapter_deaod;   /* not in bench.h: extern for C++ linkage */
const rb_adapter adapter_deaod = { dq_reset, dq_push, dq_pop, dq_push_n, dq_pop_n, 0, 0 };

}
