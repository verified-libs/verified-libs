/* The C side of a Rust pool (one crate per library, rust/<crate>; the reviewer's ruling of 2026-12-14): the
 * pool_adapter of a crate's C interface. Each crate's own file (rust/<crate>/adapter_<name>.c) uses it once, so an
 * image links exactly its own adapter and crate, and a missing symbol stops the link. What each adapter does around
 * its library is in rust/<crate>/src/lib.rs. */
#ifndef RUST_ADAPTER_H
#define RUST_ADAPTER_H
#include "../pool.h"

#define RUST_ADAPTER(sym, pfx, label)                                                     \
    void pfx##_init(void);                                                                \
    uintptr_t pfx##_alloc(uintptr_t a, uintptr_t b);                                      \
    uint32_t pfx##_free(uintptr_t a, uintptr_t b);                                        \
    void pfx##_region(uintptr_t *lo, uintptr_t *hi);                                      \
    uint32_t pfx##_align(void);                                                           \
    void pfx##_canaries(uint32_t **lo, uint32_t **hi);                                    \
    pool_adapter sym;                                                                     \
    /* C wrappers, so that the descriptor names functions of the adapter's own code (the  \
     * bench's check puts them before the far gap, as the CRC kind's Rust adapter does) */ \
    static uintptr_t pfx##_c_alloc(uintptr_t a, uintptr_t b) { return pfx##_alloc(a, b); } \
    static uint32_t pfx##_c_free(uintptr_t a, uintptr_t b) { return pfx##_free(a, b); }   \
    static void pfx##_c_region(uintptr_t *lo, uintptr_t *hi) { pfx##_region(lo, hi); }    \
    static void pfx##_c_init(void)                                                        \
    {                                                                                     \
        pfx##_init();                                                                     \
        sym.align = pfx##_align();                 /* the Rust side's constants, once known */ \
        pfx##_canaries(&sym.canary_lo, &sym.canary_hi);                                   \
    }                                                                                     \
    pool_adapter sym = { label, pfx##_c_init, pfx##_c_alloc, pfx##_c_free, pfx##_c_region, 1, 0, 0 };

#endif
