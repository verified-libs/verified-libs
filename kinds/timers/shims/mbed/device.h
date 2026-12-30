/* ours, for <device.h> of an Mbed target: this kind has no Mbed target. The one thing the ticker queue takes from its build system:
 * for a Cortex-M0+ Mbed sets __CORTEX_M0PLUS on the compile line (tools/cmake/cores/Cortex-M0+.cmake:16-22,
 * mbed_set_cpu_core_definitions, at 016ad04), and mbed_ticker_api.c:31 then shifts where it can instead of multiplying. */
#if defined(__ARM_ARCH_6M__) && !defined(__CORTEX_M0PLUS)
#define __CORTEX_M0PLUS 1
#endif
