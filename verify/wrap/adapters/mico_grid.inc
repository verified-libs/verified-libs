/* micoring (Vanderhell) for the wrap check: one build per concurrency mode,
 * chosen by the mring_config.h first on the include path (the library's own,
 * MRING_CONCURRENCY_SINGLE_CONTEXT, or the benchmark's generated one,
 * MRING_CONCURRENCY_SPSC_ATOMIC, or one of the three further SPSC modes' in a
 * directory of its own; docs/API_REFERENCE.md:21-25), its public names renamed
 * through MI_PFX so the builds link together. What it permits: a capacity
 * that is a power of two, 1 to 2^31 (mring.c: mring_init), any element size,
 * the storage the caller's. head and tail are free-running uint32_t, the slot
 * is counter & mask (mring.c:61, :195): they wrap at 2^32. The calls: push,
 * pop, push_many/pop_many (as many as fit or are held), peek_at(offset) (here
 * one element at each offset), count, free, clear; push_overwrite only in the
 * single-context mode (docs/API_REFERENCE.md:51-52: unsupported in the SPSC ones).
 * In the shadow modes a block call may move fewer elements than fit or are held, at
 * least one when any (docs/CONCURRENCY.md:72-77): there push_n and pop_n repeat the
 * call until nothing moves, as a caller who wants them all does. */
#include <stddef.h>
#include <stdint.h>
#include <string.h>
#define CAT2(a, b) a##b
#define CAT(a, b) CAT2(a, b)
#define mring_err_str CAT(MI_PFX, err_str)
#define mring_init CAT(MI_PFX, init)
#define mring_capacity CAT(MI_PFX, capacity)
#define mring_element_size CAT(MI_PFX, element_size)
#define mring_count CAT(MI_PFX, count)
#define mring_free CAT(MI_PFX, free)
#define mring_is_empty CAT(MI_PFX, is_empty)
#define mring_is_full CAT(MI_PFX, is_full)
#define mring_push CAT(MI_PFX, push)
#define mring_pop CAT(MI_PFX, pop)
#define mring_peek CAT(MI_PFX, peek)
#define mring_peek_at CAT(MI_PFX, peek_at)
#define mring_push_many CAT(MI_PFX, push_many)
#define mring_pop_many CAT(MI_PFX, pop_many)
#define mring_push_overwrite CAT(MI_PFX, push_overwrite)
#define mring_clear CAT(MI_PFX, clear)
#include "mring.c"
#include "wrap.h"

#if MRING_CONCURRENCY_MODE == MRING_CONCURRENCY_SPSC_ATOMIC
#define MI_MODE "SPSC_ATOMIC"
#elif MRING_CONCURRENCY_MODE == MRING_CONCURRENCY_SPSC_PADDED
#define MI_MODE "SPSC_PADDED"
#elif MRING_CONCURRENCY_MODE == MRING_CONCURRENCY_SPSC_SHADOW
#define MI_MODE "SPSC_SHADOW"
#elif MRING_CONCURRENCY_MODE == MRING_CONCURRENCY_SPSC_PADDED_SHADOW
#define MI_MODE "SPSC_PADDED_SHADOW"
#else
#define MI_MODE "SINGLE_CONTEXT"
#endif
#define MI_OVER (MRING_CONCURRENCY_MODE == MRING_CONCURRENCY_SINGLE_CONTEXT)
#define MI_SHADOW (MRING_CONCURRENCY_MODE == MRING_CONCURRENCY_SPSC_SHADOW || MRING_CONCURRENCY_MODE == MRING_CONCURRENCY_SPSC_PADDED_SHADOW)

/* every byte of an element carries the byte pushed */
static int mi_get(const uint8_t *e, size_t es, uint8_t *b)
{
    *b = e[0];
    for (size_t i = 1; i < es; i++) if (e[i] != e[0]) return 0;
    return 1;
}

