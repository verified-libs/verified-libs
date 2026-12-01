/* The board support's part that pbmain.c uses, for its host run (bench/hostrun.sh): the same harness file built on the
 * host with one library, so that the four sets' verdicts it writes (struct results) can be set beside step A's host
 * results case by case. Nothing is timed (time_call calls the operation and counts 1), the cache calls do nothing, the
 * guards' table is empty and the stack is not painted; the result block is printed as words, one per line, for
 * bench/pbdecode.py. Never built for a board. */
#pragma once
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include "bench.h"

#define BOARD_ID 0u
#define BOARD_READ_OVERHEAD 0u
#define BOARD_VTOR() 0u

#ifndef VL_HOST_NONCE
#define VL_HOST_NONCE 0u   /* the run number; 0x53 in its low byte: the smoke (hostrun.py builds both) */
#endif
static uint32_t host_sel[4] = { 0, 0, 0, VL_HOST_NONCE };
#define SEL host_sel
#define VL_SELECT_DEFINE

static inline void board_init(void) {}
static inline uint32_t board_clock_hz(void) { return 0; }
static inline void board_cache(int on) { (void)on; }
static inline int board_counter_running(void) { return 1; }
static inline void board_idle(void) { exit(0); }
static uint32_t time_call(rb_op op, uintptr_t a, uintptr_t b, uint32_t *ret)
{
    *ret = op(a, b);
    return 1;
}
static void host_dump(const volatile uint32_t *w, size_t n)
{
    for (size_t i = 0; i < n; i++) printf("%08x\n", (unsigned)w[i]);
}
