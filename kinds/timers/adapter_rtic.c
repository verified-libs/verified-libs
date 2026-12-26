/* rtic-time's timer queue (rtic-rs/rtic, rtic-time 3.1.0, fdb6fdb), with a
 * backend of ours: rust/src/rtic.rs, in the static library of rust/ (Makefile).
 * - 32-bit ticks: the queue compares them with wrapping (tick_type.rs), so the
 *   wrap is tested;
 * - a timer is the future of TimerQueue::delay, polled once with a waker of its
 *   own; its expiry is the wake, from on_monotonic_interrupt in the timer
 *   interrupt; a stop drops the future, which takes it out of the queue;
 * - the queue's critical sections are the test's interrupts off.
 * What it documents: delay: "Delay for at least some duration of time", one
 * tick added ("by definition timers have an uncertainty of one period");
 * on_monotonic_interrupt: "Call this in the interrupt handler of the hardware
 * timer"; the queue "uses global critical sections"; nothing on lateness or on
 * the order of the wakes (timer_queue.rs). See claims.tsv. */
#include "timer.h"

void vl_rtic_init(void);
int vl_rtic_start(unsigned id, uint32_t delay);
int vl_rtic_stop(unsigned id);
void vl_rtic_expire(void);

static int rt_start(unsigned id, uint32_t delay) { return vl_rtic_start(id, delay); }
static int rt_stop(unsigned id) { return vl_rtic_stop(id); }

const timer_adapter adapter_rtic = {
    .name = "rtic-time timer queue (Rust)", .init = vl_rtic_init, .start = rt_start, .stop = rt_stop,
    .expire = vl_rtic_expire, .poll = 0,
    .width = 32, .max_delay = 1u << 30,
    /* documented: never early ("at least"); no bound on lateness, nothing on order, no answer from a stop */
    .late = 0, .late_doc = 0, .early = 0, .order_doc = ORDER_NONE, .stop_doc = 0,
};
