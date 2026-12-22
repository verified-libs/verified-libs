/* Adapter: Vanderhell/micoring in its three further SPSC modes (new in v1.0.1, docs/CONCURRENCY.md:9-20): padded
 * (head and tail on lines of their own, MRING_CACHE_LINE_SIZE, the library's default 64 bytes), shadow (each side
 * keeps a copy of the other side's index and reads the real one only when the copy says full or empty) and both. One
 * source, compiled once per mode (libs.mk): the mode's generated mring_config.h first on the include path (fetch-libs.sh),
 * MI_ADAPTER the adapter's name, MI_WANT the mode expected, and the library's functions renamed per mode
 * (micoring_names.h), since every configuration's objects lie in one archive. The calls are adapter_micoring.c's; in
 * the shadow modes push_n and pop_n may move fewer elements than fit or are held (docs/CONCURRENCY.md:72-77), and
 * return that count. */
#include "mring.h"
#include "bench.h"
#include "../adapters_wave2/micoring_zc.inc"

#if MRING_CONCURRENCY_MODE != MI_WANT
#error "micoring is not in the mode this adapter is for: its build/gen/micoring/<mode>/mring_config.h missing or wrong (run fetch-libs.sh)"
#endif

static mring_t ring;
static uint8_t storage[RB_SLOTS];

BENCH_ALIGN static void mring_bench_reset(void) { mring_init(&ring, storage, sizeof storage, RB_SLOTS, 1); mring_bench_zc_reset(); }

BENCH_ALIGN static uint32_t mring_bench_push(uintptr_t v, uintptr_t u)
{
    (void)u;
    uint8_t b = (uint8_t)v;
    return mring_push(&ring, &b) == MRING_OK;
}

BENCH_ALIGN static uint32_t mring_bench_pop(uintptr_t p, uintptr_t u)
{
    (void)u;
    return mring_pop(&ring, (void *)p) == MRING_OK;
}

BENCH_ALIGN static uint32_t mring_bench_push_n(uintptr_t p, uintptr_t n)
{
    size_t done = 0;
    mring_push_many(&ring, (const void *)p, n, &done);
    return (uint32_t)done;
}

BENCH_ALIGN static uint32_t mring_bench_pop_n(uintptr_t p, uintptr_t n)
{
    size_t done = 0;
    mring_pop_many(&ring, (void *)p, n, &done);
    return (uint32_t)done;
}

const rb_adapter MI_ADAPTER = {
    mring_bench_reset, mring_bench_push, mring_bench_pop, mring_bench_push_n, mring_bench_pop_n, 0, 0,
    MRING_BENCH_ZC
};
