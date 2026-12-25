/* embassy-time-queue-utils's generic timer queue (embassy-rs/embassy,
 * embassy-time-queue-utils 0.3.2, 58979ca, feature generic-queue-128), in a
 * time driver of ours written as embassy-time-driver documents one: the Rust
 * side is rust/src/lib.rs, a static library with a C interface (Makefile).
 * - the queue is protected by a critical section: the test's interrupts off;
 * - a start is `schedule_wake(now + delay, waker)`, then the alarm is set to the
 *   next expiration, dequeuing again while it has passed; the alarm interrupt
 *   does the same;
 * - the time is the test's 64-bit count: no wrap is tested;
 * - no stop: the queue has no way to remove a waker (an embassy timer whose
 *   future is dropped is still woken at its time).
 * What it documents: next_expiration "Dequeues expired timers and returns the
 * next alarm time" (queue_generic.rs); nothing on lateness or on the order of
 * the wakes; the driver's queue "protected by an appropriate mutex (e.g.
 * critical_section::Mutex)" (embassy-time-driver src/lib.rs). See claims.tsv. */
#include "timer.h"

void vl_embassy_init(void);
int vl_embassy_start(unsigned id, uint32_t delay);
void vl_embassy_expire(void);

static int em_start(unsigned id, uint32_t delay) { return vl_embassy_start(id, delay); }

const timer_adapter adapter_embassy = {
    .name = "embassy-time-queue-utils, generic queue (Rust)", .init = vl_embassy_init, .start = em_start, .stop = 0,
    .expire = vl_embassy_expire, .poll = 0,
    .width = 64, .max_delay = 1u << 30,
    /* documented: no bound on lateness, nothing on order, no stop (claims.tsv) */
    .late = 0, .late_doc = 0, .early = 0, .order_doc = ORDER_NONE, .stop_doc = 0,
};
