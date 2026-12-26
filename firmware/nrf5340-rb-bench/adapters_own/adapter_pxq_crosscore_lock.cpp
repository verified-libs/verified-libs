/* Adapters: pxq-dk/RingBuffer-Cortex 1.7.0, RingBuffer_PackedState in its two-core forms whose locking contexts run
 * on both cores, with a lock that excludes the other core (README.md:359 "contexts on both cores | one context |
 * Topology::CrossCore<Topology::MPSC<CrossCoreLock>>"; :525 "Locking topologies (CrossCore<MPSC<Lock>> etc.) need a
 * lock that excludes the other core: a hardware semaphore (e.g. STM32 HSEM), a hardware spinlock (e.g. RP2040 SIO;
 * on RP2350 mind erratum RP2350-E2), or an LDREX/STREX spinlock where the bus has a global exclusive monitor";
 * :581, the README's own two-core test of MPSC<Lock>, MPSC<Lock, 4> with reserve()/commit() and MPMC<Lock>):
 *   Topology::CrossCore<Topology::MPSC<L>>     producers on both cores, one consumer;
 *   Topology::CrossCore<Topology::MPSC<L, 2>>  the same with producer reservations (reserve, fill, commit);
 *   Topology::CrossCore<Topology::MPMC<L>>     producers and consumers on both cores;
 * each with two locks L:
 *   ldaex  the README's cross-core spinlock as printed (:537-569: LDREX/STREX compare-and-swap with interrupts
 *          masked, acquire on lock, release on unlock), ARMv7-M and ARMv8-M Mainline. The README's requirement that
 *          the exclusives reach the global monitor (:534) is the board's: on the RP2350 the two-core builds mark SRAM
 *          Shareable on both cores (../common/rp2350/board.h board_sram_shareable). ARMv6-M has no LDREX/STREX: there
 *          these adapters are all zero and the library is reported as not available on that core.
 *   sio    a hardware spinlock of the RP2350's SIO, SPINLOCK31 (a read claims it and returns nonzero when it got it,
 *          a write releases it; RP2350 datasheet 3.1.4). Erratum RP2350-E2 (datasheet p. 1373): writes to SIO offsets
 *          0x180-0x1fc are also decoded as writes to the spinlock 128 bytes below; lock 31 is one the datasheet names
 *          as usable normally ("5, 6, 7, 10, 11, and 18 through 31"). With interrupts masked, a DMB after the claim
 *          (acquire) and before the release (release), as the README asks of every cross-core lock (:525). Built for
 *          the RP2350 only (PXQ_SIO=1 from the Makefile line); elsewhere all zero, as above.
 * The lock words: one per buffer, set to 0 in reset() before clear() (clear() takes the lock, :573), while no other
 * context uses the buffer. One image runs on both cores in the two-core test (../rb-mp-stress SMP_MODE=1), so the
 * buffer is constructed once (constinit, as the README's examples).
 *
 * Timed like every other adapter, from one context on one core (as adapter_pxq_crosscore_mp.cpp): the numbers are the
 * cost of the form's own code (the ordering CrossCore adds and the lock), not of traffic between two cores. The
 * calls are those of the pxq MP adapters (push, pop, push_n, pop_n); no zero-copy calls, as in every MP row. The
 * reservation forms have no speed row (as Topology::MPSC reserve/commit on one core): push = reserve(1), write, a pause
 * of 0-31 loop turns taken from the value, commit, as ../rb-mp-stress/adapters_mp.cpp does on one core. */
#include <stdint.h>

#include "RingBuffer_PackedState.h"
#include "bench.h"

#ifndef PXQ_SIO
#define PXQ_SIO 0
#endif

