/* diffstorm cb, uint32_t items, C11 (see ds_grid.inc) */
#define DS_PFX dsw_
#define CB_ITEM_TYPE uint32_t
#define DS_MODE ""
#include "ds_grid.inc"
DS_ROW(1, 2)
DS_ROW(2, 128)
DS_ROW(3, 1000)
const wrap_target dsw_grid[] = { DS_T(1, 2), DS_T(2, 128), DS_T(3, 1000) };
const int dsw_grid_n = sizeof dsw_grid / sizeof dsw_grid[0];
