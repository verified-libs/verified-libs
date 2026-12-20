/* lwIP's timeouts (src/core/timeouts.c), pinned in libs.lock, as lwIP
 * documents them without an OS (NO_SYS 1): sys_timeout(msecs, handler, arg),
 * sys_untimeout(handler, arg), which removes "the first matching entry", and
 * sys_check_timeouts(), which "Must be called periodically from your main
 * loop" (timeouts.c). So the expiry runs in poll. The time is sys_now(), 32-bit
 * milliseconds, here the test's ticks (our port, shims/lwip/sys_arch.c); the
 * library compares modularly (TIME_LESS_THAN). The largest delay lwIP takes is
 * LWIP_UINT32_MAX / 4 (its assertion in sys_timeout).
 * - The handler's arg is the id, so that each alarm has its own entry.
 * - sys_untimeout returns nothing: stop is -1.
 * - The list head is a static of timeouts.c. The file is compiled here,
 *   unchanged (#include of core/timeouts.c), so that init can empty the list
 *   and set memp up again: a test that corrupted them (the concurrency check)
 *   cannot hang the next. */
#include <stdint.h>
#include "timer.h"
#include "lwip/memp.h"
#include "core/timeouts.c"

static void handler(void *arg) { timer_fired((unsigned)(uintptr_t)arg); }

static void lw_init(void)
{
    next_timeout = NULL;
    memp_init();
}
static int lw_start(unsigned id, uint32_t delay) { sys_timeout(delay, handler, (void *)(uintptr_t)id); return 0; }
static int lw_stop(unsigned id) { sys_untimeout(handler, (void *)(uintptr_t)id); return -1; }
static void lw_poll(void) { sys_check_timeouts(); }

const timer_adapter adapter_lwip = {
    .name = "lwIP timeouts, NO_SYS (C)", .init = lw_init, .start = lw_start, .stop = lw_stop, .expire = 0, .poll = lw_poll,
    .width = 32, .max_delay = 0xFFFFFFFFu / 4,
    /* documented: no bound on lateness, nothing on order (claims.tsv) */
    .late = 0, .late_doc = 0, .early = 0, .order_doc = ORDER_NONE, .stop_doc = 0,
};
