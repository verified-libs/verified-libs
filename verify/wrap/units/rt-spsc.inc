/* The wrap check's configurations of rt-spsc (included twice by targets.cpp: with WRAP_DECL its
 * declarations, inside extern "C"; without, its registrations in wrap_collect, in this order). */
#ifdef WRAP_DECL
extern const rb_adapter adapter_rtspsc;
extern const wrap_target rtspsc_grid[];
extern const int rtspsc_grid_n;
#else
    o.push_back({ "rt-spsc benchmark adapter, SpscQueue<uint8_t, " STR(RB_SLOTS) ">", &adapter_rtspsc, RB_SLOTS, 'p',
                  sizeof(void *) == 8 ? 64 : 32, 1, 1, nullptr });
    add(o, rtspsc_grid, rtspsc_grid_n);
#endif
