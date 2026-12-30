/* rb_adapter tables for the Rust ring buffers (heapless/src/lib.rs): the harness
 * calls the Rust functions directly through these pointers, as it calls
 * the C and C++ adapters' functions. */
#include "bench.h"

#define RUST_OPS(p)                                                           \
    void p##_reset(void);                                                     \
    uint32_t p##_push(uintptr_t, uintptr_t), p##_pop(uintptr_t, uintptr_t),  \
        p##_push_n(uintptr_t, uintptr_t), p##_pop_n(uintptr_t, uintptr_t);
RUST_OPS(hl)
RUST_OPS(hlm)

const rb_adapter adapter_heapless = { hl_reset, hl_push, hl_pop, hl_push_n, hl_pop_n, 0, 0 };
const rb_adapter adapter_heapless_mpmc = { hlm_reset, hlm_push, hlm_pop, hlm_push_n, hlm_pop_n, 0, 0 };
