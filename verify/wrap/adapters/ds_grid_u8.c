/* diffstorm cb, uint8_t items, C11 (see ds_grid.inc) */
#define DS_PFX dsb_
#define CB_ITEM_TYPE uint8_t
#define DS_MODE ""
#include "ds_grid.inc"
DS_ROW(1, 2)
DS_ROW(2, 3)
DS_ROW(3, 128)
DS_ROW(4, 1000)
DS_ROW(5, 65536)
const wrap_target dsb_grid[] = { DS_T(1, 2), DS_T(2, 3), DS_T(3, 128), DS_T(4, 1000), DS_T(5, 65536) };
const int dsb_grid_n = sizeof dsb_grid / sizeof dsb_grid[0];
