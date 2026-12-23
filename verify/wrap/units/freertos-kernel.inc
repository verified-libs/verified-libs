/* The wrap check's configurations of freertos-kernel (included twice by targets.cpp: with WRAP_DECL its
 * declarations, inside extern "C"; without, its registrations in wrap_collect, in this order). */
#ifdef WRAP_DECL
extern const rb_adapter adapter_freertos_sb;
extern const wrap_target freertos_grid[];
extern const int freertos_grid_n;
#else
    /* The FreeRTOS adapter makes its buffer with xStreamBufferCreateStatic(RB_SLOTS - 1), which holds RB_SLOTS - 2
       bytes (stream_buffer.c:779-787, :1651) */
    o.push_back({ "FreeRTOS stream buffer benchmark adapter, xStreamBufferCreateStatic(" STR(RB_SLOTS) " - 1)", &adapter_freertos_sb,
                  RB_SLOTS - 2, 'p', 0, 1, 1, nullptr });
    add(o, freertos_grid, freertos_grid_n);
#endif