#define MI_ROW(ID, CAP, ES)                                                                                \
    static mring_t r##ID;                                                                                  \
    static uint8_t s##ID[(CAP) * (ES)];                                                                    \
    static uint8_t t##ID[(CAP) * (ES)];                                                                    \
    static void rs##ID(void) { mring_init(&r##ID, s##ID, sizeof s##ID, CAP, ES); }                         \
    static void cl##ID(void) { mring_clear(&r##ID); }                                                      \
    static uint32_t pu##ID(uintptr_t v, uintptr_t u)                                                       \
    {                                                                                                      \
        (void)u;                                                                                           \
        uint8_t e[ES];                                                                                     \
        memset(e, (int)(uint8_t)v, ES);                                                                    \
        return mring_push(&r##ID, e) == MRING_OK;                                                          \
    }                                                                                                      \
    static uint32_t po##ID(uintptr_t p, uintptr_t u)                                                       \
    {                                                                                                      \
        (void)u;                                                                                           \
        uint8_t e[ES];                                                                                     \
        if (mring_pop(&r##ID, e) != MRING_OK) return 0;                                                    \
        if (!mi_get(e, ES, (uint8_t *)p)) wrap_torn = wrap_torn + 1;                                       \
        return 1;                                                                                          \
    }                                                                                                      \
    static uint32_t pn##ID(uintptr_t p, uintptr_t n)                                                       \
    {                                                                                                      \
        size_t k = n < (CAP) ? n : (CAP), done = 0; /* more than CAP never fits */                         \
        for (size_t i = 0; i < k; i++) memset(t##ID + i * (ES), ((const uint8_t *)p)[i], ES);              \
        mring_push_many(&r##ID, t##ID, k, &done);                                                          \
        for (size_t m = done; MI_SHADOW && m && done < k; done += m)                                       \
            mring_push_many(&r##ID, t##ID + done * (ES), k - done, &m);                                    \
        return (uint32_t)done;                                                                             \
    }                                                                                                      \
    static uint32_t on##ID(uintptr_t p, uintptr_t n)                                                       \
    {                                                                                                      \
        size_t done = 0;                                                                                   \
        size_t k = n < (CAP) ? n : (CAP);                                                                  \
        mring_pop_many(&r##ID, t##ID, k, &done);                                                           \
        for (size_t m = done; MI_SHADOW && m && done < k; done += m)                                       \
            mring_pop_many(&r##ID, t##ID + done * (ES), k - done, &m);                                     \
        for (size_t i = 0; i < done; i++)                                                                  \
            if (!mi_get(t##ID + i * (ES), ES, (uint8_t *)p + i)) wrap_torn = wrap_torn + 1;                \
        return (uint32_t)done;                                                                             \
    }                                                                                                      \
    static uint32_t pk##ID(uintptr_t p, uintptr_t n)                                                       \
    {                                                                                                      \
        uint32_t i = 0;                                                                                    \
        uint8_t e[ES];                                                                                     \
        while (i < n && mring_peek_at(&r##ID, i, e) == MRING_OK) {                                         \
            if (!mi_get(e, ES, (uint8_t *)p + i)) wrap_torn = wrap_torn + 1;                               \
            i++;                                                                                           \
        }                                                                                                  \
        return i;                                                                                          \
    }                                                                                                      \
    static uint32_t ov##ID(uintptr_t v, uintptr_t u)                                                       \
    {                                                                                                      \
        (void)u;                                                                                           \
        uint8_t e[ES];                                                                                     \
        memset(e, (int)(uint8_t)v, ES);                                                                    \
        return mring_push_overwrite(&r##ID, e) == MRING_OK;                                                \
    }                                                                                                      \
    static uint32_t sz##ID(uintptr_t a, uintptr_t b) { (void)a; (void)b; uint32_t c = 0; mring_count(&r##ID, &c); return c; } \
    static uint32_t rm##ID(uintptr_t a, uintptr_t b) { (void)a; (void)b; uint32_t c = 0; mring_free(&r##ID, &c); return c; } \
    static const rb_adapter a##ID = { rs##ID, pu##ID, po##ID, pn##ID, on##ID, 0, 0, 0, 0, 0, 0 };          \
    static const wrap_extra x##ID = { cl##ID, pk##ID, 0, MI_OVER ? ov##ID : 0, sz##ID, rm##ID, 0, 0 };

#define STR2(x) #x
#define STR(x) STR2(x)
#define MI_T(ID, CAP, ES) { "micoring " MI_MODE ", capacity " #CAP ", element size " #ES, &a##ID, CAP, 'p', 32, 1, 0, &x##ID, 0 }
#define MI_GRID                                                                                            \
    MI_ROW(1, 1, 1)                                                                                        \
    MI_ROW(2, 2, 1)                                                                                        \
    MI_ROW(3, 128, 1)                                                                                      \
    MI_ROW(4, 4096, 1)                                                                                     \
    MI_ROW(5, 65536, 1)                                                                                    \
    MI_ROW(6, 128, 4)                                                                                      \
    MI_ROW(7, 128, 12)                                                                                     \
    const wrap_target CAT(MI_PFX, grid)[] = { MI_T(1, 1, 1), MI_T(2, 2, 1), MI_T(3, 128, 1), MI_T(4, 4096, 1), \
                                              MI_T(5, 65536, 1), MI_T(6, 128, 4), MI_T(7, 128, 12) };      \
    const int CAT(MI_PFX, grid_n) = sizeof CAT(MI_PFX, grid) / sizeof CAT(MI_PFX, grid)[0];
