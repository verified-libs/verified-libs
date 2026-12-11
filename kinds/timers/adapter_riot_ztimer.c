/* RIOT's ztimer core (sys/ztimer/core.c), pinned in libs.lock (2026.10), on
 * one ztimer clock of ours. What ztimer documents (sys/include/ztimer.h):
 * - "the callback will be called in interrupt context" (line 48): the clock's
 *   interrupt calls ztimer_handler(clock), here expire;
 * - ztimer_set(clock, timer, val): val is "relative ticks from now";
 * - ztimer_remove: "true: The timer was removed (and thus its callback neither
 *   was nor will be called by ztimer)", "false: The timer fired previously or
 *   is not set on the clock at all": stop is that answer.
 * - The clock is ztimer_ops_t (set, now, cancel), the methods a backend
 *   supplies. Here that backend is ours, on the test's time source (timer.h),
 *   in place of RIOT's hardware backends (periph_timer.c, periph_rtt.c), which
 *   are left out of the first series (the plan, section 9). Its set(val) is
 *   "fire at now() + val" (ztimer.h, ztimer_ops_t), and cancel "Cancel[s] any
 *   set target". Without MODULE_ZTIMER_EXTEND, ztimer_handler fires the first
 *   timer without reading the time (core.c, ztimer_handler): the backend must
 *   call it only when the target set last is reached. Ours, as a backend must:
 *   every set replaces the earlier target and clears an interrupt it left
 *   pending (vt_cancel), writes the new compare, and makes the interrupt
 *   pending when val is 0 or the time has passed it already; cancel clears
 *   both.
 * - 32 bits: no MODULE_ZTIMER_EXTEND (a narrower counter would need it).
 * - RIOT's irq API (core/lib/include/irq.h) is our port: irq_disable and
 *   irq_restore are the test's interrupts off; irq_is_in says whether the
 *   handler runs. */
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include "timer.h"
#include "irq.h"
#include "ztimer.h"

static ztimer_clock_t clk;
static ztimer_t t[TIMER_N];
static volatile int in_handler;

unsigned irq_disable(void) { return timer_irq_disable(); }
void irq_restore(unsigned state) { timer_irq_restore(state); }
bool irq_is_in(void) { return in_handler; }
/* Two of RIOT's kernel, which core.c names: a failed assertion of ztimer stops the program (RIOT's assert
 * panics too), and thread_yield_higher, which ztimer_handler calls only outside an interrupt (core.c 499-500):
 * here never, so it stops the program if reached, as the pools kind's kernel stubs do. */
__attribute__((noreturn)) void _assert_panic(void) { abort(); }
void thread_yield_higher(void) { abort(); }

static void be_set(ztimer_clock_t *c, uint32_t val)
{
    (void)c;
    vt_cancel();
    uint32_t s = (uint32_t)vt_now();
    vt_set_alarm((uint32_t)(s + val));
    if (val == 0 || (uint32_t)((uint32_t)vt_now() - s) >= val) vt_pend();
}
static uint32_t be_now(ztimer_clock_t *c) { (void)c; return (uint32_t)vt_now(); }
static void be_cancel(ztimer_clock_t *c) { (void)c; vt_cancel(); }
static const ztimer_ops_t ops = { .set = be_set, .now = be_now, .cancel = be_cancel };

static void cb(void *arg) { timer_fired((unsigned)(uintptr_t)arg); }

static void rz_init(void)
{
    memset(&clk, 0, sizeof clk);
    clk.ops = &ops;
    memset(t, 0, sizeof t);
    for (unsigned i = 0; i < TIMER_N; i++) { t[i].callback = cb; t[i].arg = (void *)(uintptr_t)i; }
}
static int rz_start(unsigned id, uint32_t delay) { ztimer_set(&clk, &t[id], delay); return 0; }
static int rz_stop(unsigned id) { return ztimer_remove(&clk, &t[id]) ? 1 : 0; }
static void rz_expire(void) { in_handler = 1; ztimer_handler(&clk); in_handler = 0; }

const timer_adapter adapter_riot_ztimer = {
    .name = "RIOT ztimer (C)", .init = rz_init, .start = rz_start, .stop = rz_stop, .expire = rz_expire, .poll = 0,
    .width = 32, .max_delay = 0x7FFFFFFFu,
    /* documented: "expect +-1 clock tick systemic inaccuracy" (ztimer.h): one tick early or late; ztimer_remove's
     * answer; nothing on order (claims.tsv) */
    .late = 1, .late_doc = 1, .early = 1, .order_doc = ORDER_NONE, .stop_doc = 1,
};
