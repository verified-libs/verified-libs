/* The cryptographic-primitives kind's bench.h (as kinds/crc/bench/bench.h). firmware/common/<board>/board.h includes "bench.h" for
 * the operation type its time_call() times; this file gives it that type, so the board support is used unchanged.
 * rb_op is the one-shot call's type (crypto_op in ../crypto_kind.h): uint32_t op(uintptr_t a, uintptr_t b). */
#pragma once
#include <stdint.h>

typedef uint32_t (*rb_op)(uintptr_t a, uintptr_t b);
