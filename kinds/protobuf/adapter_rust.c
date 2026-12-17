/* The pb_codec of a Rust adapter (rust/<crate>, rust/values.rs): RUST_LIB names the crate's prefix (pbview, or a held
 * crate's); the crate exports vl_<lib>_load, _encode, _decode, _read_all and VL_<LIB>_SUPPORTED, and VL_RUST_SIZES, the
 * sizes of its repr(C) copies of values.h's structs, which vl_rust_layout_ok() compares with C's own before any case runs
 * (a copy out of step with values.h stops the harness). */
#include "codec.h"

#ifndef RUST_LIB
#error RUST_LIB: the prefix of the Rust adapter's crate (as RUST_SUPPORTED in bench/onepb.py)
#endif
#define CAT_(a, b, c) a##b##c
#define CAT(a, b, c) CAT_(a, b, c)
#define FN(x) CAT(vl_, RUST_LIB, x)

extern int FN(_load)(unsigned msg, const vl_values *values);
extern int FN(_encode)(unsigned msg, uint8_t *out, size_t cap, size_t *len);
extern int FN(_decode)(unsigned msg, const uint8_t *in, size_t len);
extern void FN(_read_all)(unsigned msg, vl_values *values);
extern const uint32_t VL_RUST_SIZES[8];

int vl_rust_layout_ok(void)
{
    const uint32_t c[8] = { sizeof(vl_reading), sizeof(vl_config), sizeof(vl_nested), sizeof(vl_choice), sizeof(vl_table),
                            sizeof(vl_reading2), sizeof(vl_config2), sizeof(vl_values) };
    for (unsigned i = 0; i < 8; i++)
        if (VL_RUST_SIZES[i] != c[i]) return 0;
    return 1;
}

/* load goes through the layout check once; RUST_NAME and RUST_SUPPORTED (codec.h's bits) are given by the build, as a C
 * constant cannot be read from the Rust side. */
#include <stdlib.h>
#ifndef VL_BOARD
#include <stdio.h>
#define LAYOUT_MSG() fprintf(stderr, "ERROR: rust/values.rs is out of step with values.h\n")
#else
#define LAYOUT_MSG() ((void)0)   /* on a board (bench/onepb.py): no stdio; the harness's abort() stops the image */
#endif
static int load(unsigned msg, const vl_values *values)
{
    static int checked;
    if (!checked) {
        if (!vl_rust_layout_ok()) { LAYOUT_MSG(); abort(); }
        checked = 1;
    }
    return FN(_load)(msg, values);
}
const pb_codec CAT(pb_, RUST_LIB, ) = { RUST_NAME, RUST_SUPPORTED, load, FN(_encode), FN(_decode), FN(_read_all) };
