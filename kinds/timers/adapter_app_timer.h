/* app_timer (eriknyquist/app_timer, app_timer.c and app_timer_api.h), pinned in libs.lock at 63f5dce
 * (APP_TIMER_VERSION "v1.0.1"). The body of its four configurations, one per documented counter option (README.md
 * "Build options"): each adapter_app_timer*.c sets AT_NAME, AT_PFX, AT_TITLE and its option (none,
 * APP_TIMER_CONTINUOUS_COUNTER, APP_TIMER_FREERUNNING_COUNTER, APP_TIMER_RECONFIG_WITHOUT_STOPPING), then includes this
 * file, which compiles the library into that configuration's object, unchanged; its public functions get the
 * configuration's prefix (AT_PFX), so that the four objects link together in the host test.
 * Its documented use (app_timer_api.h, the file's head): a hardware model (app_timer_hw_model_t) for one
 * timer/counter, app_timer_target_count_reached() called "inside the interrupt handler" of that counter,
 * app_timer_init(&model), then app_timer_create and app_timer_start for as many timers as needed.
 * - The hardware model is the test's time source (timer.h), 32 bits (the library's default APP_TIMER_COUNT_UINT32,
 *   max_count 0xFFFFFFFF); set_interrupts_enabled = timer_irq_disable / timer_irq_restore; units_to_timer_counts =
 *   the identity (the test's delay is in counts). Two models (below):
 *   the default (no counter option): the counter of app_timer_hw_model_t's own words, which counts only while
 *     running ("If true, start counting. If false, stop counting.") and keeps its value through a new period (the
 *     default allows a reset, README.md "Continuous counter"; this one does not reset);
 *   APP_TIMER_CONTINUOUS_COUNTER: a free-running counter with a compare-match interrupt, written to the three
 *     requirements of README.md "Continuous counter" (each at its place below).
 *   The default model serves APP_TIMER_FREERUNNING_COUNTER alone and APP_TIMER_RECONFIG_WITHOUT_STOPPING alone as
 *   well: its counter keeps counting past the target count (README.md "Choosing a counter option") and a new period
 *   can be set while it runs.
 * - The compare's match, in both models, as the author's (2026-12-18, the project inbox) and the author's example models
 *   (63f5dce, example_hw_models/arduino_uno/hw_model/arduino_app_timer.c): a match the hardware has latched and the
 *   interrupt has not taken is not lost while the compare interrupt is off (set_timer_running(false)) or while
 *   interrupts are off (set_interrupts_enabled: the test's timer_irq_disable keeps it pending); it is cleared only by
 *   a new period (set_timer_period_counts: "Clear any compare match flag left over from the previous period",
 *   arduino_app_timer.c:78-82) or by the interrupt taking it (at_expire). The harness keeps no such latch across
 *   a vt_cancel, so the models keep it: hit is the match as the hardware holds it (reached and not yet taken).
 * - The hardware model's two duties that v1.0.1 names (app_timer_api.h:245-247, 276-285): set_timer_period_counts clears an
 *   interrupt still pending for the old period (hw_period: vt_cancel, in both models); set_interrupts_enabled saves the
 *   state when it disables and gives it back when it enables (hw_irq), so calls may nest. Its third, for a counter that
 *   resets at the target count (:226-230), does not arise: neither model's counter resets.
 * - The running count is the library's default, 32 bits, since v1.0.1, which handles its wrap. Up to v1.0.0 our build used
 *   APP_TIMER_RUNNING_COUNT_UINT64, so the costs measured then are not of the same build. The longest period, and max_delay
 *   here, is 31/32 of the running count's range (app_timer_api.h:363-364); the tests give at most 2^29.
 * - app_timer_start refuses a delay of 0 (APP_TIMER_INVALID_PARAM): min_delay 1.
 * - app_timer_stop returns APP_TIMER_OK whether or not the timer was pending: stop is -1, "the library does not say".
 * - The library's state is in statics of its file; app_timer_init runs once (_initialized). Its file is compiled
 *   here, unchanged (#include of app_timer.c), so that init can put the statics back: a test that corrupted the list
 *   (the concurrency check) cannot hang the next. */
#include <stdbool.h>
#include <stdint.h>
#include <string.h>
#include "timer.h"
#define AT_CAT2(a, b) a##b
#define AT_CAT(a, b) AT_CAT2(a, b)
#define app_timer_target_count_reached AT_CAT(AT_PFX, target_count_reached)
#define app_timer_create AT_CAT(AT_PFX, create)
#define app_timer_start AT_CAT(AT_PFX, start)
#define app_timer_stop AT_CAT(AT_PFX, stop)
#define app_timer_is_active AT_CAT(AT_PFX, is_active)
#define app_timer_stats AT_CAT(AT_PFX, stats)
#define app_timer_init AT_CAT(AT_PFX, init)
#include "app_timer.c"

static app_timer_t t[TIMER_N];

#ifndef APP_TIMER_CONTINUOUS_COUNTER
/* The default: the counter is base + (now - run_start) while running, base while stopped; the compare is run_start +
 * the counts left; a compare reached already (the time source moves on each read) is made pending at once (vt_pend),
 * as a driver that finds its compare passed. set_timer_period_counts clears a match not taken (vt_cancel);
 * set_timer_running(false) stops the counter and the compare, and a match already latched stays pending. */
static app_timer_count_t period, base;
static uint64_t run_start;
static bool running, taken;

