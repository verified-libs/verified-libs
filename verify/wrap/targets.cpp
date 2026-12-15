/* The configurations of one build of the wrap check (wrap.cpp), in order: the controls (in every build), then the
 * one library of this build, verify/wrap/units/<lib>.inc (WRAP_LIB_INC, set by run.sh; each library on its own
 * branch from tools-v1.20.0), or the Rust grids of verify/wrap/rust (WRAP_RUST) with their own Rust controls
 * (rust/rust_grid.c). WITH_HELD adds the held control. */
#include "wrap.h"

extern "C" {
extern const rb_adapter wrap_mut_wrap_mod, wrap_mut_cross_end, wrap_mut_one_free, wrap_ref_mod16;
extern const rb_adapter wrap_mut_mod6, wrap_mut_mod255, wrap_mut_mod641;
extern const rb_adapter wrap_mut_ow_twice, wrap_ref_vary, wrap_mut_vary_lose;
#if defined(__SANITIZE_ADDRESS__)
extern const rb_adapter wrap_mut_oob;
#endif
extern const wrap_extra wrap_mut_ow_twice_x;
/* the library of this build: its declarations (WRAP_LIB_INC, verify/wrap/units/<lib>.inc, set by run.sh) */
#ifdef WRAP_LIB_INC
#define WRAP_DECL
#include WRAP_LIB_INC
#undef WRAP_DECL
#endif
#ifdef WRAP_RUST
extern const wrap_target rust_grid[], rust_controls[];
extern const int rust_grid_n, rust_controls_n;
#endif
#ifdef WITH_HELD
extern const wrap_target wrap_held_row;   /* its row: in held/ (an embargo path) */
/* held configurations of this set, if any (held/set<N>/, an embargo path) */
extern wrap_target wrap_held_grid[] __attribute__((weak));
extern int wrap_held_grid_n __attribute__((weak));
#endif
}
#define STR2(x) #x
#define STR(x) STR2(x)

static void add(std::vector<wrap_target> &o, const wrap_target *t, int n) { for (int i = 0; i < n; i++) o.push_back(t[i]); }

void wrap_collect(std::vector<wrap_target> &o)
{
    /* controls: the reference FIFO must pass, the mutants must be caught */
    o.push_back({ "control: reference FIFO (capacity 15)", &wrap_ref_mod16, 15, 'p', 0, 1, 1, nullptr });
    o.push_back({ "control: wrap_mod", &wrap_mut_wrap_mod, 100, 'p', 32, 0, 1, nullptr, "crossing 2^32, level C-1" });
    /* the fill levels at the 2^32 crossing: each control is caught first at its own level */
    o.push_back({ "control: mod_255 (level one)", &wrap_mut_mod255, 255, 'p', 32, 0, 1, nullptr, "crossing 2^32, level one" });
    o.push_back({ "control: mod_6 (level C-1)", &wrap_mut_mod6, 6, 'p', 32, 0, 1, nullptr, "crossing 2^32, level C-1" });
    o.push_back({ "control: mod_641 (level full)", &wrap_mut_mod641, 641, 'p', 32, 0, 1, nullptr, "crossing 2^32, level full" });
    o.push_back({ "control: cross_end", &wrap_mut_cross_end, 15, 'p', 0, 0, 1, nullptr });
    o.push_back({ "control: one_free", &wrap_mut_one_free, 15, 'p', 0, 0, 1, nullptr });
    o.push_back({ "control: ow_twice (overwrites)", &wrap_mut_ow_twice, 15, 'p', 0, 0, 1, &wrap_mut_ow_twice_x, "after overwrite at" });
    /* a capacity range (cap_hi): a FIFO whose room depends on the position must pass, one that loses an element
       beyond the least must be caught */
    o.push_back({ "control: vary_ref (capacity 15 to 20)", &wrap_ref_vary, 15, 'p', 0, 1, 0, nullptr, nullptr, 20 });
    o.push_back({ "control: vary_lose (capacity 15 to 20)", &wrap_mut_vary_lose, 15, 'p', 0, 0, 0, nullptr, nullptr, 20 });
#if defined(__SANITIZE_ADDRESS__)
    /* the sanitizer run's own control: an out-of-bounds write AddressSanitizer must report */
    o.push_back({ "control: sanitizer (a write one past its storage)", &wrap_mut_oob, 15, 'p', 0, 0, 0, nullptr, "sanitizer report" });
#endif
#ifdef WITH_HELD
    o.push_back(wrap_held_row);
#endif
#ifdef WRAP_LIB_INC
    /* the library of this build: its configurations, in their order */
#include WRAP_LIB_INC
#endif
#ifdef WRAP_RUST
    /* the Rust libraries: the same calls as the benchmark's adapters (firmware/rust-adapters), at the benchmark's
       sizes and the grid's, after the set's own controls through the Rust side's path */
    add(o, rust_controls, rust_controls_n);
    add(o, rust_grid, rust_grid_n);
#endif
#ifdef WITH_HELD
    if (&wrap_held_grid_n) add(o, wrap_held_grid, wrap_held_grid_n);
#endif
}
