/* circular_buffer_no_modulo_threadsafe.c (one slot kept free, size > 1): sizes 2, 3, 4, 128, 1000 (see ea_grid.inc) */
#define EA_PFX eat_
#define EA_SRC "circular_buffer_no_modulo_threadsafe.c"
#define EA_NAME "(circular_buffer_no_modulo_threadsafe.c)"
#define EA_LESS 1
#include "ea_grid.inc"
EA_ROW(1, 2)
EA_ROW(2, 3)
EA_ROW(3, 4)
EA_ROW(4, 128)
EA_ROW(5, 1000)
const wrap_target eat_grid[] = { EA_T(1, 2), EA_T(2, 3), EA_T(3, 4), EA_T(4, 128), EA_T(5, 1000) };
const int eat_grid_n = sizeof eat_grid / sizeof eat_grid[0];
