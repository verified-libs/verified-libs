/* circular_buffer_no_modulo.c (reset at max, a full flag): sizes 1, 2, 3, 128, 1000 (see ea_grid.inc) */
#define EA_PFX ean_
#define EA_SRC "circular_buffer_no_modulo.c"
#define EA_NAME "(circular_buffer_no_modulo.c)"
#define EA_LESS 0
#include "ea_grid.inc"
EA_ROW(1, 1)
EA_ROW(2, 2)
EA_ROW(3, 3)
EA_ROW(4, 128)
EA_ROW(5, 1000)
const wrap_target ean_grid[] = { EA_T(1, 1), EA_T(2, 2), EA_T(3, 3), EA_T(4, 128), EA_T(5, 1000) };
const int ean_grid_n = sizeof ean_grid / sizeof ean_grid[0];
