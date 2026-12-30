/* wheel-machines (seuros/wheel_machines, crate wheel-machines 0.8.0, 4ead3f3): a hierarchical timing wheel in Rust, no std
 * and no heap, over ticks the caller supplies; "The wheel has no clock and fires no callbacks" (README.md:17). Its calls are
 * in rust/wheel-machines/src/lib.rs, a static library of its own.
 * - 64-bit ticks: no wrap is tested;
 * - the expiry is the main loop's: tick(now), one id at a time;
 * - the smallest delay is 1: a deadline at the current tick is refused;
 * - what it documents and the kind judges: every id due at the tick is out when a drain is caught up, so an alarm fires in
 *   the first service at or after its due time (late 0); "in deadline order, equal deadlines in registration order"; and
 *   what a cancel answers. See claims.tsv.
 * VL_HOST (the host tests only): a second configuration, the same code judged on the other half of the order: the kind
 * judges either the order of due times (ORDER_DUE) or the order of alarms due together (ORDER_SAME_ACT), and this library
 * documents both. */
#include "timer.h"

void vl_wheel_init(void);
int vl_wheel_start(unsigned id, uint32_t delay);
int vl_wheel_stop(unsigned id);
void vl_wheel_poll(void);

static int wm_start(unsigned id, uint32_t delay) { return vl_wheel_start(id, delay); }
static int wm_stop(unsigned id) { return vl_wheel_stop(id); }

#ifdef VL_HOST
const timer_adapter adapter_wheel_machines_equal = {
    .name = "wheel-machines, alarms due together (Rust)", .init = vl_wheel_init, .start = wm_start, .stop = wm_stop,
    .expire = 0, .poll = vl_wheel_poll, .width = 64, .max_delay = UINT32_MAX, .min_delay = 1,
    .late = 0, .late_doc = 1, .early = 0, .order_doc = ORDER_SAME_ACT, .stop_doc = 1,
};
#endif
const timer_adapter adapter_wheel_machines = {
    .name = "wheel-machines (Rust)", .init = vl_wheel_init, .start = wm_start, .stop = wm_stop,
    .expire = 0, .poll = vl_wheel_poll, .width = 64, .max_delay = UINT32_MAX, .min_delay = 1,
    .late = 0, .late_doc = 1, .early = 0, .order_doc = ORDER_DUE, .stop_doc = 1,
};
