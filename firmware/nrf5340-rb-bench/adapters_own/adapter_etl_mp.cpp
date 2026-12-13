/* Adapters: ETL 20.49.0 (ETLCPP/etl), its two queues for several producers and consumers, in the benchmark's
 * modes for more than one producer or consumer (SET=mp; their own rows, lab/plans/2026-12-04-capability-inventory.md,
 * rule 1). Timed like every other adapter, from one context: the cost of the queue's own code with its lock taken
 * and released, never contended.
 *
 * etl::queue_mpmc_mutex<uint8_t, RB_SLOTS>: every call takes an etl::mutex. With no RTOS named (ETL_TARGET_OS_*)
 * and gcc, etl/mutex.h picks mutex/mutex_gcc_sync.h: a spin lock on a char with __sync_lock_test_and_set, so not
 * for an interrupt (an interrupt that finds it taken spins forever) and a form for threads or cores. ARMv6-M
 * (Cortex-M0+) has no read-modify-write instruction (no LDREX/STREX) and the toolchain ships no libatomic: there
 * the adapter is all zero and the configuration is reported as not available (as ../../rb-mp-stress/
 * adapter_lockfree_mpmc.cpp).
 *
 * etl::queue_lockable<uint8_t, RB_SLOTS>: the user derives from it and gives lock() and unlock(); here, as for
 * queue_spsc_locked (../adapters_wave2/adapter_etl_locked.cpp), they save PRIMASK and disable interrupts, which
 * makes every call safe from main and from interrupts of one core.
 *
 * Neither queue has a block API; push_n/pop_n loop over single calls, as the other ETL adapters do. Both are
 * created with placement new in static storage (their destructors would otherwise need __dso_handle). */
/* ETL takes std::mutex where the C++ library is hosted (ETL_USING_STL, C++11); the bare-metal toolchain's <mutex>
 * has none (no threads), so the build stopped on etl::mutex. ETL_NO_STD_MUTEX, for this file alone (no other object
 * of the archive includes etl/mutex.h), makes etl/mutex.h take mutex_gcc_sync.h, as said above. */
#define ETL_NO_STD_MUTEX 1
#include <stdint.h>
#include <new>
#include "etl/queue_lockable.h"
#include "bench.h"

namespace {

struct Lockable : etl::queue_lockable<uint8_t, RB_SLOTS> {
    mutable uint32_t saved;
    void lock() const override
    {
        uint32_t p;
        __asm volatile("mrs %0, primask\n cpsid i" : "=r"(p) :: "memory");
        saved = p;
    }
    void unlock() const override { __asm volatile("msr primask, %0" :: "r"(saved) : "memory"); }
};
alignas(Lockable) unsigned char lk_mem[sizeof(Lockable)];
Lockable *lk;

} // namespace

extern "C" {

BENCH_ALIGN static void etl_lockable_reset(void)
{
    if (!lk) lk = new (lk_mem) Lockable();
    lk->clear();
}
BENCH_ALIGN static uint32_t etl_lockable_push(uintptr_t v, uintptr_t) { return lk->push(static_cast<uint8_t>(v)) ? 1u : 0u; }
BENCH_ALIGN static uint32_t etl_lockable_pop(uintptr_t p, uintptr_t) { return lk->pop(*reinterpret_cast<uint8_t *>(p)) ? 1u : 0u; }
BENCH_ALIGN static uint32_t etl_lockable_push_n(uintptr_t p, uintptr_t n)
{
    const uint8_t *s = reinterpret_cast<const uint8_t *>(p);
    uintptr_t i = 0;
    while (i < n && lk->push(s[i])) i++;
    return static_cast<uint32_t>(i);
}
BENCH_ALIGN static uint32_t etl_lockable_pop_n(uintptr_t p, uintptr_t n)
{
    uint8_t *d = reinterpret_cast<uint8_t *>(p);
    uintptr_t i = 0;
    while (i < n && lk->pop(d[i])) i++;
    return static_cast<uint32_t>(i);
}

extern const rb_adapter adapter_etl_lockable = { etl_lockable_reset, etl_lockable_push, etl_lockable_pop,
                                          etl_lockable_push_n, etl_lockable_pop_n, 0, 0 };

}

#if defined(__ARM_ARCH_6M__)
extern "C" const rb_adapter adapter_etl_mpmc_mutex = { 0, 0, 0, 0, 0, 0, 0 };
#else
#include "etl/queue_mpmc_mutex.h"

namespace {
using QMutex = etl::queue_mpmc_mutex<uint8_t, RB_SLOTS>;
alignas(QMutex) unsigned char qm_mem[sizeof(QMutex)];
QMutex *qm;
} // namespace

extern "C" {

BENCH_ALIGN static void etl_mpmc_mutex_reset(void)
{
    if (!qm) qm = new (qm_mem) QMutex();
    qm->clear();
}
BENCH_ALIGN static uint32_t etl_mpmc_mutex_push(uintptr_t v, uintptr_t) { return qm->push(static_cast<uint8_t>(v)) ? 1u : 0u; }
BENCH_ALIGN static uint32_t etl_mpmc_mutex_pop(uintptr_t p, uintptr_t) { return qm->pop(*reinterpret_cast<uint8_t *>(p)) ? 1u : 0u; }
BENCH_ALIGN static uint32_t etl_mpmc_mutex_push_n(uintptr_t p, uintptr_t n)
{
    const uint8_t *s = reinterpret_cast<const uint8_t *>(p);
    uintptr_t i = 0;
    while (i < n && qm->push(s[i])) i++;
    return static_cast<uint32_t>(i);
}
BENCH_ALIGN static uint32_t etl_mpmc_mutex_pop_n(uintptr_t p, uintptr_t n)
{
    uint8_t *d = reinterpret_cast<uint8_t *>(p);
    uintptr_t i = 0;
    while (i < n && qm->pop(d[i])) i++;
    return static_cast<uint32_t>(i);
}

extern const rb_adapter adapter_etl_mpmc_mutex = { etl_mpmc_mutex_reset, etl_mpmc_mutex_push, etl_mpmc_mutex_pop,
                                            etl_mpmc_mutex_push_n, etl_mpmc_mutex_pop_n, 0, 0 };

}
#endif
