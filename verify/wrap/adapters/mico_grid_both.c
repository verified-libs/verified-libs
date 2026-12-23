/* micoring, SPSC_PADDED_SHADOW mode: the mode's generated mring_config.h first on the include path (see mico_grid.inc) */
#define MI_PFX mib_
#include "mico_grid.inc"
#if MRING_CONCURRENCY_MODE != MRING_CONCURRENCY_SPSC_PADDED_SHADOW
#error "not the SPSC_PADDED_SHADOW mode"
#endif
MI_GRID
