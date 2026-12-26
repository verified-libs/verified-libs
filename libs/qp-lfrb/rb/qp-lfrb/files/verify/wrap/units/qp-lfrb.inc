/* The wrap check's configurations of qp-lfrb (included twice by targets.cpp: with WRAP_DECL its
 * declarations, inside extern "C"; without, its registrations in wrap_collect, in this order). */
#ifdef WRAP_DECL
extern const rb_adapter adapter_qp_lfrb;
extern const wrap_target qp8_grid[], qp16_grid[], qp32_grid[], qp16e32_grid[];
extern const int qp8_grid_n, qp16_grid_n, qp32_grid_n, qp16e32_grid_n;
#else
    /* no count near SIZE_MAX: the block calls take a RingBufCtr (16 bits), and the adapter passes the count as that */
    o.push_back({ "QP LFRB benchmark adapter, sto_len " STR(RB_SLOTS), &adapter_qp_lfrb, RB_SLOTS - 1, 'p', 0, 1, 0, nullptr });
    add(o, qp8_grid, qp8_grid_n);
    add(o, qp16_grid, qp16_grid_n);
    add(o, qp32_grid, qp32_grid_n);
    add(o, qp16e32_grid, qp16e32_grid_n);
#endif
