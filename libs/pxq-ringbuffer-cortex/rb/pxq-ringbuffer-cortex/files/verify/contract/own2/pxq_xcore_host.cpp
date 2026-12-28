/* pxq RingBuffer_PackedState in its two-core forms with a lock on one side, for the host contract check of the
 * configurations measured on 2026-12-08/09: the benchmark's adapters_own/adapter_pxq_crosscore_mp.cpp with HostLock
 * (host_irq.h) in place of PrimaskLock, which exists only on Cortex-M (as ../pxq_host.cpp does for Topology::MPSC,
 * SPMC, MPMC). OneCoreLock<HostLock> as the README's OneCoreLock<PrimaskLock>: every context that locks runs on the
 * one core the check models (main and its interrupt). */
#include <stdint.h>
#include "host_irq.h"
#include "RingBuffer_PackedState.h"
#include "bench.h"

using RbXMpsc = RingBuffer_PackedState<uint8_t, RB_SLOTS, Topology::CrossCore<Topology::MPSC<Topology::OneCoreLock<HostLock>>>>;
using RbXSpmc = RingBuffer_PackedState<uint8_t, RB_SLOTS, Topology::CrossCore<Topology::SPMC<Topology::OneCoreLock<HostLock>>>>;
static RbXMpsc rb_xmpsc;
static RbXSpmc rb_xspmc;

#define PXQ_ADAPTER(name, rb)                                                                  \
    static void name##_reset(void) { rb.clear(); }                                             \
    static uint32_t name##_push(uintptr_t v, uintptr_t) { return rb.push((uint8_t)v) ? 1u : 0u; } \
    static uint32_t name##_pop(uintptr_t p, uintptr_t) { return rb.pop(*(uint8_t *)p) ? 1u : 0u; } \
    static uint32_t name##_push_n(uintptr_t p, uintptr_t n) { return (uint32_t)rb.push_n((const uint8_t *)p, n); } \
    static uint32_t name##_pop_n(uintptr_t p, uintptr_t n) { return (uint32_t)rb.pop_n((uint8_t *)p, n); }

extern "C" {
PXQ_ADAPTER(h_xmpsc, rb_xmpsc)
PXQ_ADAPTER(h_xspmc, rb_xspmc)
extern const rb_adapter adapter_pxq_h_xcore_mpsc = { h_xmpsc_reset, h_xmpsc_push, h_xmpsc_pop, h_xmpsc_push_n, h_xmpsc_pop_n, 0, 0, 0, 0, 0, 0 };
extern const rb_adapter adapter_pxq_h_xcore_spmc = { h_xspmc_reset, h_xspmc_push, h_xspmc_pop, h_xspmc_push_n, h_xspmc_pop_n, 0, 0, 0, 0, 0, 0 };
}
