/* The wrap check's configurations of zephyr (included twice by targets.cpp: with WRAP_DECL its
 * declarations, inside extern "C"; without, its registrations in wrap_collect, in this order). */
#ifdef WRAP_DECL
extern const rb_adapter adapter_zephyr, adapter_zephyr_smp;
extern const wrap_target zg_grid[], zgs_grid[], zgl_grid[], zgsl_grid[], zgi_grid[];
extern const int zg_grid_n, zgs_grid_n, zgl_grid_n, zgsl_grid_n, zgi_grid_n;
#else
    /* The Zephyr adapter casts a block count to uint32_t, so no count near SIZE_MAX is tried on it */
    o.push_back({ "Zephyr ring_buf benchmark adapter, size " STR(RB_SLOTS) " - 1", &adapter_zephyr, RB_SLOTS - 1, 'p', 0, 1, 0, nullptr });
    o.push_back({ "Zephyr ring_buf benchmark adapter (CONFIG_SMP), size " STR(RB_SLOTS) " - 1", &adapter_zephyr_smp, RB_SLOTS - 1, 'p', 0, 1, 0, nullptr });
    add(o, zg_grid, zg_grid_n);
    add(o, zgs_grid, zgs_grid_n);
    add(o, zgl_grid, zgl_grid_n);
    add(o, zgsl_grid, zgsl_grid_n);
    add(o, zgi_grid, zgi_grid_n);
#endif
