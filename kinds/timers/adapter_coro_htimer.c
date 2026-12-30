/* embedded-coro's hard timers (qtf-dev/embedded-coro 1.0.0, d2d7b3b: inc/co_htimer.h, src/co_htimer.c): a list of timers that
 * a periodic timer interrupt walks. Its documented use: co_htimer_tick_isr(mgr) in the interrupt, once per tick; from the
 * main loop init, start, stop and remove, under a lock the user injects ("主循环对硬定时器的增删启停操作通过注入的嵌套临界区锁保护",
 * co_htimer.h:9: the main loop's adding, removing, starting and stopping are protected by the injected nesting lock). For a
 * callback it gives one call, co_htimer_restart_isr ("仅限同源 ISR 回调中调用", co_htimer.h:109: only in a callback of the same
 * interrupt); this adapter starts nothing in a callback.
 * - A one-shot of any delay: co_htimer_init once per timer (CO_TIMER_ONESHOT), then co_htimer_start(mgr, timer, delay): its
 *   offset_ticks is the time to the first expiry ("首次触发偏移节拍", :104), and 0 there means the period: the smallest delay is 1.
 *   A start of a running timer sets it anew.
 * - A stop is co_htimer_stop: it answers CO_OK whether the timer was running or not: -1, "the library does not say".
 * - The lock: interrupts off with the state given back as the key, as co_cfg.h's co_lock_fn asks.
 * - Time: the library counts its own ticks from 0 (32 bits, compared by a signed difference). init sets the count to the test's,
 *   so that the wrap is reached: a device gets there after 2^32 ticks.
 * - max_delay is the test's for a periodic tick (4096), as ThreadX's; the library's is 2^31 - 1 (CO_MAX_DELAY_MS).
 * - The library is built as it ships: its statistics and its lock hooks on (co_cfg.h). */
#include <string.h>
#include "timer.h"
#include "co_htimer.h"

static uintptr_t lk(void *ctx) { (void)ctx; return timer_irq_disable(); }
static void ulk(void *ctx, uintptr_t key) { (void)ctx; timer_irq_restore((unsigned)key); }
static const co_lock_ops_t ops = { .lock = lk, .unlock = ulk };
static co_htimer_mgr_t mgr;
static co_htimer_t t[TIMER_N];

static void cb(co_htimer_t *timer, void *ctx) { (void)timer; timer_fired((unsigned)(uintptr_t)ctx); }
static void ch_init(void)
{
    co_htimer_mgr_init(&mgr, &ops);
    mgr.tick = (uint32_t)vt_now();
    for (unsigned i = 0; i < TIMER_N; i++)
        co_htimer_init(&t[i], cb, (void *)(uintptr_t)i, 1, CO_TIMER_ONESHOT);
}
static int ch_start(unsigned id, uint32_t delay) { return co_htimer_start(&mgr, &t[id], delay) == CO_OK ? 0 : 1; }
static int ch_stop(unsigned id) { co_htimer_stop(&mgr, &t[id]); return -1; }
static void ch_tick(void) { co_htimer_tick_isr(&mgr); }

const timer_adapter adapter_coro_htimer = {
    .name = "embedded-coro, hard timers (C)", .init = ch_init, .start = ch_start, .stop = ch_stop, .expire = ch_tick,
    .poll = 0, .width = 32, .max_delay = 4096, .periodic = 1, .min_delay = 1,
    /* documented: no bound on lateness, nothing on order, a stop answers nothing (claims.tsv) */
    .late = 0, .late_doc = 0, .early = 0, .order_doc = ORDER_NONE, .stop_doc = 0,
};
