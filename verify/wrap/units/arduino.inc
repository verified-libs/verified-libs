/* The wrap check's configurations of arduino (included twice by targets.cpp: with WRAP_DECL its
 * declarations, inside extern "C"; without, its registrations in wrap_collect, in this order). */
#ifdef WRAP_DECL
extern const rb_adapter adapter_arduino_plain, adapter_arduino_safe;
extern const wrap_target arduino_grid[];
extern const int arduino_grid_n;
#else
    o.push_back({ "Arduino RingBufferN benchmark adapter (as shipped), N " STR(RB_SLOTS) " - 1", &adapter_arduino_plain, RB_SLOTS - 1, 'p', 0, 1, 1, nullptr });
    o.push_back({ "Arduino SafeRingBufferN benchmark adapter, N " STR(RB_SLOTS) " - 1", &adapter_arduino_safe, RB_SLOTS - 1, 'p', 0, 1, 1, nullptr });
    add(o, arduino_grid, arduino_grid_n);
#endif
