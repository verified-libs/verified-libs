/* Eclipse ThreadX's application timers (common/src/tx_timer_*.c), pinned in
 * libs.lock (v6.5.2.202603b_rel, b2868c3, the pools kind's pin), built alone,
 * as the pools kind builds its block pool:
 * - TX_TIMER_PROCESS_IN_ISR: expired timers are processed in the timer
 *   interrupt, not in ThreadX's timer thread (tx_timer.h; there are no
 *   threads here);
 * - TX_DISABLE_ERROR_CHECKING: the services are called without ThreadX's
 *   error-checking layer (txe_*), an option ThreadX documents;
 * - the port header is ours (ports/host/tx_port.h, the pools kind's host port
 *   with the test's interrupts off);
 * - the tick: ThreadX takes a periodic timer interrupt, whose handler is the
 *   port's _tx_timer_interrupt. On the host it is the release's own C one of
 *   its Linux port (ports/linux/gnu/src/tx_timer_interrupt.c), compiled here
 *   with its Linux mutex and debug log as nothing (no threads, one context at a
 *   time). The test calls it once per tick (periodic).
 * - ThreadX's timer takes no delay of 0 (initial ticks 0 is TX_TICK_ERROR):
 *   the smallest delay is 1 (min_delay). The test gives delays up to 4096
 *   ticks (the test's limit for a periodic tick, not ThreadX's).
 * What it documents: application timers' expiration functions run from the
 * timer interrupt with TX_TIMER_PROCESS_IN_ISR (tx_timer.h); tx_timer_activate
 * and tx_timer_deactivate are "Allowed From: Initialization, threads, timers,
 * and ISRs", tx_timer_change "Threads, timers, and ISRs" (eclipse-threadx
 * rtos-docs, rtos-docs/threadx/chapter4.md). stop: deactivate says nothing
 * about whether the timer was active: -1.
 * The files are compiled here, unchanged (#include), so that init can put
 * their state back (_tx_timer_initialize) for the next trial. */
#include <stdlib.h>
#include <string.h>
#include "timer.h"

#include "tx_api.h"

/* what the Linux port's tick handler calls of its port, as nothing here */
#define _tx_linux_debug_entry_insert(a, b, c) do {} while (0)
#define tx_linux_mutex_lock(m) do {} while (0)
#define tx_linux_mutex_unlock(m) do {} while (0)

#include "common/src/tx_timer_initialize.c"
#include "common/src/tx_timer_create.c"
#include "common/src/tx_timer_activate.c"
#include "common/src/tx_timer_deactivate.c"
#include "common/src/tx_timer_change.c"
#include "common/src/tx_timer_system_activate.c"
#include "common/src/tx_timer_system_deactivate.c"
#include "common/src/tx_timer_expiration_process.c"
#include "ports/linux/gnu/src/tx_timer_interrupt.c"

/* ---- what the timers need of the rest of ThreadX (no threads: as tx_kernel_stubs.c of the pools kind) ---- */
volatile ULONG _tx_thread_system_state;
TX_THREAD *_tx_thread_current_ptr;
volatile UINT _tx_thread_preempt_disable;
VOID _tx_thread_time_slice(VOID) { abort(); }   /* no thread has a time slice */

/* ---- the adapter ---- */
static TX_TIMER t[TIMER_N];

static VOID expired(ULONG id) { timer_fired((unsigned)id); }

static void tx_init(void)
{
    memset(t, 0, sizeof t);
    _tx_timer_initialize();
    for (unsigned i = 0; i < TIMER_N; i++)
        _tx_timer_create(&t[i], "vl", expired, i, 1, 0, TX_NO_ACTIVATE);
}
static int tx_start(unsigned id, uint32_t delay)
{
    _tx_timer_deactivate(&t[id]);
    if (_tx_timer_change(&t[id], delay, 0) != TX_SUCCESS) return -1;
    return _tx_timer_activate(&t[id]) == TX_SUCCESS ? 0 : -1;
}
static int tx_stop(unsigned id) { _tx_timer_deactivate(&t[id]); return -1; }
static void tx_expire(void) { _tx_timer_interrupt(); }

const timer_adapter adapter_threadx = {
    .name = "ThreadX timers, TX_TIMER_PROCESS_IN_ISR (C)", .init = tx_init, .start = tx_start, .stop = tx_stop, .expire = tx_expire, .poll = 0,
    .width = 32, .max_delay = 4096, .periodic = 1, .min_delay = 1,
    /* documented: up to one tick early; timers that expire at the same time in the order they were activated;
     * no bound on lateness (claims.tsv) */
    .late = 0, .late_doc = 0, .early = 1, .order_doc = ORDER_SAME_ACT, .stop_doc = 0,
};
