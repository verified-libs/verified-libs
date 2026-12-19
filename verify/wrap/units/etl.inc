/* The wrap check's configurations of etl (included twice by targets.cpp: with WRAP_DECL its
 * declarations, inside extern "C"; without, its registrations in wrap_collect, in this order). */
#ifdef WRAP_DECL
extern const rb_adapter adapter_etl_isr, adapter_etl_atomic, adapter_etl_locked;
extern const wrap_target etl_grid[], etlbip_grid[];
extern const int etl_grid_n, etlbip_grid_n;
#else
    o.push_back({ "ETL queue_spsc_isr benchmark adapter, SIZE " STR(RB_SLOTS), &adapter_etl_isr, RB_SLOTS, 'p', 0, 1, 1, nullptr });
    o.push_back({ "ETL queue_spsc_atomic benchmark adapter, SIZE " STR(RB_SLOTS), &adapter_etl_atomic, RB_SLOTS, 'p', 0, 1, 1, nullptr });
    o.push_back({ "ETL queue_spsc_locked benchmark adapter, SIZE " STR(RB_SLOTS), &adapter_etl_locked, RB_SLOTS, 'p', 0, 1, 1, nullptr });
    add(o, etl_grid, etl_grid_n);
    add(o, etlbip_grid, etlbip_grid_n);   /* tools-v1.10: ETL bip_buffer_spsc_atomic */
#endif
