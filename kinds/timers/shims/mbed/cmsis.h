/* ours, for an Mbed target's cmsis.h: the two register reads that platform/source/mbed_critical.c names in two query
 * functions (core_util_are_interrupts_enabled, core_util_is_isr_active), which nothing here calls */
#ifndef VL_MBED_CMSIS_H
#define VL_MBED_CMSIS_H
#include <stdint.h>
static inline uint32_t __get_PRIMASK(void) { return 0; }
static inline uint32_t __get_IPSR(void) { return 0; }
#endif
