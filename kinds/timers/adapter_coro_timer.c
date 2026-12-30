/* embedded-coro's soft timers (qtf-dev/embedded-coro 1.0.0, d2d7b3b: inc/co_timer.h, src/co_timer.c, and the scheduler that runs
 * them, src/coro.c): a list of timers that co_sched_run walks in the main loop. Its documented use: co_sched_init with a
 * function that gives the milliseconds, co_timer_init once per timer (CO_TIMER_ONESHOT), co_timer_start(sched, timer,
 * offset_ms), and co_sched_run in the main loop ("运行在主循环调度器上下文", co_timer.h:6: they run in the main loop's scheduler).
 * - A start gives the delay as offset_ms: "0 表示立即在下一轮调度触发；>0 表示 offset_ms 后首次触发" (co_timer.h:77: 0 is the next round,
 *   above 0 the first expiry after offset_ms). A start of a running timer sets it anew.
 * - A stop is co_timer_stop: it answers CO_OK whether the timer was running or not: -1, "the library does not say".
 * - Time: the test's count, 32 bits, compared by a signed difference; the largest delay is the library's, 2^31 - 1.
 * - One priority for all (0). No task of the scheduler, no idle hook, no microsecond clock (its statistics of a callback's
 *   length need one); otherwise the library is built as it ships (co_cfg.h). */
#include <string.h>
#include "timer.h"
#include "coro.h"

static uint32_t now_ms(void) { return (uint32_t)vt_now(); }
static co_sched_t sched;
static co_timer_t t[TIMER_N];

static void cb(co_timer_t *timer, void *ctx) { (void)timer; timer_fired((unsigned)(uintptr_t)ctx); }
static void cs_init(void)
{
    static const co_sched_cfg_t cfg = { .time_ms_fn = now_ms };
    co_sched_init(&sched, &cfg);
    for (unsigned i = 0; i < TIMER_N; i++)
        co_timer_init(&t[i], cb, (void *)(uintptr_t)i, 1, CO_TIMER_ONESHOT, 0);
}
static int cs_start(unsigned id, uint32_t delay) { return co_timer_start(&sched, &t[id], delay) == CO_OK ? 0 : 1; }
static int cs_stop(unsigned id) { co_timer_stop(&t[id]); return -1; }
static void cs_poll(void) { co_sched_run(&sched); }

const timer_adapter adapter_coro_timer = {
    .name = "embedded-coro, soft timers (C)", .init = cs_init, .start = cs_start, .stop = cs_stop, .expire = 0,
    .poll = cs_poll, .width = 32, .max_delay = CO_MAX_DELAY_MS,
    /* documented: no bound on lateness, an order by priority and not by due time, a stop answers nothing (claims.tsv) */
    .late = 0, .late_doc = 0, .early = 0, .order_doc = ORDER_NONE, .stop_doc = 0,
};
