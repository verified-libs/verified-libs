/* The wrap check's configurations of wizard97-ringbuf (included twice by targets.cpp: with WRAP_DECL its
 * declarations, inside extern "C"; without, its registrations in wrap_collect, in this order). */
#ifdef WRAP_DECL
extern const rb_adapter adapter_wizard97_plain, adapter_wizard97_primask;
extern const wrap_target w97_plain_grid[], w97_locked_grid[];
extern const int w97_plain_grid_n, w97_locked_grid_n;
#else
    o.push_back({ "wizard97 RingBufCPP benchmark adapter (as shipped), MaxElements " STR(RB_SLOTS), &adapter_wizard97_plain, RB_SLOTS, 'p', 0, 1, 1, nullptr });
    o.push_back({ "wizard97 RingBufCPP benchmark adapter (PRIMASK), MaxElements " STR(RB_SLOTS), &adapter_wizard97_primask, RB_SLOTS, 'p', 0, 1, 1, nullptr });
    add(o, w97_plain_grid, w97_plain_grid_n);
    add(o, w97_locked_grid, w97_locked_grid_n);
#endif
