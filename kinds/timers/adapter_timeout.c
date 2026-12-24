/* timeout.c (wahern/timeout: timeout.c, timeout.h, timeout-bitops.c), pinned in libs.lock at 671d204 (2016-05-12,
 * TIMEOUT_VERSION 0x20160226). Its documented use (timeout.h): a struct timeouts wheel, timeout_init and
 * timeouts_add for each timeout, timeouts_update(T, now) to move the wheel's time, and timeouts_get until it returns
 * NULL for the expired ones; timeouts_del removes one. So the expiry runs in poll, not in an interrupt.
 * - The time is the test's: timeout_t is 64 bits, so the kind tests no wrap at this width.
 * - A relative timeout counts from the wheel's last timeouts_update (its curtime), not from now; each timeout is
 *   added as absolute (TIMEOUT_ABS: now + delay), so that its due time is the test's.
 * - The wheel is a static struct timeouts of this file, set up by the file's own timeouts_init (no heap:
 *   timeouts_open would malloc it). timeout.c is compiled here, unchanged (#include), for that static function.
 * - With the default WHEEL_BIT 6 and WHEEL_NUM 4 the largest timeout is TIMEOUT_MAX = 2^24 - 1 ticks: max_delay.
 * - timeouts_del returns nothing: stop is -1, "the library does not say".
 * - The boards' C library (newlib 4.6.0 of the toolchain image) leaves out the 64-bit format macros, which
 *   timeout.h uses for TIMEOUT_PRIu/x/X and timeouts_check (a debug printer this adapter does not call) needs to
 *   compile. They are defined here only where missing; uint64_t is unsigned long long on every board. */
#include <stdint.h>
#include <string.h>
#include <inttypes.h>
#ifndef PRIu64
#define PRIu64 "llu"
#endif
#ifndef PRIx64
#define PRIx64 "llx"
#endif
#ifndef PRIX64
#define PRIX64 "llX"
#endif
#include "timer.h"
#include "timeout.c"

static struct timeouts wheel;
static struct timeout t[TIMER_N];

static void to_init(void)
{
    timeouts_init(&wheel, 0);
    memset(t, 0, sizeof t);
    for (unsigned i = 0; i < TIMER_N; i++) timeout_init(&t[i], TIMEOUT_ABS);
}
static int to_start(unsigned id, uint32_t delay)
{
    timeouts_add(&wheel, &t[id], (timeout_t)vt_now() + delay);
    return 0;
}
static int to_stop(unsigned id) { timeouts_del(&wheel, &t[id]); return -1; }
static void to_poll(void)
{
    struct timeout *to;
    timeouts_update(&wheel, (timeout_t)vt_now());
    while ((to = timeouts_get(&wheel))) timer_fired((unsigned)(to - t));
}

const timer_adapter adapter_timeout = {
    .name = "timeout.c, timing wheel (C)", .init = to_init, .start = to_start, .stop = to_stop, .expire = 0,
    .poll = to_poll, .width = 64, .max_delay = (uint32_t)TIMEOUT_MAX,
    /* documented: no bound on lateness, nothing on order or interrupts (claims.tsv) */
    .late = 0, .late_doc = 0, .early = 0, .order_doc = ORDER_NONE, .stop_doc = 0,
};
