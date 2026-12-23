/* micoring's zero-copy interface (mring_zc.h, v1.0.1) for the wrap check, one build per concurrency mode (mico_grid.inc
 * says how a mode is chosen), its public names renamed through MZ_PFX. A control type of its own, so every call here,
 * the single ones and the block ones too, goes through reservations of one mring_zc_t: reserve, the bytes, commit or
 * release (docs/API_REFERENCE.md:59-103). head and tail are free-running uint32_t as in mring.c. The calls: write and
 * read reservations of one or two spans, whole and (every third block) completed in part; contiguous_only ones (the
 * zero-copy calls); a cancelled read reservation as peek; reset with a new epoch as clear. In the shadow modes a
 * reservation may be smaller than what fits or is held, so a block repeats it until nothing moves. */
#include <stddef.h>
#include <stdint.h>
#include <string.h>
#define CAT2(a, b) a##b
#define CAT(a, b) CAT2(a, b)
#define mring_zc_init CAT(MZ_PFX, init)
#define mring_zc_reset CAT(MZ_PFX, reset)
#define mring_zc_capacity CAT(MZ_PFX, capacity)
#define mring_zc_element_size CAT(MZ_PFX, element_size)
#define mring_zc_write_reserve CAT(MZ_PFX, write_reserve)
#define mring_zc_write_commit CAT(MZ_PFX, write_commit)
#define mring_zc_write_cancel CAT(MZ_PFX, write_cancel)
#define mring_zc_read_reserve CAT(MZ_PFX, read_reserve)
#define mring_zc_read_release CAT(MZ_PFX, read_release)
#define mring_zc_read_cancel CAT(MZ_PFX, read_cancel)
#define mring_zc_err_str CAT(MZ_PFX, err_str)
#include "mring_zc.c"
#include "wrap.h"

#if MRING_CONCURRENCY_MODE == MRING_CONCURRENCY_SPSC_ATOMIC
#define MZ_MODE "SPSC_ATOMIC"
#elif MRING_CONCURRENCY_MODE == MRING_CONCURRENCY_SPSC_PADDED
#define MZ_MODE "SPSC_PADDED"
#elif MRING_CONCURRENCY_MODE == MRING_CONCURRENCY_SPSC_SHADOW
#define MZ_MODE "SPSC_SHADOW"
#elif MRING_CONCURRENCY_MODE == MRING_CONCURRENCY_SPSC_PADDED_SHADOW
#define MZ_MODE "SPSC_PADDED_SHADOW"
#else
#define MZ_MODE "SINGLE_CONTEXT"
#endif
#define MZ_SHADOW (MRING_CONCURRENCY_MODE == MRING_CONCURRENCY_SPSC_SHADOW || MRING_CONCURRENCY_MODE == MRING_CONCURRENCY_SPSC_PADDED_SHADOW)

/* k elements of es bytes between a reservation's spans (from element k0 on) and b, one byte per element */
static void mz_put(const mring_zc_lease_t *l, size_t es, const uint8_t *b, size_t k)
{
    for (size_t i = 0; i < k; i++) {
        const mring_zc_span_t *s = &l->spans[i >= l->spans[0].count];
        memset(s->data + (i - (i >= l->spans[0].count ? l->spans[0].count : 0)) * es, b[i], es);
    }
}
static void mz_get(const mring_zc_lease_t *l, size_t es, uint8_t *b, size_t k)
{
    for (size_t i = 0; i < k; i++) {
        const mring_zc_span_t *s = &l->spans[i >= l->spans[0].count];
        const uint8_t *e = s->data + (i - (i >= l->spans[0].count ? l->spans[0].count : 0)) * es;
        b[i] = e[0];
        for (size_t j = 1; j < es; j++) if (e[j] != e[0]) wrap_torn = wrap_torn + 1;
    }
}
static uint64_t mz_epoch;
static uint32_t mz_turn;

static uint32_t mz_pushn(mring_zc_t *r, size_t es, const uint8_t *b, size_t n)
{
    size_t done = 0;
    mring_zc_lease_t l;
    while (done < n && mring_zc_write_reserve(r, n - done, false, &l) == MRING_ZC_OK) {
        size_t k = l.count > 1 && ++mz_turn % 3 == 0 ? l.count / 2 : l.count;   /* in part: the rest is free again */
        mz_put(&l, es, b + done, k);
        if (mring_zc_write_commit(r, &l, k) != MRING_ZC_OK) break;
        done += k;
    }
    return (uint32_t)done;
}
static uint32_t mz_popn(mring_zc_t *r, size_t es, uint8_t *b, size_t n)
{
    size_t done = 0;
    mring_zc_lease_t l;
    while (done < n && mring_zc_read_reserve(r, n - done, false, &l) == MRING_ZC_OK) {
        size_t k = l.count > 1 && ++mz_turn % 3 == 0 ? l.count / 2 : l.count;
        mz_get(&l, es, b + done, k);
        if (mring_zc_read_release(r, &l, k) != MRING_ZC_OK) break;
        done += k;
    }
    return (uint32_t)done;
}
static uint32_t mz_peekn(mring_zc_t *r, size_t es, uint8_t *b, size_t n)
{
    mring_zc_lease_t l;
    if (!n || mring_zc_read_reserve(r, n, false, &l) != MRING_ZC_OK) return 0;
    mz_get(&l, es, b, l.count);
    return mring_zc_read_cancel(r, &l) == MRING_ZC_OK ? (uint32_t)l.count : 0;
}

