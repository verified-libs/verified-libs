/* The wrap check's configurations of micoring (included twice by targets.cpp: with WRAP_DECL its
 * declarations, inside extern "C"; without, its registrations in wrap_collect, in this order). */
#ifdef WRAP_DECL
extern const rb_adapter adapter_micoring;
extern const wrap_target mis_grid[], mia_grid[];
extern const int mis_grid_n, mia_grid_n;
#else
    /* The micoring adapter does not pass a block count through unchanged (micoring refuses a range that overlaps its
       storage, mring.c mring_ranges_overlap), so no count near SIZE_MAX is tried on it */
    o.push_back({ "micoring benchmark adapter (SPSC_ATOMIC), capacity " STR(RB_SLOTS), &adapter_micoring, RB_SLOTS, 'p', 32, 1, 0, nullptr });
    add(o, mis_grid, mis_grid_n);
    add(o, mia_grid, mia_grid_n);
#endif
