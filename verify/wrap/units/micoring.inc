/* The wrap check's configurations of micoring (included twice by targets.cpp: with WRAP_DECL its
 * declarations, inside extern "C"; without, its registrations in wrap_collect, in this order). */
#ifdef WRAP_DECL
extern const rb_adapter adapter_micoring;
extern const wrap_target mis_grid[], mia_grid[], mip_grid[], mih_grid[], mib_grid[], mizs_grid[], miza_grid[], mizp_grid[], mizh_grid[], mizb_grid[];
extern const int mis_grid_n, mia_grid_n, mip_grid_n, mih_grid_n, mib_grid_n, mizs_grid_n, miza_grid_n, mizp_grid_n, mizh_grid_n, mizb_grid_n;
#else
    /* The micoring adapter does not pass a block count through unchanged (micoring refuses a range that overlaps its
       storage, mring.c mring_ranges_overlap), so no count near SIZE_MAX is tried on it */
    o.push_back({ "micoring benchmark adapter (SPSC_ATOMIC), capacity " STR(RB_SLOTS), &adapter_micoring, RB_SLOTS, 'p', 32, 1, 0, nullptr });
    add(o, mis_grid, mis_grid_n);
    add(o, mia_grid, mia_grid_n);
    /* v1.0.1: the three further SPSC modes, then the zero-copy interface in all five modes */
    add(o, mip_grid, mip_grid_n);
    add(o, mih_grid, mih_grid_n);
    add(o, mib_grid, mib_grid_n);
    add(o, mizs_grid, mizs_grid_n);
    add(o, miza_grid, miza_grid_n);
    add(o, mizp_grid, mizp_grid_n);
    add(o, mizh_grid, mizh_grid_n);
    add(o, mizb_grid, mizb_grid_n);
#endif
