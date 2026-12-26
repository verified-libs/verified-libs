/* The wrap check's configurations of rigtorp-spscqueue (included twice by targets.cpp: with WRAP_DECL its
 * declarations, inside extern "C"; without, its registrations in wrap_collect, in this order). */
#ifdef WRAP_DECL
extern const rb_adapter adapter_rigtorp;
extern const wrap_target rigtorp_grid[];
extern const int rigtorp_grid_n;
#else
    o.push_back({ "rigtorp SPSCQueue benchmark adapter, capacity " STR(RB_SLOTS), &adapter_rigtorp, RB_SLOTS, 'p', 0, 1, 1, nullptr });
    add(o, rigtorp_grid, rigtorp_grid_n);
#endif
