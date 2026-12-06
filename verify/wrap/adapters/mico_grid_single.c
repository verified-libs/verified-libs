/* micoring, single-context mode: its own mring_config.h (see mico_grid.inc) */
#define MI_PFX mis_
#include "mico_grid.inc"
#if MRING_CONCURRENCY_MODE != MRING_CONCURRENCY_SINGLE_CONTEXT
#error "not the single-context mode"
#endif
MI_GRID
