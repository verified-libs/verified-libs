/* lwrb for the wrap check, one build of lwrb.c (included here
 * with every public name prefixed by LW_PFX, so that the atomic and the
 * LWRB_DISABLE_ATOMIC builds link into one program). Included by
 * lwrb_grid_at.c and lwrb_grid_na.c.
 * The configurations its documentation permits: any size > 0 holding size - 1
 * bytes (lwrb.c:79, :86); lwrb_write/lwrb_read move what fits ('p'),
 * lwrb_write_ex/lwrb_read_ex with LWRB_FLAG_WRITE_ALL/READ_ALL all or nothing
 * ('a', lwrb.c:209, :228, :302, :320); peek, skip, get_free/get_full, reset,
 * the linear-block (zero-copy) calls. lwrb_overwrite is built only with
 * LWRB_DEV (lwrb_ex.c:36: "Do not build if development mode isn't enabled"),
 * so it is not one of the configurations tested. */
#include <stdint.h>
#include <string.h>
#define LWC2(a, b) a##b
#define LWC(a, b) LWC2(a, b)
#define LWN(n) LWC(LW_PFX, n)
#define lwrb_init LWN(init)
#define lwrb_free LWN(free)
#define lwrb_reset LWN(reset)
#define lwrb_set_evt_fn LWN(set_evt_fn)
#define lwrb_set_arg LWN(set_arg)
#define lwrb_is_ready LWN(is_ready)
#define lwrb_get_arg LWN(get_arg)
#define lwrb_get_free LWN(get_free)
#define lwrb_get_full LWN(get_full)
#define lwrb_write LWN(write)
#define lwrb_write_ex LWN(write_ex)
#define lwrb_get_linear_block_write_address LWN(gwa)
#define lwrb_get_linear_block_write_length LWN(gwl)
#define lwrb_advance LWN(advance)
#define lwrb_write_byte LWN(write_byte)
#define lwrb_read LWN(read)
#define lwrb_read_ex LWN(read_ex)
#define lwrb_peek LWN(peek)
#define lwrb_find LWN(find)
#define lwrb_get_linear_block_read_address LWN(gra)
#define lwrb_get_linear_block_read_length LWN(grl)
#define lwrb_skip LWN(skip)
#define lwrb_read_byte LWN(read_byte)
#define lwrb_overwrite LWN(overwrite)
#define lwrb_move LWN(move)
#include "lwrb/lwrb.c"
#include "wrap.h"

