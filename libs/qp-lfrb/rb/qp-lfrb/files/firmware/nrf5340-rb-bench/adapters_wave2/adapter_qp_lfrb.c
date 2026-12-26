/* Adapter: QuantumLeaps/lock-free-ring-buffer (C11 atomics). push_n/pop_n are the library's own block calls (from
 * v4.1.0, its optional file ring_buf_block.c), RingBuf_put_block and RingBuf_get_block: each returns the number of
 * elements it moved, as push_n/pop_n do. */
#include "ring_buf.h"
#include "bench.h"

static RingBuf rb;
static RingBufElement sto[RB_SLOTS];

BENCH_ALIGN static void qp_reset(void) { RingBuf_ctor(&rb, sto, RB_SLOTS); }
BENCH_ALIGN static uint32_t qp_push(uintptr_t v, uintptr_t u) { (void)u; return RingBuf_put(&rb, (RingBufElement)v); }
BENCH_ALIGN static uint32_t qp_pop(uintptr_t p, uintptr_t u) { (void)u; return RingBuf_get(&rb, (RingBufElement *)p); }
BENCH_ALIGN static uint32_t qp_push_n(uintptr_t p, uintptr_t n) { return RingBuf_put_block(&rb, (const RingBufElement *)p, (RingBufCtr)n); }
BENCH_ALIGN static uint32_t qp_pop_n(uintptr_t p, uintptr_t n) { return RingBuf_get_block(&rb, (RingBufElement *)p, (RingBufCtr)n); }

const rb_adapter adapter_qp_lfrb = { qp_reset, qp_push, qp_pop, qp_push_n, qp_pop_n, 0, 0 };
