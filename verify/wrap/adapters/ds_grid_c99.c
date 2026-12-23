/* diffstorm cb, uint8_t items, built as C99 (no C11 atomics: the detected atomic index type; see ds_grid.inc) */
#define DS_PFX dsc_
#define CB_ITEM_TYPE uint8_t
#define DS_MODE ", C99"
#include "ds_grid.inc"
#if CB_HAS_C11_ATOMICS
#error "built with C11 atomics"
#endif
DS_ROW(1, 2)
DS_ROW(2, 3)
DS_ROW(3, 128)
DS_ROW(4, 1000)
const wrap_target dsc_grid[] = { DS_T(1, 2), DS_T(2, 3), DS_T(3, 128), DS_T(4, 1000) };
const int dsc_grid_n = sizeof dsc_grid / sizeof dsc_grid[0];
