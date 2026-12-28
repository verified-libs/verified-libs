/* RIOT sys/tsrb for the wrap check: sizes that are powers of two (tsrb.h:45, :54
 * "must be a power of two"), capacity = size (free-running `unsigned` reads and
 * writes, tsrb.h:38-39). Optional calls: tsrb_peek, tsrb_drop, tsrb_avail,
 * tsrb_free, tsrb_clear; a second object made with the static initializer
 * TSRB_INIT (tsrb.h:43-46), never passed to tsrb_init. Interrupt locking as in the
 * benchmark build (shims/riot/irq.h on the host flag). */
#include "tsrb.h"
#include "wrap.h"

#define RIOT_CFG(N)                                                                                  \
    static uint8_t buf_##N[N], fbuf_##N[N];                                                          \
    static tsrb_t rb_##N, fr_##N = TSRB_INIT(fbuf_##N);                                              \
    static void reset_##N(void) { tsrb_init(&rb_##N, buf_##N, N); }                                  \
    static void clear_##N(void) { tsrb_clear(&rb_##N); }                                             \
    static void nop_##N(void) { }                                                                    \
    static uint32_t push_##N(uintptr_t v, uintptr_t u) { (void)u; return tsrb_add_one(&rb_##N, (uint8_t)v) == 0; } \
    static uint32_t pop_##N(uintptr_t p, uintptr_t u) { (void)u; int c = tsrb_get_one(&rb_##N); if (c < 0) return 0; *(uint8_t *)p = (uint8_t)c; return 1; } \
    static uint32_t pushn_##N(uintptr_t p, uintptr_t n) { return (uint32_t)tsrb_add(&rb_##N, (const uint8_t *)p, n); } \
    static uint32_t popn_##N(uintptr_t p, uintptr_t n) { return (uint32_t)tsrb_get(&rb_##N, (uint8_t *)p, n); } \
    static uint32_t fpush_##N(uintptr_t v, uintptr_t u) { (void)u; return tsrb_add_one(&fr_##N, (uint8_t)v) == 0; } \
    static uint32_t fpop_##N(uintptr_t p, uintptr_t u) { (void)u; int c = tsrb_get_one(&fr_##N); if (c < 0) return 0; *(uint8_t *)p = (uint8_t)c; return 1; } \
    static uint32_t fpushn_##N(uintptr_t p, uintptr_t n) { return (uint32_t)tsrb_add(&fr_##N, (const uint8_t *)p, n); } \
    static uint32_t fpopn_##N(uintptr_t p, uintptr_t n) { return (uint32_t)tsrb_get(&fr_##N, (uint8_t *)p, n); } \
    static uint32_t peek_##N(uintptr_t p, uintptr_t n) { return (uint32_t)tsrb_peek(&rb_##N, (uint8_t *)p, n); } \
    static uint32_t drop_##N(uintptr_t n, uintptr_t u) { (void)u; return (uint32_t)tsrb_drop(&rb_##N, n); } \
    static uint32_t avail_##N(uintptr_t a, uintptr_t b) { (void)a; (void)b; return tsrb_avail(&rb_##N); } \
    static uint32_t free_##N(uintptr_t a, uintptr_t b) { (void)a; (void)b; return tsrb_free(&rb_##N); } \
    static const rb_adapter a_##N = { reset_##N, push_##N, pop_##N, pushn_##N, popn_##N, 0, 0, 0, 0, 0, 0 }; \
    static const rb_adapter f_##N = { nop_##N, fpush_##N, fpop_##N, fpushn_##N, fpopn_##N, 0, 0, 0, 0, 0, 0 }; \
    static const wrap_extra x_##N = { clear_##N, peek_##N, drop_##N, 0, avail_##N, free_##N, &f_##N, 0 };

RIOT_CFG(1)
RIOT_CFG(2)
RIOT_CFG(128)
RIOT_CFG(4096)

#define ROW(N) { "RIOT tsrb size " #N, &a_##N, N, 'p', 32, 1, 1, &x_##N }
const wrap_target riot_grid[] = { ROW(1), ROW(2), ROW(128), ROW(4096) };
const int riot_grid_n = sizeof riot_grid / sizeof riot_grid[0];
