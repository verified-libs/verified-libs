/* Zephyr ring_buf (include/zephyr/sys/ring_buffer.h, v4.5.0, header only) for
 * the wrap check, outside Zephyr with the benchmark's shims. Built four ways
 * (ZG_SMP: as with CONFIG_SMP=y and 2 CPUs; ZG_LARGE: CONFIG_RING_BUFFER_LARGE).
 * What it permits: a size of 0 to RING_BUFFER_MAX_SIZE bytes (UINT16_MAX/2, or
 * UINT32_MAX/4 with CONFIG_RING_BUFFER_LARGE; ring_buffer.h:38-51), all of them
 * usable ("No slot is sacrificed", :57-60). The indices run in [0, 2N)
 * (:83-88, rb_idx_advance) in ring_buf_idx_t (uint16_t, or uint32_t when
 * large): no free-running counter. The byte calls: put, get, peek, size_get,
 * space_get, reset, put_ptr/commit and get_ptr/consume (zero-copy, as in the
 * benchmark adapter), consume as the skip. The item calls (ring_buf_item_put
 * and _get, deprecated in favour of ringq.h but in the header): one item per
 * byte, the byte as the item's value, no data words, 4 bytes an item; a build
 * of its own (ZG_ITEM) with CONFIG_RING_BUFFER, which keeps them. */
#if ZG_SMP
#define CONFIG_SMP 1
#define CONFIG_MP_MAX_NUM_CPUS 2
#endif
#if ZG_LARGE
#define CONFIG_RING_BUFFER_LARGE 1
#endif
#if ZG_ITEM
#define CONFIG_RING_BUFFER 1   /* the item calls are kept only with it (ring_buffer.h, deprecated in 4.5) */
#endif
#include <zephyr/sys/ring_buffer.h>
#include "wrap.h"

