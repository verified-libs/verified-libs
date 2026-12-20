/* equeue (geky/equeue: equeue.c, equeue.h, equeue_platform.h), pinned in libs.lock at v1.1.0 (3a8a8b1, 2019-08-04;
 * the reviewer's ruling of 2026-12-17: the standalone library, whose port interface is its documentation). Its
 * documented use (equeue.h): a queue in a buffer of the user's (equeue_create_inplace), equeue_call_in(q, ms, cb,
 * data) posts an event after ms milliseconds and returns its id (0: no memory), equeue_cancel(q, id) cancels it, and
 * equeue_dispatch(q, 0) runs the due events and returns ("does not wait and is irq safe"). So the expiry runs in poll.
 * - The port (equeue_platform.h: "Uncomment to select a supported platform or reimplement this file for a specific
 *   target"): its bare-metal branch, EQUEUE_PLATFORM_MBED without an RTOS (the Makefile's -D; the file is used
 *   unchanged), whose mutex is an unsigned and semaphore a volatile int; the functions are this file's, written to
 *   the header's words, nothing more:
 *     equeue_tick: the test's count; "Must intentionally overflow to 0 after 2^32-1", so the width is 32 (the wrap
 *       is tested);
 *     the mutex: "at minimum a non-recursive mutex that is safe in interrupt contexts ... simply disabling interrupts
 *       is acceptable": lock = interrupts off, unlock = interrupts on (no saved state, no nesting);
 *     the semaphore: "equeue_signal_wait may even be implemented as a single return statement".
 * - The delay is an int of milliseconds (one tick is one millisecond here): max_delay is INT_MAX; the library
 *   compares due times by a signed difference.
 * - stop: equeue_cancel returns nothing: -1, "the library does not say". "It is safe to call equeue_cancel after an
 *   event has already been dispatched": the adapter cancels the timer's last event id whether it has fired or not.
 * - The buffer holds TIMER_N events of equeue_call_in (EQUEUE_EVENT_SIZE each: the event and its callback and data),
 *   no more, and no heap; a start the queue has no room for is refused (start answers 1). */
#include <limits.h>
#include <stdint.h>
#include <string.h>
#include "timer.h"
#include "equeue.c"

void equeue_tick_init(void) {}
unsigned equeue_tick(void) { return (unsigned)vt_now(); }
int equeue_mutex_create(equeue_mutex_t *m) { *m = 0; return 0; }
void equeue_mutex_destroy(equeue_mutex_t *m) { (void)m; }
void equeue_mutex_lock(equeue_mutex_t *m) { (void)m; (void)timer_irq_disable(); }
void equeue_mutex_unlock(equeue_mutex_t *m) { (void)m; timer_irq_restore(0); }
int equeue_sema_create(equeue_sema_t *s) { *s = 0; return 0; }
void equeue_sema_destroy(equeue_sema_t *s) { (void)s; }
void equeue_sema_signal(equeue_sema_t *s) { (void)s; }
bool equeue_sema_wait(equeue_sema_t *s, int ms) { (void)s; (void)ms; return false; }

static equeue_t q;
static unsigned char buf[TIMER_N * EQUEUE_EVENT_SIZE] __attribute__((aligned(8)));
static volatile int ev[TIMER_N];

static void eq_cb(void *p) { timer_fired((unsigned)(uintptr_t)p); }
static void eq_init(void)
{
    memset((void *)ev, 0, sizeof ev);
    equeue_create_inplace(&q, sizeof buf, buf);
}
static int eq_start(unsigned id, uint32_t delay)
{
    int e = equeue_call_in(&q, (int)delay, eq_cb, (void *)(uintptr_t)id);
    if (!e) return 1;
    ev[id] = e;
    return 0;
}
static int eq_stop(unsigned id)
{
    int e = ev[id];
    ev[id] = 0;
    if (e) equeue_cancel(&q, e);
    return -1;
}
static void eq_poll(void) { equeue_dispatch(&q, 0); }

const timer_adapter adapter_equeue = {
    .name = "equeue (C)", .init = eq_init, .start = eq_start, .stop = eq_stop, .expire = 0,
    .poll = eq_poll, .width = 32, .max_delay = INT_MAX,
    /* documented: no bound on lateness, nothing on order, stop answers nothing (claims.tsv) */
    .late = 0, .late_doc = 0, .early = 0, .order_doc = ORDER_NONE, .stop_doc = 0,
};