/* one configuration: SZ bytes of storage, block rule BR ('p' or 'a') */
#define LW_ROW(ID, SZ, BR)                                                                                   \
    static lwrb_t rb##ID;                                                                                    \
    static uint8_t d##ID[SZ];                                                                                \
    static void rs##ID(void) { lwrb_init(&rb##ID, d##ID, SZ); }                                              \
    static void cl##ID(void) { lwrb_reset(&rb##ID); }                                                        \
    static uint32_t pu##ID(uintptr_t v, uintptr_t u) { (void)u; return lwrb_write_byte(&rb##ID, (uint8_t)v); } \
    static uint32_t po##ID(uintptr_t p, uintptr_t u) { (void)u; return lwrb_read_byte(&rb##ID, (uint8_t *)p); } \
    static uint32_t pn##ID(uintptr_t p, uintptr_t n)                                                         \
    {                                                                                                        \
        if (BR == 'p') return (uint32_t)lwrb_write(&rb##ID, (const void *)p, n);                             \
        lwrb_sz_t k = 0;                                                                                     \
        return lwrb_write_ex(&rb##ID, (const void *)p, n, &k, LWRB_FLAG_WRITE_ALL) ? (uint32_t)k : 0;       \
    }                                                                                                        \
    static uint32_t on##ID(uintptr_t p, uintptr_t n)                                                         \
    {                                                                                                        \
        if (BR == 'p') return (uint32_t)lwrb_read(&rb##ID, (void *)p, n);                                    \
        lwrb_sz_t k = 0;                                                                                     \
        return lwrb_read_ex(&rb##ID, (void *)p, n, &k, LWRB_FLAG_READ_ALL) ? (uint32_t)k : 0;              \
    }                                                                                                        \
    static uint32_t wa##ID(uintptr_t pp, uintptr_t max)                                                      \
    {                                                                                                        \
        lwrb_sz_t len = lwrb_get_linear_block_write_length(&rb##ID);                                         \
        *(uint8_t **)pp = lwrb_get_linear_block_write_address(&rb##ID);                                      \
        return (uint32_t)(len < max ? len : max);                                                            \
    }                                                                                                        \
    static uint32_t wc##ID(uintptr_t n, uintptr_t u) { (void)u; return (uint32_t)lwrb_advance(&rb##ID, n); }  \
    static uint32_t ra##ID(uintptr_t pp, uintptr_t max)                                                      \
    {                                                                                                        \
        lwrb_sz_t len = lwrb_get_linear_block_read_length(&rb##ID);                                          \
        *(const uint8_t **)pp = lwrb_get_linear_block_read_address(&rb##ID);                                 \
        return (uint32_t)(len < max ? len : max);                                                            \
    }                                                                                                        \
    static uint32_t rr##ID(uintptr_t n, uintptr_t u) { (void)u; return (uint32_t)lwrb_skip(&rb##ID, n); }    \
    static uint32_t pk##ID(uintptr_t p, uintptr_t n) { return (uint32_t)lwrb_peek(&rb##ID, 0, (void *)p, n); } \
    static uint32_t sk##ID(uintptr_t n, uintptr_t u) { (void)u; return (uint32_t)lwrb_skip(&rb##ID, n); }    \
    static uint32_t sz##ID(uintptr_t a, uintptr_t b) { (void)a; (void)b; return (uint32_t)lwrb_get_full(&rb##ID); } \
    static uint32_t rm##ID(uintptr_t a, uintptr_t b) { (void)a; (void)b; return (uint32_t)lwrb_get_free(&rb##ID); } \
    static const rb_adapter a##ID = { rs##ID, pu##ID, po##ID, pn##ID, on##ID, 0, 0,                         \
                                      BR == 'p' ? wa##ID : 0, BR == 'p' ? wc##ID : 0,                        \
                                      BR == 'p' ? ra##ID : 0, BR == 'p' ? rr##ID : 0 };                      \
    static const wrap_extra x##ID = { cl##ID, BR == 'p' ? pk##ID : 0, sk##ID, 0, sz##ID, rm##ID, 0, 0 };

LW_ROW(1, 2, 'p')
LW_ROW(2, 3, 'p')
LW_ROW(3, 128, 'p')
LW_ROW(4, 1000, 'p')
LW_ROW(5, 65536, 'p')
LW_ROW(6, 3, 'a')
LW_ROW(7, 128, 'a')
LW_ROW(8, 1000, 'a')

#define LW_T(ID, SZ, BR, what) { "lwrb size " #SZ ", " what ", " LW_BUILD, &a##ID, SZ - 1, BR, 0, 1, 1, &x##ID, 0 }
const wrap_target LWN(grid)[] = {
    LW_T(1, 2, 'p', "write/read"),
    LW_T(2, 3, 'p', "write/read"),
    LW_T(3, 128, 'p', "write/read"),
    LW_T(4, 1000, 'p', "write/read"),
    LW_T(5, 65536, 'p', "write/read"),
    LW_T(6, 3, 'a', "write_ex/read_ex ALL"),
    LW_T(7, 128, 'a', "write_ex/read_ex ALL"),
    LW_T(8, 1000, 'a', "write_ex/read_ex ALL"),
};
const int LWN(grid_n) = sizeof(LWN(grid)) / sizeof(wrap_target);