#define CAT2(a, b) a##b
#define CAT(a, b) CAT2(a, b)
#define ZB_ROW(ID, SZ)                                                                                     \
    static struct ring_buf r##ID;                                                                          \
    static uint8_t d##ID[(SZ) ? (SZ) : 1];                                                                 \
    static void rs##ID(void) { ring_buf_init(&r##ID, SZ, d##ID); }                                         \
    static void cl##ID(void) { ring_buf_reset(&r##ID); }                                                   \
    static uint32_t pu##ID(uintptr_t v, uintptr_t u) { (void)u; uint8_t b = (uint8_t)v; return ring_buf_put(&r##ID, &b, 1); } \
    static uint32_t po##ID(uintptr_t p, uintptr_t u) { (void)u; return ring_buf_get(&r##ID, (uint8_t *)p, 1); } \
    static uint32_t pn##ID(uintptr_t p, uintptr_t n) { return ring_buf_put(&r##ID, (const uint8_t *)p, n > 0xFFFFFFFFu ? 0xFFFFFFFFu : (uint32_t)n); } \
    static uint32_t on##ID(uintptr_t p, uintptr_t n) { return ring_buf_get(&r##ID, (uint8_t *)p, n > 0xFFFFFFFFu ? 0xFFFFFFFFu : (uint32_t)n); } \
    static uint32_t pk##ID(uintptr_t p, uintptr_t n) { return ring_buf_peek(&r##ID, (uint8_t *)p, n > 0xFFFFFFFFu ? 0xFFFFFFFFu : (uint32_t)n); } \
    static uint32_t sk##ID(uintptr_t n, uintptr_t u)                                                       \
    {                                                                                                      \
        (void)u;                                                                                           \
        uint32_t k = ring_buf_size_get(&r##ID);                                                            \
        if (k > n) k = (uint32_t)n;                                                                        \
        ring_buf_consume(&r##ID, k);                                                                       \
        return k;                                                                                          \
    }                                                                                                      \
    static uint32_t sz##ID(uintptr_t a, uintptr_t b) { (void)a; (void)b; return ring_buf_size_get(&r##ID); } \
    static uint32_t rm##ID(uintptr_t a, uintptr_t b) { (void)a; (void)b; return ring_buf_space_get(&r##ID); } \
    static uint32_t wa##ID(uintptr_t pp, uintptr_t max) { uint32_t l = ring_buf_put_ptr(&r##ID, (uint8_t **)pp, 0); return l < max ? l : (uint32_t)max; } \
    static uint32_t wc##ID(uintptr_t n, uintptr_t u) { (void)u; ring_buf_commit(&r##ID, n); return (uint32_t)n; } \
    static uint32_t ra##ID(uintptr_t pp, uintptr_t max) { uint32_t l = ring_buf_get_ptr(&r##ID, (uint8_t **)pp, 0); return l < max ? l : (uint32_t)max; } \
    static uint32_t rr##ID(uintptr_t n, uintptr_t u) { (void)u; ring_buf_consume(&r##ID, n); return (uint32_t)n; } \
    static const rb_adapter a##ID = { rs##ID, pu##ID, po##ID, pn##ID, on##ID, 0, 0, wa##ID, wc##ID, ra##ID, rr##ID }; \
    static const wrap_extra x##ID = { cl##ID, pk##ID, sk##ID, 0, sz##ID, rm##ID, 0, 0 };

#define ZI_ROW(ID, SZ)                                                                                     \
    static struct ring_buf r##ID;                                                                          \
    static uint8_t d##ID[SZ];                                                                              \
    static void rs##ID(void) { ring_buf_init(&r##ID, SZ, d##ID); }                                         \
    static uint32_t pu##ID(uintptr_t v, uintptr_t u) { (void)u; return ring_buf_item_put(&r##ID, 0, (uint8_t)v, NULL, 0) == 0; } \
    static uint32_t po##ID(uintptr_t p, uintptr_t u)                                                       \
    {                                                                                                      \
        (void)u;                                                                                           \
        uint16_t type;                                                                                     \
        uint8_t s32 = 1;                                                                                   \
        uint32_t w[1];                                                                                     \
        return ring_buf_item_get(&r##ID, &type, (uint8_t *)p, w, &s32) == 0;                               \
    }                                                                                                      \
    static uint32_t pn##ID(uintptr_t p, uintptr_t n) { uint32_t i = 0; while (i < n && pu##ID(((const uint8_t *)p)[i], 0)) i++; return i; } \
    static uint32_t on##ID(uintptr_t p, uintptr_t n) { uint32_t i = 0; while (i < n && po##ID(p + i, 0)) i++; return i; } \
    static const rb_adapter a##ID = { rs##ID, pu##ID, po##ID, pn##ID, on##ID, 0, 0, 0, 0, 0, 0 };

#define STR2(x) #x
#define STR(x) STR2(x)
#if ZG_SMP
#define ZG_M1 ", CONFIG_SMP"
#else
#define ZG_M1 ""
#endif
#if ZG_LARGE
#define ZG_M2 ", CONFIG_RING_BUFFER_LARGE"
#else
#define ZG_M2 ""
#endif
#define ZB_T(ID, SZ) { "Zephyr ring_buf, size " #SZ ZG_M1 ZG_M2, &a##ID, SZ, 'p', 0, 1, 0, &x##ID, 0 }
#define ZI_T(ID, SZ) { "Zephyr ring_buf item API, size " #SZ " (one item per byte)" ZG_M1 ZG_M2, &a##ID, (SZ) / 4, 'p', 0, 1, 0, 0, 0 }

#if ZG_ITEM
ZI_ROW(20, 8)
ZI_ROW(21, 512)
const wrap_target CAT(ZG_PFX, grid)[] = { ZI_T(20, 8), ZI_T(21, 512) };
#else
ZB_ROW(1, 1)
ZB_ROW(2, 2)
ZB_ROW(3, 3)
ZB_ROW(4, 128)
ZB_ROW(5, 1000)
#if ZG_LARGE
ZB_ROW(6, 65536)
ZB_ROW(7, 100000)
#else
ZB_ROW(6, 32767)
#endif
const wrap_target CAT(ZG_PFX, grid)[] = {
    ZB_T(1, 1), ZB_T(2, 2), ZB_T(3, 3), ZB_T(4, 128), ZB_T(5, 1000),
#if ZG_LARGE
    ZB_T(6, 65536), ZB_T(7, 100000),
#else
    ZB_T(6, 32767),
#endif
};
#endif
const int CAT(ZG_PFX, grid_n) = sizeof CAT(ZG_PFX, grid) / sizeof CAT(ZG_PFX, grid)[0];
