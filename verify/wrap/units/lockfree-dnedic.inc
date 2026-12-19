/* The wrap check's configurations of lockfree-dnedic (included twice by targets.cpp: with WRAP_DECL its
 * declarations, inside extern "C"; without, its registrations in wrap_collect, in this order). */
#ifdef WRAP_DECL
extern const rb_adapter adapter_lockfree;
extern const wrap_target lf_noncoherent_grid[], lf_coherent_grid[], lfb_grid[];
extern const int lf_noncoherent_grid_n, lf_coherent_grid_n, lfb_grid_n;
#else
    o.push_back({ "DNedic lockfree benchmark adapter, RingBuf<uint8_t, " STR(RB_SLOTS) ">", &adapter_lockfree, RB_SLOTS - 1, 'p', 0, 1, 1, nullptr });
    add(o, lf_noncoherent_grid, lf_noncoherent_grid_n);
    add(o, lf_coherent_grid, lf_coherent_grid_n);
    add(o, lfb_grid, lfb_grid_n);   /* tools-v1.10: DNedic lockfree spsc::BipartiteBuf */
#endif
