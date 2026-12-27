/* Adapter: diffstorm/cb, default configuration (uint8_t items, the index
 * type and memory barriers chosen by its detection headers, performance
 * mode 0, overwrite off). push_n/pop_n are the library's own block calls,
 * cb_insert_bulk and cb_remove_bulk: each returns the number of items it
 * moved, as push_n/pop_n do. */
#include "cb.h"
#include "bench.h"

static cb ring;
static CbItem storage[RB_SLOTS];

BENCH_ALIGN static void ds_reset(void) { cb_init(&ring, storage, RB_SLOTS); }
BENCH_ALIGN static uint32_t ds_push(uintptr_t v, uintptr_t u) { (void)u; return cb_insert(&ring, (CbItem)v); }
BENCH_ALIGN static uint32_t ds_pop(uintptr_t p, uintptr_t u) { (void)u; return cb_remove(&ring, (CbItem *)p); }
BENCH_ALIGN static uint32_t ds_push_n(uintptr_t p, uintptr_t n) { return cb_insert_bulk(&ring, (const CbItem *)p, (CbIndex)n); }
BENCH_ALIGN static uint32_t ds_pop_n(uintptr_t p, uintptr_t n) { return cb_remove_bulk(&ring, (CbItem *)p, (CbIndex)n); }

const rb_adapter adapter_diffstorm = { ds_reset, ds_push, ds_pop, ds_push_n, ds_pop_n, 0, 0 };
