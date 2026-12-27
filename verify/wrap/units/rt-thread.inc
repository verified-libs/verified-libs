/* The wrap check's configurations of rt-thread (included twice by targets.cpp: with WRAP_DECL its
 * declarations, inside extern "C"; without, its registrations in wrap_collect, in this order). */
#ifdef WRAP_DECL
extern const rb_adapter adapter_rtthread_plain, adapter_rtthread_locked;
extern const wrap_target rtthread_grid[];
extern const int rtthread_grid_n;
#else
    /* RT-Thread's size RB_SLOTS is a multiple of RT_ALIGN_SIZE (8), all of it usable. The adapter casts a block count
       to 32 bits, so no count near SIZE_MAX is tried on it */
    o.push_back({ "RT-Thread rt_ringbuffer benchmark adapter (no lock), size " STR(RB_SLOTS), &adapter_rtthread_plain, RB_SLOTS, 'p', 0, 1, 0, nullptr });
    o.push_back({ "RT-Thread rt_ringbuffer benchmark adapter (interrupt lock), size " STR(RB_SLOTS), &adapter_rtthread_locked, RB_SLOTS, 'p', 0, 1, 0, nullptr });
    add(o, rtthread_grid, rtthread_grid_n);
#endif
