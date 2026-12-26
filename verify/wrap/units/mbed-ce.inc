/* The wrap check's configurations of mbed-ce (included twice by targets.cpp: with WRAP_DECL its
 * declarations, inside extern "C"; without, its registrations in wrap_collect, in this order). */
#ifdef WRAP_DECL
extern const rb_adapter adapter_mbed_cb;
extern const wrap_target mbed_grid[];
extern const int mbed_grid_n;
#else
    /* The Mbed adapter casts a block count to 32 bits, so no count near SIZE_MAX is tried on it */
    o.push_back({ "Mbed CE CircularBuffer benchmark adapter, BufferSize " STR(RB_SLOTS) " - 1", &adapter_mbed_cb, RB_SLOTS - 1, 'p', 0, 1, 0, nullptr });
    add(o, mbed_grid, mbed_grid_n);
#endif
