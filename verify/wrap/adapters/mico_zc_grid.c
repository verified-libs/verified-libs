/* micoring's zero-copy interface in one concurrency mode: compiled once per mode (units/micoring.sh), MZ_PFX the prefix,
 * MZ_WANT the mode expected (see mico_zc_grid.inc) */
#include "mico_zc_grid.inc"
#if MRING_CONCURRENCY_MODE != MZ_WANT
#error "not the mode asked for"
#endif
