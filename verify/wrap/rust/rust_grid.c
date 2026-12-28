/* The C side of a Rust unit of the wrap check: the rb_adapter and wrap_extra tables and the rows, over the functions of
 * the unit's static library (verify/wrap/rust/<lib>/src/lib.rs: one module per row, C symbols wrap_<row>_<call>). The
 * library's own rows are in its grid.inc (WRAP_GRID_INC, set by run.sh).
 * No count near SIZE_MAX is tried (huge 0): the Rust side cannot make a slice of that length.
 * The unit's own controls: the Rust reference FIFO must pass, its cross_end and one_free mutants must be caught. */
#include <stdint.h>
#include "wrap.h"

/* the critical section a crate may ask for, on the host flag (cs.rs) */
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

/* the library's rows: rust_grid[] and rust_grid_n */
#include WRAP_GRID_INC

RS_DECL(ctl_ref) RS_DECL(ctl_cross_end) RS_DECL(ctl_one_free)

/* the set's controls, through the Rust side's own path */
const wrap_target rust_controls[] = {
    { "control: Rust reference FIFO (capacity 15)", &a_ctl_ref, 15, 'p', 0, 1, 0, 0, 0, 0 },
    { "control: Rust cross_end", &a_ctl_cross_end, 15, 'p', 0, 0, 0, 0, 0, 0 },
    { "control: Rust one_free", &a_ctl_one_free, 15, 'p', 0, 0, 0, 0, 0, 0 },
};
const int rust_controls_n = sizeof rust_controls / sizeof rust_controls[0];