#if defined(__ARM_ARCH_6M__)
extern "C" {
extern const rb_adapter adapter_pxq_xcl_mpsc_ldaex = { 0, 0, 0, 0, 0, 0, 0 };
extern const rb_adapter adapter_pxq_xcl_mpscr_ldaex = { 0, 0, 0, 0, 0, 0, 0 };
extern const rb_adapter adapter_pxq_xcl_mpmc_ldaex = { 0, 0, 0, 0, 0, 0, 0 };
}
#else
/* The README's lock (:544-569), one lock word per buffer; the word's name is a template argument. */
template <uint32_t *W>
struct LdaexLock {
    static constexpr bool cross_core_lock = true;
    static inline __attribute__((always_inline)) uint32_t lock() {
        uint32_t primask;
        __asm__ volatile("mrs %0, primask" : "=r"(primask) :: "memory");
        __asm__ volatile("cpsid i" ::: "memory");   // also excludes ISRs on this core
        for (;;) {
            uint32_t expected = 0;                  // write only after reading it free
            if (__atomic_compare_exchange_n(W, &expected, 1u, true,
                                            __ATOMIC_ACQUIRE, __ATOMIC_RELAXED))
                return primask;
        }
    }
    static inline __attribute__((always_inline)) void unlock(uint32_t primask) {
        __atomic_store_n(W, 0u, __ATOMIC_RELEASE);
        __asm__ volatile("msr primask, %0" :: "r"(primask) : "memory");
    }
};
constinit uint32_t pxq_xcl_word_mpsc_ldaex, pxq_xcl_word_mpscr_ldaex, pxq_xcl_word_mpmc_ldaex;
constinit static RingBuffer_PackedState<uint8_t, RB_SLOTS,
    Topology::CrossCore<Topology::MPSC<LdaexLock<&pxq_xcl_word_mpsc_ldaex>>>> rb_mpsc_ldaex;
constinit static RingBuffer_PackedState<uint8_t, RB_SLOTS,
    Topology::CrossCore<Topology::MPSC<LdaexLock<&pxq_xcl_word_mpscr_ldaex>, 2>>> rb_mpscr_ldaex;
constinit static RingBuffer_PackedState<uint8_t, RB_SLOTS,
    Topology::CrossCore<Topology::MPMC<LdaexLock<&pxq_xcl_word_mpmc_ldaex>>>> rb_mpmc_ldaex;
#endif

#if PXQ_SIO
/* RP2350 SIO SPINLOCK31 (SIO base 0xd0000000, SPINLOCK0 at +0x100). */
#define PXQ_SIO_SPINLOCK31 (*(volatile uint32_t *)0xD000017Cu)
struct SioLock {
    static constexpr bool cross_core_lock = true;
    static inline __attribute__((always_inline)) uint32_t lock() {
        uint32_t primask;
        __asm__ volatile("mrs %0, primask" : "=r"(primask) :: "memory");
        __asm__ volatile("cpsid i" ::: "memory");
        while (PXQ_SIO_SPINLOCK31 == 0u) {}         // a read claims; 0 = held by the other core
        __asm__ volatile("dmb" ::: "memory");       // acquire
        return primask;
    }
    static inline __attribute__((always_inline)) void unlock(uint32_t primask) {
        __asm__ volatile("dmb" ::: "memory");       // release
        PXQ_SIO_SPINLOCK31 = 0u;                    // any write releases
        __asm__ volatile("msr primask, %0" :: "r"(primask) : "memory");
    }
};
/* One hardware lock for the three buffers: only one buffer is in use at a time. reset() releases it. */
constinit static RingBuffer_PackedState<uint8_t, RB_SLOTS, Topology::CrossCore<Topology::MPSC<SioLock>>> rb_mpsc_sio;
constinit static RingBuffer_PackedState<uint8_t, RB_SLOTS, Topology::CrossCore<Topology::MPSC<SioLock, 2>>> rb_mpscr_sio;
constinit static RingBuffer_PackedState<uint8_t, RB_SLOTS, Topology::CrossCore<Topology::MPMC<SioLock>>> rb_mpmc_sio;
#define PXQ_SIO_RESET() (PXQ_SIO_SPINLOCK31 = 0u)
#else
extern "C" {
extern const rb_adapter adapter_pxq_xcl_mpsc_sio = { 0, 0, 0, 0, 0, 0, 0 };
extern const rb_adapter adapter_pxq_xcl_mpscr_sio = { 0, 0, 0, 0, 0, 0, 0 };
extern const rb_adapter adapter_pxq_xcl_mpmc_sio = { 0, 0, 0, 0, 0, 0, 0 };
}
#endif

