/* The wrap check's configurations of lwrb (included twice by targets.cpp: with WRAP_DECL its
 * declarations, inside extern "C"; without, its registrations in wrap_collect, in this order). */
#ifdef WRAP_DECL
extern const rb_adapter adapter_lwrb;
extern const wrap_target lwat_grid[], lwna_grid[];
extern const int lwat_grid_n, lwna_grid_n;
#else
    o.push_back({ "lwrb benchmark adapter, size " STR(RB_SLOTS), &adapter_lwrb, RB_SLOTS - 1, 'p', 0, 1, 1, nullptr });
    add(o, lwat_grid, lwat_grid_n);
    add(o, lwna_grid, lwna_grid_n);
#endif
