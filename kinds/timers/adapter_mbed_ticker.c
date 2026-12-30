/* Mbed CE's ticker event queue (mbed-ce/mbed-os: hal/source/mbed_ticker_api.c, hal/include/hal/ticker_api.h), pinned in
 * libs.lock at 016ad04c (2026-12-26): the queue behind Timeout, Ticker and TimerEvent. Its documented use: a ticker is an
 * interface to one hardware timer (ticker_interface_t) and a queue; ticker_insert_event_us puts an event at an absolute
 * time of 64 bits in microseconds, ticker_remove_event takes it out, and ticker_irq_handler, called by the timer's
 * interrupt, runs the due events' handler.
 * - The interface is this file's, written to the header's words and the driver's rules (hal/us_ticker_api.h):
 *     read: the test's count, one tick a microsecond (get_info: 1 MHz); the count is `width` bits wide;
 *     set_interrupt: the compare, after a pending interrupt is cleared ("this function shall clear the pending interrupt
 *       before reenabling and setting it to prevent a spurious execution of the interrupt");
 *     fire_interrupt: the interrupt made pending; clear, disable, init and free: the compare off, a pending one cleared.
 *   The queue asks for its interrupt at 7/16 of the count's range when no event is nearer: that is how it keeps its 64-bit
 *   time over a narrower count.
 * - A start does what a user's Timeout does (drivers/source/Ticker.cpp, TickerBase::attach and setup): in a critical
 *   section, remove, then insert at now + delay. A stop is its detach: remove, which answers nothing: -1, "the library
 *   does not say".
 * - The critical section is the library's own (platform/source/mbed_critical.c); the functions its port must supply
 *   (hal/critical_section_api.h) are here: interrupts off with the state stored on the first call, restored on the last.
 * - The library is built as it ships: custom tickers on (targets/targets.json5, "custom-tickers", its default). The host
 *   build keeps its assertions (a failed one aborts); a board's is built with NDEBUG, without them, as Mbed's own Release
 *   profile does (tools/cmake/profiles/release.cmake:85). On a Cortex-M0+ it shifts instead of multiplying, as Mbed's build
 *   makes it (shims/mbed/device.h); the host tests run both ways. At 1 MHz the ticks' ratio to microseconds is 1/1, so that
 *   core takes the shift: its costs say nothing of the slow multiplication, which stays for other ratios.
 * - VL_NARROW (the host tests only): two more configurations, the same code on a count of 16 and of 24 bits. max_delay
 *   of the first is 2^27: the test takes at most 10,000 interrupts in one step of time, and the queue wants one every
 *   28,672 ticks there. */
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>
#include "timer.h"
#include "hal/critical_section_api.h"
#include "hal/ticker_api.h"
#include "platform/mbed_critical.h"
#ifndef NDEBUG
#include "platform/mbed_assert.h"
#endif

static bool cs_saved;
static unsigned cs_was;
void hal_critical_section_enter(void)
{
    unsigned was = timer_irq_disable();
    if (cs_saved) return;
    cs_was = was;
    cs_saved = true;
}
void hal_critical_section_exit(void) { cs_saved = false; timer_irq_restore(cs_was); }
bool hal_in_critical_section(void) { return cs_saved; }
#ifndef NDEBUG
void mbed_assert_internal(const char *expr, const char *file, int line) { (void)expr; (void)file; (void)line; abort(); }
#endif

static ticker_info_t info = { 1000000, 32 };
static uint32_t if_read(void) { return (uint32_t)vt_now(); }
static void if_set(timestamp_t t) { vt_cancel(); vt_set_alarm(t); }
static const ticker_info_t *if_info(void) { return &info; }
static const ticker_interface_t iface = {
    .init = vt_cancel, .read = if_read, .disable_interrupt = vt_cancel, .clear_interrupt = vt_cancel,
    .set_interrupt = if_set, .fire_interrupt = vt_pend, .free = vt_cancel, .get_info = if_info,
    .runs_in_deep_sleep = false,
};
static ticker_event_queue_t queue;
static const ticker_data_t ticker = { &iface, &queue };
static ticker_event_t events[TIMER_N];

static void on_event(uint32_t id) { timer_fired(id); }
static void mb_init_bits(uint32_t bits)
{
    info.bits = bits;
    cs_saved = false;
    memset(&queue, 0, sizeof queue);
    memset(events, 0, sizeof events);
    ticker_set_handler(&ticker, on_event);
}
static void mb_init(void) { mb_init_bits(32); }
static int mb_start(unsigned id, uint32_t delay)
{
    core_util_critical_section_enter();
    ticker_remove_event(&ticker, &events[id]);
    ticker_insert_event_us(&ticker, &events[id], ticker_read_us(&ticker) + delay, id);
    core_util_critical_section_exit();
    return 0;
}
static int mb_stop(unsigned id) { ticker_remove_event(&ticker, &events[id]); return -1; }
static void mb_expire(void) { ticker_irq_handler(&ticker); }

const timer_adapter adapter_mbed_ticker = {
    .name = "Mbed CE ticker queue (C)", .init = mb_init, .start = mb_start, .stop = mb_stop, .expire = mb_expire,
    .poll = 0, .width = 32, .max_delay = UINT32_MAX,
    /* documented: no bound on lateness, nothing on order, a removal answers nothing (claims.tsv) */
    .late = 0, .late_doc = 0, .early = 0, .order_doc = ORDER_NONE, .stop_doc = 0,
};
#ifdef VL_NARROW
static void mb_init16(void) { mb_init_bits(16); }
static void mb_init24(void) { mb_init_bits(24); }
const timer_adapter adapter_mbed_ticker_16 = {
    .name = "Mbed CE ticker queue, a count of 16 bits (C)", .init = mb_init16, .start = mb_start, .stop = mb_stop,
    .expire = mb_expire, .poll = 0, .width = 16, .max_delay = 1u << 27,
};
const timer_adapter adapter_mbed_ticker_24 = {
    .name = "Mbed CE ticker queue, a count of 24 bits (C)", .init = mb_init24, .start = mb_start, .stop = mb_stop,
    .expire = mb_expire, .poll = 0, .width = 24, .max_delay = UINT32_MAX,
};
#endif
