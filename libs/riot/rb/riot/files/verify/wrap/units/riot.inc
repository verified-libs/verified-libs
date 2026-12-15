/* The wrap check's configurations of riot (included twice by targets.cpp: with WRAP_DECL its
 * declarations, inside extern "C"; without, its registrations in wrap_collect, in this order). */
#ifdef WRAP_DECL
extern const rb_adapter adapter_riot_tsrb;
extern const wrap_target riot_grid[];
extern const int riot_grid_n;
#else
    o.push_back({ "RIOT tsrb benchmark adapter, size " STR(RB_SLOTS), &adapter_riot_tsrb, RB_SLOTS, 'p', 32, 1, 1, nullptr });
    add(o, riot_grid, riot_grid_n);
#endif
