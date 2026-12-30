/* The wrap check's configurations of pxq-ringbuffer-cortex (included twice by targets.cpp: with WRAP_DECL its
 * declarations, inside extern "C"; without, its registrations in wrap_collect, in this order). */
#ifdef WRAP_DECL
extern const rb_adapter adapter_pxq;
extern const wrap_target pxq_grid_ai1[], pxq_grid_ai0[];
extern const int pxq_grid_n_ai1, pxq_grid_n_ai0;
#else
    o.push_back({ "pxq SPSC benchmark adapter, Size " STR(RB_SLOTS), &adapter_pxq, RB_SLOTS - 1, 'p', 0, 1, 1, nullptr });
    add(o, pxq_grid_ai1, pxq_grid_n_ai1);
    add(o, pxq_grid_ai0, pxq_grid_n_ai0);
#endif
