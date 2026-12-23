/* Contiki-NG os/lib/ringbuf for the wrap check: sizes that are powers of two and
 * at most 128 (ringbuf.h: "must be a power of two and cannot be larger than 128
 * bytes"), capacity size - 1 (full when (put - get) & mask == mask, ringbuf.c:55),
 * 8-bit put/get reduced by the mask (ringbuf.h: "these must be 8-bit quantities").
 * Optional call: ringbuf_elements. No clear (init again on a used buffer), no
 * static initializer. No block API: single calls in a loop, as the benchmark. */
#include "lib/ringbuf.h"
#include "wrap.h"

#define CK_CFG(N)                                                                                    \
    static struct ringbuf rb_##N;                                                                    \
    static uint8_t d_##N[N];                                                                         \
    static void reset_##N(void) { ringbuf_init(&rb_##N, d_##N, N); }                                 \
    static uint32_t push_##N(uintptr_t v, uintptr_t u) { (void)u; return ringbuf_put(&rb_##N, (uint8_t)v) != 0; } \
    static uint32_t pop_##N(uintptr_t p, uintptr_t u) { (void)u; int c = ringbuf_get(&rb_##N); if (c < 0) return 0; *(uint8_t *)p = (uint8_t)c; return 1; } \
    static uint32_t pushn_##N(uintptr_t p, uintptr_t n) { const uint8_t *s = (const uint8_t *)p; uint32_t i = 0; while (i < n && push_##N(s[i], 0)) i++; return i; } \
    static uint32_t popn_##N(uintptr_t p, uintptr_t n) { uint8_t *d = (uint8_t *)p; uint32_t i = 0; while (i < n && pop_##N((uintptr_t)&d[i], 0)) i++; return i; } \
    static uint32_t el_##N(uintptr_t a, uintptr_t b) { (void)a; (void)b; return (uint32_t)ringbuf_elements(&rb_##N); } \
    static const rb_adapter a_##N = { reset_##N, push_##N, pop_##N, pushn_##N, popn_##N, 0, 0, 0, 0, 0, 0 }; \
    static const wrap_extra x_##N = { 0, 0, 0, 0, el_##N, 0, 0, 0 };

CK_CFG(2)
CK_CFG(4)
CK_CFG(64)
CK_CFG(128)

#define ROW(N) { "Contiki-NG ringbuf size " #N, &a_##N, N - 1, 'p', 8, 1, 1, &x_##N }
const wrap_target contiki_grid[] = { ROW(2), ROW(4), ROW(64), ROW(128) };
const int contiki_grid_n = sizeof contiki_grid / sizeof contiki_grid[0];
