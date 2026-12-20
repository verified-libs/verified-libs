/* The wrap check's configurations of anders-ringbuffer (included twice by targets.cpp: with WRAP_DECL its
 * declarations, inside extern "C"; without, its registrations in wrap_collect, in this order). */
#ifdef WRAP_DECL
extern const rb_adapter adapter_anders;
extern const wrap_target anders_grid[];
extern const int anders_grid_n;
#else
    o.push_back({ "AndersKaloer Ring-Buffer benchmark adapter, size " STR(RB_SLOTS), &adapter_anders, RB_SLOTS - 1, 'p', 0, 1, 1, nullptr });
    add(o, anders_grid, anders_grid_n);
#endif