/* reset: the lock free first (RESET_LOCK), then clear(), which takes it */
#define PXQ_XCL(tag, rb, RESET_LOCK)                                                                              \
    BENCH_ALIGN static void pxq_xcl_##tag##_reset(void) { RESET_LOCK; rb.clear(); }                              \
    BENCH_ALIGN static uint32_t pxq_xcl_##tag##_push(uintptr_t v, uintptr_t)                                      \
    {                                                                                                             \
        return rb.push(static_cast<uint8_t>(v)) ? 1u : 0u;                                                        \
    }                                                                                                             \
    BENCH_ALIGN static uint32_t pxq_xcl_##tag##_pop(uintptr_t p, uintptr_t)                                       \
    {                                                                                                             \
        return rb.pop(*reinterpret_cast<uint8_t *>(p)) ? 1u : 0u;                                                 \
    }                                                                                                             \
    BENCH_ALIGN static uint32_t pxq_xcl_##tag##_push_n(uintptr_t p, uintptr_t n)                                  \
    {                                                                                                             \
        return static_cast<uint32_t>(rb.push_n(reinterpret_cast<const uint8_t *>(p), n));                       \
    }                                                                                                             \
    BENCH_ALIGN static uint32_t pxq_xcl_##tag##_pop_n(uintptr_t p, uintptr_t n)                                   \
    {                                                                                                             \
        return static_cast<uint32_t>(rb.pop_n(reinterpret_cast<uint8_t *>(p), n));                                \
    }                                                                                                             \
    extern const rb_adapter adapter_pxq_xcl_##tag = { pxq_xcl_##tag##_reset, pxq_xcl_##tag##_push,                \
        pxq_xcl_##tag##_pop, pxq_xcl_##tag##_push_n, pxq_xcl_##tag##_pop_n, 0, 0 };

#define PXQ_XCL_RESV(tag, rb, RESET_LOCK)                                                                         \
    BENCH_ALIGN static void pxq_xcl_##tag##_reset(void) { RESET_LOCK; rb.clear(); }                              \
    BENCH_ALIGN static uint32_t pxq_xcl_##tag##_push(uintptr_t v, uintptr_t)                                      \
    {                                                                                                             \
        auto r = rb.reserve(1);                                                                                   \
        if (!r.count) return 0u;                                                                                  \
        r.ptr[0] = static_cast<uint8_t>(v);                                                                       \
        for (volatile uint32_t i = 0; i < ((static_cast<uint32_t>(v) * 37u) & 31u); i++) {}                     \
        rb.commit(r);                                                                                             \
        return 1u;                                                                                                \
    }                                                                                                             \
    BENCH_ALIGN static uint32_t pxq_xcl_##tag##_pop(uintptr_t p, uintptr_t)                                       \
    {                                                                                                             \
        return rb.pop(*reinterpret_cast<uint8_t *>(p)) ? 1u : 0u;                                                 \
    }                                                                                                             \
    extern const rb_adapter adapter_pxq_xcl_##tag = { pxq_xcl_##tag##_reset, pxq_xcl_##tag##_push,                \
        pxq_xcl_##tag##_pop, 0, 0, 0, 0 };

extern "C" {
#if !defined(__ARM_ARCH_6M__)
PXQ_XCL(mpsc_ldaex, rb_mpsc_ldaex, pxq_xcl_word_mpsc_ldaex = 0u)
PXQ_XCL_RESV(mpscr_ldaex, rb_mpscr_ldaex, pxq_xcl_word_mpscr_ldaex = 0u)
PXQ_XCL(mpmc_ldaex, rb_mpmc_ldaex, pxq_xcl_word_mpmc_ldaex = 0u)
#endif
#if PXQ_SIO
PXQ_XCL(mpsc_sio, rb_mpsc_sio, PXQ_SIO_RESET())
PXQ_XCL_RESV(mpscr_sio, rb_mpscr_sio, PXQ_SIO_RESET())
PXQ_XCL(mpmc_sio, rb_mpmc_sio, PXQ_SIO_RESET())
#endif
}
