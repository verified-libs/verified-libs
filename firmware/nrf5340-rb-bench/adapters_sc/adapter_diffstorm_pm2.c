/* diffstorm/cb built with CB_PERFORMANCE_MODE 2: one context only. The
 * library calls mode 2 "single thread only (no interrupts)" and requires a
 * power-of-two size (API_REFERENCE.md:802-805; RB_SLOTS is one): measured
 * for speed and size in one context only.
 * cb.c is compiled here a second time, so its public functions are renamed
 * (cb_* -> cb_pm2_*) to coexist with the default build; the library source
 * itself is unchanged. push_n/pop_n are its block calls, as in the default
 * adapter. */
#define CB_PERFORMANCE_MODE 2
#define cb_clear_error cb_pm2_clear_error
#define cb_dataSize cb_pm2_dataSize
#define cb_dataSize_ex cb_pm2_dataSize_ex
#define cb_error_string cb_pm2_error_string
#define cb_freeSpace cb_pm2_freeSpace
#define cb_freeSpace_ex cb_pm2_freeSpace_ex
#define cb_get_last_error cb_pm2_get_last_error
#define cb_get_overwrite cb_pm2_get_overwrite
#define cb_get_overwrite_ex cb_pm2_get_overwrite_ex
#define cb_get_stats cb_pm2_get_stats
#define cb_init cb_pm2_init
#define cb_init_ex cb_pm2_init_ex
#define cb_insert cb_pm2_insert
#define cb_insert_bulk cb_pm2_insert_bulk
#define cb_insert_bulk_ex cb_pm2_insert_bulk_ex
#define cb_insert_ex cb_pm2_insert_ex
#define cb_insert_timeout cb_pm2_insert_timeout
#define cb_insert_timeout_ex cb_pm2_insert_timeout_ex
#define cb_peek cb_pm2_peek
#define cb_peek_ex cb_pm2_peek_ex
#define cb_remove cb_pm2_remove
#define cb_remove_bulk cb_pm2_remove_bulk
#define cb_remove_bulk_ex cb_pm2_remove_bulk_ex
#define cb_remove_ex cb_pm2_remove_ex
#define cb_remove_timeout cb_pm2_remove_timeout
#define cb_remove_timeout_ex cb_pm2_remove_timeout_ex
#define cb_reset cb_pm2_reset
#define cb_reset_stats cb_pm2_reset_stats
#define cb_sanity_check cb_pm2_sanity_check
#define cb_sanity_check_ex cb_pm2_sanity_check_ex
#define cb_set_overwrite cb_pm2_set_overwrite
#define cb_set_overwrite_ex cb_pm2_set_overwrite_ex
#include "cb.c"
#include "bench.h"

static cb ring;
static CbItem storage[RB_SLOTS];

BENCH_ALIGN static void dp2_reset(void) { cb_init(&ring, storage, RB_SLOTS); }
BENCH_ALIGN static uint32_t dp2_push(uintptr_t v, uintptr_t u) { (void)u; return cb_insert(&ring, (CbItem)v); }
BENCH_ALIGN static uint32_t dp2_pop(uintptr_t p, uintptr_t u) { (void)u; return cb_remove(&ring, (CbItem *)p); }
BENCH_ALIGN static uint32_t dp2_push_n(uintptr_t p, uintptr_t n) { return cb_insert_bulk(&ring, (const CbItem *)p, (CbIndex)n); }
BENCH_ALIGN static uint32_t dp2_pop_n(uintptr_t p, uintptr_t n) { return cb_remove_bulk(&ring, (CbItem *)p, (CbIndex)n); }

const rb_adapter adapter_diffstorm_pm2 = { dp2_reset, dp2_push, dp2_pop, dp2_push_n, dp2_pop_n, 0, 0 };
