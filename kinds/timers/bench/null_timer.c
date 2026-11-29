/* The null configuration of the size measure (onetimer.py sizes_of; lab/plans/2026-11-28-timers-cost.md,
 * section 2): a timer library that does nothing, linked once per board into an image that is never written to a
 * board. A configuration's bytes are the input sections its image has and this image has not (as the pools kind's
 * null_pool.c), so the harness, the timing code, the reference, the start-up code and the C library count for
 * neither. Its own names begin with "nulltimer_", so none meets a configuration's. */
#include "../timer.h"

static void nulltimer_init(void) {}
static int nulltimer_start(unsigned id, uint32_t delay) { (void)id; (void)delay; return 0; }
static int nulltimer_stop(unsigned id) { (void)id; return 0; }
static void nulltimer_expire(void) {}

const timer_adapter adapter_null = {
    .name = "null (size measure only)", .init = nulltimer_init, .start = nulltimer_start, .stop = nulltimer_stop,
    .expire = nulltimer_expire, .poll = 0, .width = 32, .max_delay = 1u << 30,
};
