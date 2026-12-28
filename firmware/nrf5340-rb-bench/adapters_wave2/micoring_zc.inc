/* micoring's zero-copy interface (mring_zc.h, new in v1.0.1) as the benchmark's four zero-copy calls, included by the
 * adapter of every SPSC mode (adapter_micoring.c, ../adapters_own/adapter_micoring_modes.c). It is a control type of
 * its own, mring_zc_t, beside mring_t: the adapter holds a second ring with storage of its own for these calls, so the
 * copy calls and the zero-copy calls never share a storage (docs/API_REFERENCE.md: "Do not mix copy and reservation
 * control objects over the same backing storage"). One lease per side, as the library allows; contiguous_only, since
 * the call returns one area. A reset gives a new epoch (docs: unique while a stale lease could be presented).
 * Left out of the size build (BENCH_NO_ALIGN): there the figure is what the copy interface adds, as a user of
 * mring_t alone links it. */
#ifndef BENCH_NO_ALIGN
#include "mring_zc.h"

static mring_zc_t zring;
static uint8_t zstorage[RB_SLOTS];
static mring_zc_lease_t zwl, zrl;      /* the producer's, the consumer's */
static uint64_t zepoch;

static void mring_bench_zc_reset(void) { mring_zc_init(&zring, zstorage, sizeof zstorage, RB_SLOTS, 1, ++zepoch); }

BENCH_ALIGN static uint32_t mring_bench_wr_acquire(uintptr_t pp, uintptr_t max)
{
    if (mring_zc_write_reserve(&zring, max, true, &zwl) != MRING_ZC_OK) return 0;
    *(uint8_t **)pp = zwl.spans[0].data;
    return (uint32_t)zwl.count;
}
BENCH_ALIGN static uint32_t mring_bench_wr_commit(uintptr_t n, uintptr_t u)
{
    (void)u;
    return mring_zc_write_commit(&zring, &zwl, n) == MRING_ZC_OK ? (uint32_t)n : 0;
}
BENCH_ALIGN static uint32_t mring_bench_rd_acquire(uintptr_t pp, uintptr_t max)
{
    if (mring_zc_read_reserve(&zring, max, true, &zrl) != MRING_ZC_OK) return 0;
    *(const uint8_t **)pp = zrl.spans[0].data;
    return (uint32_t)zrl.count;
}
BENCH_ALIGN static uint32_t mring_bench_rd_release(uintptr_t n, uintptr_t u)
{
    (void)u;
    return mring_zc_read_release(&zring, &zrl, n) == MRING_ZC_OK ? (uint32_t)n : 0;
}
#define MRING_BENCH_ZC mring_bench_wr_acquire, mring_bench_wr_commit, mring_bench_rd_acquire, mring_bench_rd_release
#else
static void mring_bench_zc_reset(void) {}
#define MRING_BENCH_ZC 0, 0, 0, 0
#endif
