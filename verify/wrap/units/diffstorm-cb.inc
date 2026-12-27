/* The wrap check's configurations of diffstorm-cb (included twice by targets.cpp: with WRAP_DECL its
 * declarations, inside extern "C"; without, its registrations in wrap_collect, in this order). */
#ifdef WRAP_DECL
extern const rb_adapter adapter_diffstorm;
extern const wrap_target dsb_grid[], dsw_grid[], dsc_grid[];
extern const int dsb_grid_n, dsw_grid_n, dsc_grid_n;
#else
    o.push_back({ "diffstorm cb benchmark adapter, size " STR(RB_SLOTS), &adapter_diffstorm, RB_SLOTS - 1, 'p', 0, 1, 1, nullptr });
    add(o, dsb_grid, dsb_grid_n);
    add(o, dsw_grid, dsw_grid_n);
    add(o, dsc_grid, dsc_grid_n);
#endif
