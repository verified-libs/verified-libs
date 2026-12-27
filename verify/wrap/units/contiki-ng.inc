/* The wrap check's configurations of contiki-ng (included twice by targets.cpp: with WRAP_DECL its
 * declarations, inside extern "C"; without, its registrations in wrap_collect, in this order). */
#ifdef WRAP_DECL
extern const rb_adapter adapter_contiki;
extern const wrap_target contiki_grid[];
extern const int contiki_grid_n;
#else
    o.push_back({ "Contiki-NG ringbuf benchmark adapter, size " STR(RB_SLOTS), &adapter_contiki, RB_SLOTS - 1, 'p', 8, 1, 1, nullptr });
    add(o, contiki_grid, contiki_grid_n);
#endif
