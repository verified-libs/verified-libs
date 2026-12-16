/* rb_adapter tables for the Rust ring buffers (embassy/src/lib.rs): the harness
 * calls the Rust functions directly through these pointers, as it calls
 * the C and C++ adapters' functions. */
#include "bench.h"

#define RUST_OPS(p)                                                           \
    void p##_reset(void);                                                     \
    uint32_t p##_push(uintptr_t, uintptr_t), p##_pop(uintptr_t, uintptr_t),  \
        p##_push_n(uintptr_t, uintptr_t), p##_pop_n(uintptr_t, uintptr_t);
RUST_OPS(emb)

const rb_adapter adapter_embassy_pipe = { emb_reset, emb_push, emb_pop, emb_push_n, emb_pop_n, 0, 0 };
#if defined(WITH_EMBCH)
/* embassy-sync Channel (src/lib.rs, built with --cfg vl_embch; tools-v1.10.6): the two-interrupt test's library 18,
 * single push and pop only (the Channel has no block call) */
void chn_reset(void);
uint32_t chn_push(uintptr_t, uintptr_t), chn_pop(uintptr_t, uintptr_t);
const rb_adapter adapter_embassy_channel = { chn_reset, chn_push, chn_pop, 0, 0, 0, 0 };
#endif
