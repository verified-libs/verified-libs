/* rb_adapter tables for the Rust ring buffers (bbqueue/src/lib.rs): the harness
 * calls the Rust functions directly through these pointers, as it calls
 * the C and C++ adapters' functions. */
#include "bench.h"

#define RUST_OPS(p)                                                           \
    void p##_reset(void);                                                     \
    uint32_t p##_push(uintptr_t, uintptr_t), p##_pop(uintptr_t, uintptr_t),  \
        p##_push_n(uintptr_t, uintptr_t), p##_pop_n(uintptr_t, uintptr_t);
RUST_OPS(bbq)
uint32_t bbq_dma_wr_acquire(uintptr_t, uintptr_t), bbq_dma_wr_commit(uintptr_t, uintptr_t),
    bbq_dma_rd_acquire(uintptr_t, uintptr_t), bbq_dma_rd_release(uintptr_t, uintptr_t);

const rb_adapter adapter_bbqueue = { bbq_reset, bbq_push, bbq_pop, bbq_push_n, bbq_pop_n, 0, 0,
                                     bbq_dma_wr_acquire, bbq_dma_wr_commit, bbq_dma_rd_acquire, bbq_dma_rd_release };