/* one configuration; ZC: the contiguous areas too (one byte per element only: the check fills bytes) */
#define MZ_ROW(ID, CAP, ES, ZC)                                                                            \
    static mring_zc_t r##ID;                                                                               \
    static uint8_t s##ID[(CAP) * (ES)];                                                                    \
    static mring_zc_lease_t wl##ID, rl##ID;                                                                \
    static void rs##ID(void) { mring_zc_init(&r##ID, s##ID, sizeof s##ID, CAP, ES, ++mz_epoch); }          \
    static void cl##ID(void) { mring_zc_reset(&r##ID, ++mz_epoch); }                                       \
    static uint32_t pu##ID(uintptr_t v, uintptr_t u) { (void)u; uint8_t b = (uint8_t)v; return mz_pushn(&r##ID, ES, &b, 1); } \
    static uint32_t po##ID(uintptr_t p, uintptr_t u) { (void)u; return mz_popn(&r##ID, ES, (uint8_t *)p, 1); } \
    static uint32_t pn##ID(uintptr_t p, uintptr_t n) { return mz_pushn(&r##ID, ES, (const uint8_t *)p, n); } \
    static uint32_t on##ID(uintptr_t p, uintptr_t n) { return mz_popn(&r##ID, ES, (uint8_t *)p, n); }      \
    static uint32_t wa##ID(uintptr_t pp, uintptr_t m)                                                      \
    {                                                                                                      \
        if (mring_zc_write_reserve(&r##ID, m, true, &wl##ID) != MRING_ZC_OK) return 0;                     \
        *(uint8_t **)pp = wl##ID.spans[0].data;                                                            \
        return (uint32_t)wl##ID.count;                                                                     \
    }                                                                                                      \
    static uint32_t wc##ID(uintptr_t n, uintptr_t u)                                                       \
    {                                                                                                      \
        (void)u;                                                                                           \
        return n && mring_zc_write_commit(&r##ID, &wl##ID, n) == MRING_ZC_OK ? (uint32_t)n : 0;            \
    }                                                                                                      \
    static uint32_t ra##ID(uintptr_t pp, uintptr_t m)                                                      \
    {                                                                                                      \
        if (mring_zc_read_reserve(&r##ID, m, true, &rl##ID) != MRING_ZC_OK) return 0;                      \
        *(const uint8_t **)pp = rl##ID.spans[0].data;                                                      \
        return (uint32_t)rl##ID.count;                                                                     \
    }                                                                                                      \
    static uint32_t rr##ID(uintptr_t n, uintptr_t u)                                                       \
    {                                                                                                      \
        (void)u;                                                                                           \
        return n && mring_zc_read_release(&r##ID, &rl##ID, n) == MRING_ZC_OK ? (uint32_t)n : 0;            \
    }                                                                                                      \
    static uint32_t pk##ID(uintptr_t p, uintptr_t n) { return mz_peekn(&r##ID, ES, (uint8_t *)p, n); }     \
    static const rb_adapter a##ID = { rs##ID, pu##ID, po##ID, pn##ID, on##ID, 0, 0,                        \
                                      ZC ? wa##ID : 0, ZC ? wc##ID : 0, ZC ? ra##ID : 0, ZC ? rr##ID : 0 }; \
    static const wrap_extra x##ID = { cl##ID, MZ_SHADOW ? 0 : pk##ID, 0, 0, 0, 0, 0, 0 };

#define MZ_T(ID, CAP, ES) { "micoring zero-copy " MZ_MODE ", capacity " #CAP ", element size " #ES, &a##ID, CAP, 'p', 32, 1, 0, &x##ID, 0 }
MZ_ROW(1, 1, 1, 1)
MZ_ROW(2, 2, 1, 1)
MZ_ROW(3, 128, 1, 1)
MZ_ROW(4, 4096, 1, 1)
MZ_ROW(5, 65536, 1, 1)
MZ_ROW(6, 128, 12, 0)
const wrap_target CAT(MZ_PFX, grid)[] = { MZ_T(1, 1, 1), MZ_T(2, 2, 1), MZ_T(3, 128, 1), MZ_T(4, 4096, 1), MZ_T(5, 65536, 1), MZ_T(6, 128, 12) };
const int CAT(MZ_PFX, grid_n) = sizeof CAT(MZ_PFX, grid) / sizeof CAT(MZ_PFX, grid)[0];
