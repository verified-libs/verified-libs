/* The Rust ring buffers of the wrap check (WRAP_SET=6): the rb_adapter and
 * wrap_extra tables and the rows, over the functions of the static library in
 * verify/wrap/rust (src/lib.rs: one module per row, C symbols wrap_<row>_<call>).
 *   heapless spsc::Queue<T, N>: capacity N - 1 (spsc.rs:129-130), indices modulo
 *     N (:178-189); size and room from the Consumer's len() and capacity().
 *   bbqueue Churrasco<N>: capacity not stated; by its code N - 1 or N bytes by
 *     where the reader is (cas.rs:88-125): cap N - 1, cap_hi N.
 *   embassy-sync Pipe<CriticalSectionRawMutex, N>: capacity N (pipe.rs:236,
 *     :450-455); clear (:430), len (:457), free_capacity (:464).
 * No index is free-running (idx_bits 0), and no count near SIZE_MAX is tried
 * (huge 0): the Rust side cannot make a slice of that length.
 * The set's own controls: the Rust reference FIFO must pass, its cross_end and
 * one_free mutants must be caught. */
#include <stdint.h>
#include "wrap.h"

/* the critical section of embassy-sync's mutex on the host flag (rust/src/cs.rs) */
uint32_t vl_host_irq_save(void) { return host_irq_save(); }
void vl_host_irq_restore(uint32_t p) { host_irq_restore(p); }

long wrap_rust_alive(void);

/* The host target's precompiled `core` refers to Rust's unwinding personality routine, which a
 * no_std static library does not define. The crate is built with panic = "abort" (Cargo.toml),
 * so nothing unwinds and it is never called; it only has to exist for the link. */
void rust_eh_personality(void) { }

#define RS_DECL(r)                                                                                     \
    void wrap_##r##_reset(void);                                                                       \
    uint32_t wrap_##r##_push(uintptr_t, uintptr_t), wrap_##r##_pop(uintptr_t, uintptr_t),             \
        wrap_##r##_push_n(uintptr_t, uintptr_t), wrap_##r##_pop_n(uintptr_t, uintptr_t);               \
    static const rb_adapter a_##r = { wrap_##r##_reset, wrap_##r##_push, wrap_##r##_pop,               \
                                      wrap_##r##_push_n, wrap_##r##_pop_n, 0, 0, 0, 0, 0, 0 };
#define RS_SIZE(r) uint32_t wrap_##r##_size(uintptr_t, uintptr_t), wrap_##r##_room(uintptr_t, uintptr_t);

/* heapless: size and room; the counted type adds the objects alive */
#define HL(r)  RS_DECL(r) RS_SIZE(r) static const wrap_extra x_##r = { 0, 0, 0, 0, wrap_##r##_size, wrap_##r##_room, 0, 0, 0 };
#define HLC(r) RS_DECL(r) RS_SIZE(r) static const wrap_extra x_##r = { 0, 0, 0, 0, wrap_##r##_size, wrap_##r##_room, 0, wrap_rust_alive, 0 };
HL(hl_u8_2) HL(hl_u8_3) HL(hl_u8_128) HL(hl_u8_1000)
HL(hl_u32_3) HL(hl_u32_128) HL(hl_u32_1000)
HL(hl_s12_3) HL(hl_s12_128) HL(hl_s12_1000)
HLC(hl_cnt_3) HLC(hl_cnt_128) HLC(hl_cnt_1000)

#define BB(r) RS_DECL(r)
BB(bbq_2) BB(bbq_3) BB(bbq_127) BB(bbq_128) BB(bbq_1000)

#define EM(r) RS_DECL(r) RS_SIZE(r) void wrap_##r##_clear(void);                                      \
    static const wrap_extra x_##r = { wrap_##r##_clear, 0, 0, 0, wrap_##r##_size, wrap_##r##_room, 0, 0, 0 };
EM(emb_1) EM(emb_2) EM(emb_127) EM(emb_128) EM(emb_1000)

RS_DECL(ctl_ref) RS_DECL(ctl_cross_end) RS_DECL(ctl_one_free)

#define HROW(r, name, cap) { name, &a_##r, cap, 'p', 0, 1, 0, &x_##r, 0, 0 }
#define BROW(r, name, n)   { name, &a_##r, (n) - 1, 'p', 0, 1, 0, 0, 0, n }
#define EROW(r, name, n)   { name, &a_##r, n, 'p', 0, 1, 0, &x_##r, 0, 0 }
const wrap_target rust_grid[] = {
    HROW(hl_u8_2, "heapless spsc::Queue<u8, 2>", 1),
    HROW(hl_u8_3, "heapless spsc::Queue<u8, 3>", 2),
    HROW(hl_u8_128, "heapless spsc::Queue<u8, 128>", 127),
    HROW(hl_u8_1000, "heapless spsc::Queue<u8, 1000>", 999),
    HROW(hl_u32_3, "heapless spsc::Queue<u32, 3>", 2),
    HROW(hl_u32_128, "heapless spsc::Queue<u32, 128>", 127),
    HROW(hl_u32_1000, "heapless spsc::Queue<u32, 1000>", 999),
    HROW(hl_s12_3, "heapless spsc::Queue<a 12-byte struct, 3>", 2),
    HROW(hl_s12_128, "heapless spsc::Queue<a 12-byte struct, 128>", 127),
    HROW(hl_s12_1000, "heapless spsc::Queue<a 12-byte struct, 1000>", 999),
    HROW(hl_cnt_3, "heapless spsc::Queue<a type that counts its objects, 3>", 2),
    HROW(hl_cnt_128, "heapless spsc::Queue<a type that counts its objects, 128>", 127),
    HROW(hl_cnt_1000, "heapless spsc::Queue<a type that counts its objects, 1000>", 999),
    BROW(bbq_2, "bbqueue Churrasco<2> (stream)", 2),
    BROW(bbq_3, "bbqueue Churrasco<3> (stream)", 3),
    BROW(bbq_127, "bbqueue Churrasco<127> (stream, the benchmark's)", 127),
    BROW(bbq_128, "bbqueue Churrasco<128> (stream)", 128),
    BROW(bbq_1000, "bbqueue Churrasco<1000> (stream)", 1000),
    EROW(emb_1, "embassy-sync Pipe<CriticalSectionRawMutex, 1>", 1),
    EROW(emb_2, "embassy-sync Pipe<CriticalSectionRawMutex, 2>", 2),
    EROW(emb_127, "embassy-sync Pipe<CriticalSectionRawMutex, 127> (the benchmark's)", 127),
    EROW(emb_128, "embassy-sync Pipe<CriticalSectionRawMutex, 128>", 128),
    EROW(emb_1000, "embassy-sync Pipe<CriticalSectionRawMutex, 1000>", 1000),
};
const int rust_grid_n = sizeof rust_grid / sizeof rust_grid[0];

/* the set's controls, through the Rust side's own path */
const wrap_target rust_controls[] = {
    { "control: Rust reference FIFO (capacity 15)", &a_ctl_ref, 15, 'p', 0, 1, 0, 0, 0, 0 },
    { "control: Rust cross_end", &a_ctl_cross_end, 15, 'p', 0, 0, 0, 0, 0, 0 },
    { "control: Rust one_free", &a_ctl_one_free, 15, 'p', 0, 0, 0, 0, 0, 0 },
};
const int rust_controls_n = sizeof rust_controls / sizeof rust_controls[0];
