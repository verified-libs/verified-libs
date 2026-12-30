/* The wrap check's configurations of polycratia-spscring (included twice by targets.cpp: with WRAP_DECL its
 * declarations, inside extern "C"; without, its registrations in wrap_collect, in this order). */
#ifdef WRAP_DECL
extern const rb_adapter adapter_polycratia;
extern const wrap_target polycratia_grid[];
extern const int polycratia_grid_n;
#else
    o.push_back({ "polycratia spscring benchmark adapter, ring<uint8_t, " STR(RB_SLOTS) ">", &adapter_polycratia, RB_SLOTS, 'p',
                  sizeof(void *) == 8 ? 64 : 32, 1, 1, nullptr });
    add(o, polycratia_grid, polycratia_grid_n);
#endif
