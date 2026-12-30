/* The wrap check's configurations of moodycamel-rwq (included twice by targets.cpp: with WRAP_DECL its
 * declarations, inside extern "C"; without, its registrations in wrap_collect, in this order). */
#ifdef WRAP_DECL
extern const rb_adapter adapter_moodycamel;
extern const wrap_target moodycamel_grid[];
extern const int moodycamel_grid_n;
#else
    o.push_back({ "moodycamel ReaderWriterQueue benchmark adapter, size " STR(RB_SLOTS) " - 1", &adapter_moodycamel, RB_SLOTS - 1, 'p', 0, 1, 1, nullptr });
    add(o, moodycamel_grid, moodycamel_grid_n);
#endif
