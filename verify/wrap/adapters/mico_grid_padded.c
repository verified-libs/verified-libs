/* micoring, SPSC_PADDED mode: the mode's generated mring_config.h first on the include path (see mico_grid.inc) */
#define MI_PFX mip_
#include "mico_grid.inc"
#if MRING_CONCURRENCY_MODE != MRING_CONCURRENCY_SPSC_PADDED
#error "not the SPSC_PADDED mode"
#endif
MI_GRID
