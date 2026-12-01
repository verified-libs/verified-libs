/* The boards' checksum of a message's values (bsum.c): the same fields as the canonical text, as fixed-width bytes. */
#ifndef VL_BSUM_H
#define VL_BSUM_H
#include <stdint.h>
#include "values.h"
uint32_t vl_bsum(unsigned msg, const vl_values *v);
#endif
