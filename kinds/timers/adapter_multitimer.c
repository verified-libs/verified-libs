/* MultiTimer (0x1abin/MultiTimer, MultiTimer.c and MultiTimer.h), pinned in
 * libs.lock. Its documented use (MultiTimer.h): a 64-bit tick function
 * installed with multiTimerInstall, multiTimerStart(timer, timing, callback,
 * userData) with timing the ticks from now, multiTimerStop, and
 * multiTimerYield, which "Check[s] the timer expried and call[s] callback",
 * from the main loop (README.md). So the expiry runs in poll, not in an
 * interrupt.
 * - The tick function is the test's time source (64 bits: a 64-bit count does
 *   not wrap in a device's life, so the kind tests no wrap at this width).
 * - multiTimerStop returns 0 whether or not the timer was pending: stop is -1,
 *   "the library does not say".
 * - The library's list head is a static of its file. Its file is compiled here,
 *   unchanged (#include of MultiTimer.c), so that init can empty the list: a
 *   test that corrupted it (the concurrency check) cannot hang the next. */
#include <stdint.h>
#include <string.h>
#include "timer.h"
#include "MultiTimer.c"

static MultiTimer t[TIMER_N];

static uint64_t ticks(void) { return vt_now(); }
static void cb(MultiTimer *tm, void *user) { (void)tm; timer_fired((unsigned)(uintptr_t)user); }

static void mt_init(void)
{
    timerList = NULL;
    memset(t, 0, sizeof t);
    multiTimerInstall(ticks);
}
static int mt_start(unsigned id, uint32_t delay) { return multiTimerStart(&t[id], delay, cb, (void *)(uintptr_t)id); }
static int mt_stop(unsigned id) { multiTimerStop(&t[id]); return -1; }
static void mt_poll(void) { multiTimerYield(); }

const timer_adapter adapter_multitimer = {
    .name = "MultiTimer (C)", .init = mt_init, .start = mt_start, .stop = mt_stop, .expire = 0, .poll = mt_poll,
    .width = 64, .max_delay = 0xFFFFFFFFu,
    /* documented: no bound on lateness, nothing on order (claims.tsv) */
    .late = 0, .late_doc = 0, .early = 0, .order_doc = ORDER_NONE, .stop_doc = 0,
};
