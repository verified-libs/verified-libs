/* micoring, SPSC_ATOMIC mode: the benchmark's generated mring_config.h first on the include path (see mico_grid.inc) */
#define MI_PFX mia_
#include "mico_grid.inc"
#if MRING_CONCURRENCY_MODE != MRING_CONCURRENCY_SPSC_ATOMIC
#error "not the SPSC_ATOMIC mode"
#endif
MI_GRID
