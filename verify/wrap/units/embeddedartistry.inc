/* The wrap check's configurations of embeddedartistry (included twice by targets.cpp: with WRAP_DECL its
 * declarations, inside extern "C"; without, its registrations in wrap_collect, in this order). */
#ifdef WRAP_DECL
extern const rb_adapter adapter_ea_cbuf;
extern const wrap_target eam_grid[], ean_grid[], eat_grid[];
extern const int eam_grid_n, ean_grid_n, eat_grid_n;
#else
    o.push_back({ "EmbeddedArtistry circular_buffer benchmark adapter (threadsafe), size " STR(RB_SLOTS), &adapter_ea_cbuf, RB_SLOTS - 1, 'p', 0, 1, 1, nullptr });
    add(o, eam_grid, eam_grid_n);
    add(o, ean_grid, ean_grid_n);
    add(o, eat_grid, eat_grid_n);
#endif
