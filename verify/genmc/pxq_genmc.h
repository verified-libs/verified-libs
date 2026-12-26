/*
 * pxq RingBuffer_PackedState for the GenMC checks (spsc_cxx.cpp, block_cxx.cpp,
 * mpmc_cxx.cpp): the topology, a lock for the locking topologies, and the
 * library's own settings used here.
 *
 * GenMC runs two free-running threads. pxq's README ("RTOS tasks and threads")
 * says host threads are two cores: Topology::CrossCore<...>, with a lock that
 * excludes the other core where a side is guarded. Its host build of CrossCore
 * reads the state word with acquire and writes head/tail with release ("the
 * form the standard defines ... give that one to C11 analysis tools"). That is
 * the build checked here: RB_ATOMIC_INDEX 1, the default on hosts and on
 * Thumb-2 cores. The volatile build (RB_ATOMIC_INDEX 0, the default on
 * Cortex-M0/M0+/M23) is outside the C/C++ memory model and is not checked here.
 *
 * Topology, chosen with a define:
 *   (none)          CrossCore<SPSC<>>                 (spsc_cxx.cpp, block_cxx.cpp)
 *   PXQ_PLAIN_SPSC  SPSC<>: the one-core topology, across two threads (control:
 *                   the README says the standard calls this a data race; run
 *                   on the copy without signal fences, see run.sh)
 *   PXQ_DMB_OFF     CrossCore<SPSC<>, Dmb::Off>: the library's switch to leave
 *                   the ordering out (control, the same copy)
 *   PXQ_MPSC, PXQ_SPMC, PXQ_MPMC   CrossCore<MPSC|SPMC|MPMC<PxqTestLock>> (mpmc_cxx.cpp)
 *   PXQ_RESERVE     CrossCore<MPSC<PxqTestLock, 2>>: producer reservations
 *
 * Settings: RB_THREAD_SANITIZER=1 (run.sh) is the library's mode for thread
 * analysis tools: readHT() reads tail and head with two 16-bit loads instead of
 * one 32-bit load over both, a mixed-size access the README notes is outside
 * the standard. RB_COPY_LOOP_MAX=255 (run.sh): push_n/pop_n copy with the
 * element loop, never memcpy (GenMC cannot follow memcpy with a run-time
 * length; the blocks here are at most 3 elements, where hosts use the loop
 * anyway).
 */
#pragma once
#include <stddef.h>
#include <stdint.h>
/* pxq includes <atomic> without using it ("not used since 1.6.0 (__atomic
 * builtins); kept for code that relied on it"). In C++20 libstdc++'s <atomic>
 * brings in its thread-waiting code, which does not compile against GenMC's
 * own pthread.h. Its include guard is defined here, so the include is empty;
 * nothing of the library's code changes. */
#define _GLIBCXX_ATOMIC 1
/* The test files define N (the number of values); the header uses N as a
 * template parameter name, so the macro is set aside around the include. */
#pragma push_macro("N")
#undef N
#include "RingBuffer_PackedState.h"
#pragma pop_macro("N")

/* A lock that excludes the other thread, as pxq asks of a cross-core lock: an
 * exchange spin lock with acquire on lock and release on unlock. -DPXQ_NOLOCK
 * makes it lock nothing (control). It is part of the test, not of the library:
 * the release/acquire mutants of the library leave it as it is. */
static uint32_t pxq_lock_word;
struct PxqTestLock {
    static constexpr bool cross_core_lock = true;
    static uint32_t lock()
    {
#ifndef PXQ_NOLOCK
        while (__atomic_exchange_n(&pxq_lock_word, 1u, __ATOMIC_ACQUIRE)) {
        }
#endif
        return 0;
    }
    static void unlock(uint32_t)
    {
#ifndef PXQ_NOLOCK
        __atomic_store_n(&pxq_lock_word, 0u, __ATOMIC_RELEASE);
#endif
    }
};

#if defined(PXQ_PLAIN_SPSC)
using PxqTopo = Topology::SPSC<>;
#elif defined(PXQ_DMB_OFF)
using PxqTopo = Topology::CrossCore<Topology::SPSC<>, Topology::Dmb::Off>;
#elif defined(PXQ_MPSC)
using PxqTopo = Topology::CrossCore<Topology::MPSC<PxqTestLock>>;
#elif defined(PXQ_SPMC)
using PxqTopo = Topology::CrossCore<Topology::SPMC<PxqTestLock>>;
#elif defined(PXQ_MPMC)
using PxqTopo = Topology::CrossCore<Topology::MPMC<PxqTestLock>>;
#elif defined(PXQ_RESERVE)
using PxqTopo = Topology::CrossCore<Topology::MPSC<PxqTestLock, 2>>;
#else
using PxqTopo = Topology::CrossCore<Topology::SPSC<>>;
#endif
