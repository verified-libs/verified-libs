/* The benchmark's FreeRTOSConfig.h (shims/freertos, next on the include path) with dynamic allocation switched on
 * as well, so the wrap check can run xStreamBufferCreate beside xStreamBufferCreateStatic (freertos_grid.c). */
#pragma once
#include_next "FreeRTOSConfig.h"
#undef configSUPPORT_DYNAMIC_ALLOCATION
#define configSUPPORT_DYNAMIC_ALLOCATION 1