static app_timer_count_t hw_read(void)
{
    return running ? (app_timer_count_t)(base + (app_timer_count_t)(vt_now() - run_start)) : base;
}
static void hw_arm(void)
{
    vt_set_alarm(run_start + period);
    if (!taken && (uint32_t)(vt_now() - run_start) >= period) vt_pend();
}
static void hw_period(app_timer_count_t counts)
{
    period = counts;
    taken = false;
    vt_cancel();   /* the old period's match, if not taken, is cleared */
    if (running) { base = hw_read(); run_start = vt_now(); hw_arm(); }
}
static void hw_running(bool enabled)
{
    if (enabled && !running) { running = true; run_start = vt_now(); hw_arm(); }
    else if (!enabled && running) {
        uint64_t n = vt_now();
        bool hit = !taken && (uint32_t)(n - run_start) >= period;
        base = (app_timer_count_t)(base + (app_timer_count_t)(n - run_start));
        running = false;
        vt_cancel();
        if (hit) vt_pend();   /* a match latched before the stop stays pending */
    }
}
static void hw_taken(void) { taken = true; }
static void hw_reset(void) { period = 0u; base = 0u; run_start = 0u; running = false; taken = false; }
#else
/* APP_TIMER_CONTINUOUS_COUNTER: the counter is the test's count itself, which nothing here sets, stops or resets.
 * - "read_timer_counts returns the counter value, which counts from 0 up to max_count, and then wraps back around
 *   to 0": vt_now() is the count masked to 32 bits; max_count 0xFFFFFFFF.
 * - "set_timer_period_counts(counts) generates the interrupt counts counts after it is called, without changing the
 *   counter value": the compare is the count read at the call plus counts (vt_set_alarm); a match of the old compare
 *   not taken is cleared (vt_cancel, as arduino_app_timer.c:78-82); a compare that the count has reached already by
 *   the time it is set (the time source moves on each read) is made pending at once (vt_pend), as a driver that
 *   finds its compare passed. Nothing else is written.
 * - "set_timer_running only enables/disables the interrupt": false turns the compare's interrupt off (the harness's
 *   compare off, vt_cancel) and the match goes on being latched; true turns it on again: a match that came while it
 *   was off, and was not cleared by a new period, is taken at once (vt_pend), as the author describes and
 *   arduino_app_timer.c:86-97 does (TIMSK1 only); otherwise the compare last set is armed. The counter goes on
 *   counting either way. (The latch is the compare reached, counted modulo 2^32 from the period's start: the test's
 *   times with the interrupt off are far shorter than a wrap.) */
static app_timer_count_t cmp_from, cmp_counts;
static bool cmp_set, irq_on, taken;

static app_timer_count_t hw_read(void) { return (app_timer_count_t)vt_now(); }
static void hw_arm(void)
{
    vt_set_alarm((uint64_t)(app_timer_count_t)(cmp_from + cmp_counts));
    if (!taken && (app_timer_count_t)(vt_now() - cmp_from) >= cmp_counts) vt_pend();
}
static void hw_period(app_timer_count_t counts)
{
    cmp_from = hw_read();
    cmp_counts = counts;
    cmp_set = true;
    taken = false;
    vt_cancel();   /* the old period's match, if not taken, is cleared */
    if (irq_on) hw_arm();
}
static void hw_running(bool enabled)
{
    if (enabled && !irq_on) {
        irq_on = true;
        if (cmp_set) hw_arm();   /* a match latched while the interrupt was off is taken now */
    } else if (!enabled && irq_on) {
        irq_on = false;
        vt_cancel();
    }
}
static void hw_taken(void) { taken = true; }
static void hw_reset(void) { cmp_from = 0u; cmp_counts = 0u; cmp_set = false; irq_on = false; taken = false; }
#endif

static bool hw_init(void) { return true; }
static app_timer_running_count_t hw_units(app_timer_period_t time) { return (app_timer_running_count_t)time; }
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
    /* the library's statics as at reset (app_timer.c:116-156) */
    _running_timer_count = 0u;
    _active_timers.head = NULL;
    _active_timers.tail = NULL;
    _last_timer_period = 0u;
    _counts_after_last_start = 0u;
    _inside_target_count_reached = false;
#ifdef APP_TIMER_FREERUNNING_COUNTER   /* APP_TIMER_CONTINUOUS_COUNTER defines it too */
    _expiry_may_be_stale = false;
#endif
    _initialized = false;
    hw_reset();
    memset(t, 0, sizeof t);
    (void)app_timer_init(&hw);
    for (unsigned i = 0; i < TIMER_N; i++) (void)app_timer_create(&t[i], cb, APP_TIMER_TYPE_SINGLE_SHOT);
}
static int at_start(unsigned id, uint32_t delay)
{
    return app_timer_start(&t[id], (app_timer_period_t)delay, (void *)(uintptr_t)id) == APP_TIMER_OK ? 0 : 1;
}
static int at_stop(unsigned id) { (void)app_timer_stop(&t[id]); return -1; }
static void at_expire(void) { hw_taken(); app_timer_target_count_reached(); }   /* taking the interrupt clears the match */

const timer_adapter AT_NAME = {
    .name = AT_TITLE, .init = at_init, .start = at_start, .stop = at_stop, .expire = at_expire, .poll = 0,
    .width = 32, .max_delay = 0xFFFFFFFFu - 0xFFFFFFFFu / 32u, .min_delay = 1,
    /* documented: no bound on lateness, nothing on order (claims.tsv) */
    .late = 0, .late_doc = 0, .early = 0, .order_doc = ORDER_NONE, .stop_doc = 0,
};
