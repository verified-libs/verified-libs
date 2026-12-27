/* Contiki-NG's callback timers (os/sys/ctimer.c) on its event timers
 * (etimer.c), its timers (timer.c) and its process loop (process.c), pinned
 * in libs.lock (release/v5.2, 4ccd1a3, the pools kind's pin), compiled here
 * unchanged (#include), so that init can put their state back:
 * - the platform part is ours: clock_time() is the test's time, a 32-bit
 *   clock (shims/contiki/contiki-conf.h); a periodic clock interrupt calls
 *   etimer_request_poll() at every tick ("Typically, this function would be
 *   called from the timer interrupt handler when the clock has ticked",
 *   etimer.h). The test calls it once per tick (periodic), and its main loop
 *   (poll) runs the processes until none has an event (process_run), as a
 *   Contiki-NG main loop does;
 * - rtimer-arch.h and the log are ours (shims/contiki), only for the headers;
 * - the test gives delays up to 4096 ticks (the test's limit for a periodic
 *   tick, not Contiki-NG's).
 * What it documents: a ctimer's callback runs in a process (ctimer.c,
 *   ctimer_process); "It is not safe to manipulate callback timers within an
 *   interrupt context" (ctimer.h); etimer_request_poll is among the
 *   "Functions called from timer interrupts" (etimer.h). Nothing about the
 *   order of timers that expire together: etimer_process posts them in the
 *   order of its list, the last set first (etimer.c, add_timer), so C3 is
 *   observed, not judged (ORDER_NONE). stop: ctimer_stop says nothing about
 *   whether it was pending: -1. timer_expired: (clock_time() - start) >=
 *   interval, unsigned (timer.c), so the alarm is due at start + delay; no
 *   bound on how late is stated (C2a observed). */
#include <string.h>
#include "timer.h"

#include "sys/process.c"
#include "sys/timer.c"
#include "sys/etimer.c"
#include "sys/ctimer.c"
#include "lib/list.c"

clock_time_t clock_time(void) { return (clock_time_t)vt_now(); }

static struct ctimer t[TIMER_N];

static void cb(void *arg) { timer_fired((unsigned)(uintptr_t)arg); }

static void ck_init(void)
{
    memset(t, 0, sizeof t);
    process_list = NULL;
    process_current = NULL;
    nevents = fevent = 0;
    poll_requested = false;
    process_init();
    process_start(&etimer_process, NULL);
    ctimer_init();
    while (process_run()) {}
}
static int ck_start(unsigned id, uint32_t delay)
{
    ctimer_set(&t[id], (clock_time_t)delay, cb, (void *)(uintptr_t)id);
    return 0;
}
static int ck_stop(unsigned id) { ctimer_stop(&t[id]); return -1; }
static void ck_tick(void) { etimer_request_poll(); }
static void ck_poll(void) { while (process_run()) {} }

const timer_adapter adapter_contiki = {
    .name = "Contiki-NG ctimer (C)", .init = ck_init, .start = ck_start, .stop = ck_stop, .expire = ck_tick, .poll = ck_poll,
    .width = 32, .max_delay = 4096, .periodic = 1,
    /* documented: no bound on lateness, nothing on order (claims.tsv) */
    .late = 0, .late_doc = 0, .early = 0, .order_doc = ORDER_NONE, .stop_doc = 0,
};
