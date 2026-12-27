/* bbqueue Churrasco<N>: capacity not stated; by its code N - 1 or N bytes by where the reader is (cas.rs:88-125): cap
 * N - 1, cap_hi N. No index is free-running (idx_bits 0). */
#define BB(r) RS_DECL(r)
BB(bbq_2) BB(bbq_3) BB(bbq_127) BB(bbq_128) BB(bbq_1000)

#define BROW(r, name, n)   { name, &a_##r, (n) - 1, 'p', 0, 1, 0, 0, 0, n }
const wrap_target rust_grid[] = {
    BROW(bbq_2, "bbqueue Churrasco<2> (stream)", 2),
    BROW(bbq_3, "bbqueue Churrasco<3> (stream)", 3),
    BROW(bbq_127, "bbqueue Churrasco<127> (stream, the benchmark's)", 127),
    BROW(bbq_128, "bbqueue Churrasco<128> (stream)", 128),
    BROW(bbq_1000, "bbqueue Churrasco<1000> (stream)", 1000),
};
const int rust_grid_n = sizeof rust_grid / sizeof rust_grid[0];
