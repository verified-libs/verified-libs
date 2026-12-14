/* NuttX's watchdog timers (sched/wdog: wd_start.c, wd_cancel.c,
 * wd_initialize.c), pinned in libs.lock (nuttx-13.1.0, 2b5c0de), built alone:
 * - the configuration a NuttX build would generate is ours
 *   (shims/nuttx/nuttx/config.h): tickless with an alarm
 *   (CONFIG_SCHED_TICKLESS, CONFIG_SCHED_TICKLESS_ALARM), and a few options
 *   only the headers read;
 * - on the host the headers are NuttX's own (its C library's included) and
 *   the sim architecture's; clock_t is int64_t at this version, so the time
 *   is 64 bits and no wrap is tested (as for MultiTimer);
 * - the port is ours: up_irq_save/up_irq_restore are the test's interrupts
 *   off; clock_systime_ticks is the test's time; up_alarm_tick_start(ticks)
 *   asks for the interrupt at the absolute tick, replacing an earlier request,
 *   pending at once if that tick has passed; up_alarm_cancel cancels it and
 *   gives the current time;
 * - the timer interrupt calls wd_timer(now), the watchdog's part of what
 *   NuttX's scheduler does on an alarm (nxsched_process_timer, not built).
 * What it documents: wd_start: the function is called "from the interrupt
 * level"; "Watchdog timers may be started from the interrupt level"; "may be
 * canceled from the interrupt level" (wd_cancel). wd_start's delay is
 * clock_delay2abstick: now + delay + 1 (include/nuttx/clock.h), one tick
 * after the delay; no bound on how late is stated (C2a observed). stop's
 * answer: wd_cancel returns OK only if the watchdog was active (its code);
 * its documentation says only "Zero (OK) is returned on success", so the
 * answer is observed. The three files are compiled here, unchanged
 * (#include), so that init can put their state back for the next trial. */
#include <string.h>
#include "timer.h"

#include "wdog/wd_initialize.c"
#include "wdog/wd_start.c"
#include "wdog/wd_cancel.c"

/* ---- our port ---- */
irqstate_t up_irq_save(void) { return (irqstate_t)timer_irq_disable(); }
void up_irq_restore(irqstate_t flags) { timer_irq_restore((unsigned)flags); }
clock_t clock_systime_ticks(void) { return (clock_t)vt_now(); }

int up_alarm_tick_start(clock_t ticks)
{
    vt_cancel();
    vt_set_alarm((uint64_t)ticks);
    if (clock_compare(ticks, (clock_t)vt_now())) vt_pend();   /* that tick has come already */
    return OK;
}
int up_alarm_cancel(FAR struct timespec *ts)
{
    vt_cancel();
    if (ts) {
        clock_t now = (clock_t)vt_now();
        ts->tv_sec = (time_t)(now / (1000000 / CONFIG_USEC_PER_TICK));
        ts->tv_nsec = (long)((now % (1000000 / CONFIG_USEC_PER_TICK)) * CONFIG_USEC_PER_TICK * 1000);
    }
    return OK;
}

/* ---- the adapter ---- */
static struct wdog_s w[TIMER_N];

static void cb(wdparm_t arg) { timer_fired((unsigned)arg); }

static void nx_init(void)
{
    memset(w, 0, sizeof w);
    list_initialize(&g_wdactivelist);
    g_wdtimernested = false;
    g_wdexpired = 0;
}
static int nx_start(unsigned id, uint32_t delay) { return wd_start(&w[id], (clock_t)delay, cb, (wdparm_t)id) == OK ? 0 : -1; }
static int nx_stop(unsigned id) { return wd_cancel(&w[id]) == OK; }
static void nx_expire(void) { wd_timer(clock_systime_ticks()); }

const timer_adapter adapter_nuttx = {
    .name = "NuttX watchdog timers (C)", .init = nx_init, .start = nx_start, .stop = nx_stop, .expire = nx_expire, .poll = 0,
    .width = 64, .max_delay = 1u << 30,
    /* documented: no bound on lateness, nothing on order or on what wd_cancel returns for an idle watchdog
     * (claims.tsv) */
    .late = 0, .late_doc = 0, .early = 0, .order_doc = ORDER_NONE, .stop_doc = 0,
};
