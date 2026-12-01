/* What the board support (firmware/common/<board>/board.h) needs from a bench: the type of a timed call. */
#pragma once
#include <stdint.h>

typedef uint32_t (*rb_op)(uintptr_t a, uintptr_t b);
