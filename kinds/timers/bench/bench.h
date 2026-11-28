/* The timers kind's bench.h (as the pools and CRC kinds'). firmware/common/<board>/board.h includes "bench.h" for
 * the operation type its time_call() times; this file gives it that type, so the board support is used unchanged
 * and nothing under firmware/ is touched. The concurrency images do not time calls with it. */
#pragma once
#include <stdint.h>

typedef uint32_t (*rb_op)(uintptr_t a, uintptr_t b);
