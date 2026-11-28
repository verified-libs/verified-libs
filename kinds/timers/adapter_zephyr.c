/* Zephyr's k_timer (kernel/timer.c) on its timeout queue (kernel/timeout.c),
 * pinned in libs.lock (v4.5.0, 41d10b5, the pools kind's pin), built alone:
 * - the configuration a Zephyr build would generate is ours
 *   (shims/zephyr/vl_autoconf.h, kernel/Kconfig's defaults where the code
 *   reads an option); the backend of the timeout queue is the build's
 *   CONFIG_TIMEOUT_BACKEND_DLIST (Kconfig's default) or _MINHEAP
 *   ("[EXPERIMENTAL]" in kernel/Kconfig; the min-heap with Kconfig's
 *   default TIMEOUT_HEAP_MAX_ENTRIES 128), one object each; each object's
 *   names but its adapter are made local (Makefile: -fvisibility=hidden,
 *   objcopy --localize-hidden), so both can be linked into one test;
 * - the generated headers are made by Zephyr's own scripts (zgen.sh);
 * - on the host the architecture is POSIX's headers, whose interrupt lock
 *   (posix_irq_lock/unlock) is ours: the test's interrupts off;
 * - the system clock driver (drivers/timer/system_timer.h) is ours, on the
 *   test's time source, in place of Zephyr's hardware drivers: a 32-bit
 *   counter of ticks; sys_clock_elapsed is the ticks since the last
 *   announcement; sys_clock_set_timeout(ticks) asks for the interrupt when
 *   the count reaches now + ticks (0: at once), replacing an earlier request;
 *   the interrupt announces the ticks elapsed (sys_clock_announce_locked).
 *   The driver contract allows spurious announcements ("it's legal to
 *   announce every tick").
 * - No thread exists: a k_timer's wait queue is always empty, so
 *   z_unpend1_no_timeout gives no thread; the other scheduler names, reached
 *   only with a thread, stop the program if reached.
 * What it documents: "A timer's expiry function is executed by the system
 * clock interrupt handler" (kernel.h, k_timer_expiry_t); k_timer_stop is
 * @isr_ok, k_timer_start is not. stop's answer: the stop function, which "is
 * invoked if the timer is stopped while running" (k_timer_init), says whether
 * it was pending.
 * The two files are compiled here, unchanged (#include), so that init can put
 * their state back for the next trial. */
#include <stdlib.h>
#include <string.h>
#include "timer.h"

#include "kernel/timeout.c"
#include "kernel/timer.c"

/* ---- our port: the interrupt lock and the system clock driver ---- */
unsigned int posix_irq_lock(void) { return timer_irq_disable(); }
void posix_irq_unlock(unsigned int key) { timer_irq_restore(key); }

static uint32_t last;   /* the count of the last announcement */

uint32_t sys_clock_elapsed(void) { return (uint32_t)vt_now() - last; }

void sys_clock_set_timeout(uint32_t ticks, bool idle)
{
    (void)idle;
    vt_cancel();
    uint32_t now = (uint32_t)vt_now();
    if (ticks == 0) { vt_pend(); return; }
    vt_set_alarm((uint32_t)(now + ticks));
    if ((uint32_t)((uint32_t)vt_now() - now) >= ticks) vt_pend();
}

/* ---- the scheduler, without threads ---- */
struct k_thread *z_unpend1_no_timeout(_wait_q_t *wait_q) { (void)wait_q; return NULL; }
int z_pend_curr(struct k_spinlock *lock, k_spinlock_key_t key, _wait_q_t *wait_q, k_timeout_t timeout)
{
    (void)lock; (void)key; (void)wait_q; (void)timeout;
    abort();
}
void z_reschedule(struct k_spinlock *lock, k_spinlock_key_t key) { (void)lock; (void)key; abort(); }
void z_ready_thread(struct k_thread *thread) { (void)thread; abort(); }
void z_sched_ready_locked(struct k_thread *thread) { (void)thread; abort(); }
/* the kernel's fatal error (k_panic: the min-heap's overflow, "always a configuration error", minheap.h) stops
 * the program, as Zephyr's default fatal handler halts the system */
void z_fatal_error(unsigned int reason, const struct arch_esf *esf) { (void)reason; (void)esf; abort(); }

/* ---- the adapter ---- */
static struct k_timer t[TIMER_N];
/* the stop function's calls per timer: a stop's answer is whether its own call made one (a count, not a flag,
 * so that a stop in the interrupt inside main's stop does not clear main's answer) */
static volatile unsigned stops[TIMER_N];

static void expired(struct k_timer *tm) { timer_fired((unsigned)(tm - t)); }
static void stopped(struct k_timer *tm) { stops[tm - t]++; }

static void z_init(void)
{
    curr_tick = 0;
    announce_remaining = 0;
    announcing_cpu = -1;
    inflight_timeout = NULL;
#if defined(CONFIG_TIMEOUT_BACKEND_MINHEAP)
    timeout_heap_inst.size = 0;
#else
    sys_dlist_init(&timeout_list);
#endif
    last = (uint32_t)vt_now();
    memset((void *)stops, 0, sizeof stops);
    for (unsigned i = 0; i < TIMER_N; i++) k_timer_init(&t[i], expired, stopped);
}
static int z_start(unsigned id, uint32_t delay) { k_timer_start(&t[id], K_TICKS(delay), K_NO_WAIT); return 0; }
static int z_stop(unsigned id)
{
    unsigned before = stops[id];
    k_timer_stop(&t[id]);
    return stops[id] != before;
}
static void z_expire(void)
{
    k_spinlock_key_t key = sys_clock_lock();
    uint32_t now = (uint32_t)vt_now();
    uint32_t d = now - last;
    last = now;
    sys_clock_announce_locked(d, key);
}

/* C2a: a relative timeout of n ticks expires on the announcement of tick n + 1 when started between ticks
 * (timeout.c, z_add_timeout: "+ 1" unless the CPU is announcing), in its code; kernel.h states no bound on how late,
 * so C2a is observed. */
#if defined(CONFIG_TIMEOUT_BACKEND_MINHEAP)
#define ZSYM adapter_zephyr_minheap
#define ZNAME "Zephyr k_timer, timeout queue MINHEAP (C)"
#else
#define ZSYM adapter_zephyr
#define ZNAME "Zephyr k_timer, timeout queue DLIST (C)"
#endif
__attribute__((visibility("default"))) const timer_adapter ZSYM = {
    .name = ZNAME, .init = z_init, .start = z_start, .stop = z_stop, .expire = z_expire, .poll = 0,
    .width = 32, .max_delay = 1u << 30,
    /* documented: no bound on lateness, nothing on order; stop's answer through the stop function (claims.tsv) */
    .late = 0, .late_doc = 0, .early = 0, .order_doc = ORDER_NONE, .stop_doc = 1,
};
