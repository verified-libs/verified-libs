/* micoring, SPSC_SHADOW mode: the mode's generated mring_config.h first on the include path (see mico_grid.inc) */
#define MI_PFX mih_
#include "mico_grid.inc"
#if MRING_CONCURRENCY_MODE != MRING_CONCURRENCY_SPSC_SHADOW
#error "not the SPSC_SHADOW mode"
#endif
MI_GRID
