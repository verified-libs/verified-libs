/* app_timer (eriknyquist/app_timer, app_timer.c and app_timer_api.h), pinned in
 * libs.lock at 56f1c98 (APP_TIMER_VERSION "v0.9.0"). Its documented use
 * (app_timer_api.h, the file's head): a hardware model (app_timer_hw_model_t)
 * for one timer/counter, app_timer_target_count_reached() called "inside the
 * interrupt handler" of that counter, app_timer_init(&model), then
 * app_timer_create and app_timer_start for as many timers as needed.
 * - The hardware model is the test's time source (timer.h):
 *     a counter that counts only while running (below), 32 bits (the
 *     library's default APP_TIMER_COUNT_UINT32), its interrupt after the
 *     period's counts of running; stopped: vt_cancel()
 *     set_interrupts_enabled   = timer_irq_disable / timer_irq_restore
 *     units_to_timer_counts    = the identity (the test's delay is in counts)
 *     max_count                = 0xFFFFFFFF
 * - The running count is the documented APP_TIMER_RUNNING_COUNT_UINT64: the
 *   default 32 bits "allows the app_timer module to have timers running
 *   continuously for up to 2^32(-1) ticks" (app_timer_api.h:81-84), less than
 *   the test's timers run (the reviewer's ruling, 2026-12-15).
 * - app_timer_start refuses a delay of 0 (APP_TIMER_INVALID_PARAM): min_delay 1.
 * - app_timer_stop returns APP_TIMER_OK whether or not the timer was pending:
 *   stop is -1, "the library does not say".
 * - The library's state is in statics of its file; app_timer_init runs once
 *   (_initialized). Its file is compiled here, unchanged (#include of
 *   app_timer.c), so that init can put the statics back: a test that corrupted
 *   the list (the concurrency check) cannot hang the next. */
#include <stdbool.h>
#include <stdint.h>
#include <string.h>
#include "timer.h"
#define APP_TIMER_RUNNING_COUNT_UINT64
#include "app_timer.c"

static app_timer_t t[TIMER_N];
/* The hardware counter as the model's contract has it (app_timer_api.h, app_timer_hw_model_t): it counts only while
 * running ("If true, start counting. If false, stop counting."), and the interrupt comes "after a specific number of
 * counts" of running. On the test's time source: the counter is base + (now - run_start) while running, base while
 * stopped; the compare is run_start + the counts left; a compare reached already (the time source moves on each read)
 * is made pending at once (vt_pend), as a driver that finds its compare passed. */
static app_timer_count_t period, base;
static uint64_t run_start;
static bool running;

static bool hw_init(void) { return true; }
static app_timer_running_count_t hw_units(app_timer_period_t time) { return (app_timer_running_count_t)time; }
static app_timer_count_t hw_read(void)
{
    return running ? (app_timer_count_t)(base + (app_timer_count_t)(vt_now() - run_start)) : base;
}
static void hw_arm(void)
{
    vt_set_alarm(run_start + period);
    if ((uint32_t)(vt_now() - run_start) >= period) vt_pend();
}
static void hw_period(app_timer_count_t counts)
{
    period = counts;
    if (running) { base = hw_read(); run_start = vt_now(); hw_arm(); }
}
static void hw_running(bool enabled)
{
    if (enabled && !running) { running = true; run_start = vt_now(); hw_arm(); }
    else if (!enabled && running) { base = hw_read(); running = false; vt_cancel(); }
}
static void hw_irq(bool enabled, app_timer_int_status_t *status)
{
    if (enabled) timer_irq_restore((unsigned)*status);
    else *status = (app_timer_int_status_t)timer_irq_disable();
}

static app_timer_hw_model_t hw = {
    .init = hw_init, .units_to_timer_counts = hw_units, .read_timer_counts = hw_read,
    .set_timer_period_counts = hw_period, .set_timer_running = hw_running,
    .set_interrupts_enabled = hw_irq, .max_count = 0xFFFFFFFFu,
};

static void cb(void *context) { timer_fired((unsigned)(uintptr_t)context); }

static void at_init(void)
{
    /* the library's statics as at reset (app_timer.c:69-95) */
    _running_timer_count = 0u;
    _active_timers.head = NULL;
    _active_timers.tail = NULL;
    _last_timer_period = 0u;
    _counts_after_last_start = 0u;
    _inside_target_count_reached = false;
    _initialized = false;
    period = 0u;
    base = 0u;
    run_start = 0u;
    running = false;
    memset(t, 0, sizeof t);
    (void)app_timer_init(&hw);
    for (unsigned i = 0; i < TIMER_N; i++) (void)app_timer_create(&t[i], cb, APP_TIMER_TYPE_SINGLE_SHOT);
}
static int at_start(unsigned id, uint32_t delay)
{
    return app_timer_start(&t[id], (app_timer_period_t)delay, (void *)(uintptr_t)id) == APP_TIMER_OK ? 0 : 1;
}
static int at_stop(unsigned id) { (void)app_timer_stop(&t[id]); return -1; }
static void at_expire(void) { app_timer_target_count_reached(); }

const timer_adapter adapter_app_timer = {
    .name = "app_timer (C)", .init = at_init, .start = at_start, .stop = at_stop, .expire = at_expire, .poll = 0,
    .width = 32, .max_delay = 0xFFFFFFFFu, .min_delay = 1,
    /* documented: no bound on lateness, nothing on order (claims.tsv) */
    .late = 0, .late_doc = 0, .early = 0, .order_doc = ORDER_NONE, .stop_doc = 0,
};
