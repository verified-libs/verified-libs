/* The reference of the software-timers kind (lab/plans/2026-11-28-timers-kind.md,
 * section 6): a singly linked list of the pending alarms sorted by due time,
 * a 32-bit time compared modularly, the expiry in the timer interrupt. It is
 * ours, not a library, and plays the part the pools reference plays: the
 * baseline of every image, and the control of the concurrency check (no lock:
 * it must be caught when an interrupt runs the expiry inside a start or a stop).
 *
 * Built with
 *   (nothing)          adapter_ref: no lock
 *   TIMER_PRIMASK=1    adapter_ref_primask: interrupts off around start and stop
 *                      (ours: must pass)
 *   TIMER_BROKEN=1     the due test is not modular (now >= due): caught at a wrap (C5)
 *   TIMER_BROKEN=2     an alarm fires one tick early: caught by C2
 *   TIMER_BROKEN=3     a stop of the first alarm only marks it, the expiry still
 *                      fires it: caught by C4
 *   TIMER_BROKEN=4     the time is not read again after the compare is set, so a
 *                      compare written in the past is missed: caught by C2a
 *   TIMER_BROKEN=5     as TIMER_PRIMASK, but interrupts are on again one store
 *                      before the start's list is whole (as broken_isr.c of the
 *                      pools concurrency series): caught by the concurrency check
 *
 * The time: due = now + delay (mod 2^32). An alarm is due when
 * (int32_t)(now - due) >= 0; the list is ordered by (int32_t)(due - now), so an
 * alarm already due and not yet fired is first. Delays are below 2^30. */
#include <stddef.h>
#include "timer.h"

#ifndef TIMER_BROKEN
#define TIMER_BROKEN 0
#endif
#ifndef TIMER_PRIMASK
#define TIMER_PRIMASK 0
#endif
#if TIMER_PRIMASK || TIMER_BROKEN == 5
#define LOCK() unsigned s_ = timer_irq_disable()
#define UNLOCK() timer_irq_restore(s_)
#else
#define LOCK() do {} while (0)
#define UNLOCK() do {} while (0)
#endif

#if TIMER_PRIMASK
#define REF_ADAPTER adapter_ref_primask
#define REF_NAME "reference, interrupts off (ours)"
#elif TIMER_BROKEN == 1
#define REF_ADAPTER adapter_broken_modular
#define REF_NAME "broken: due test not modular"
#elif TIMER_BROKEN == 2
#define REF_ADAPTER adapter_broken_early
#define REF_NAME "broken: fires one tick early"
#elif TIMER_BROKEN == 3
#define REF_ADAPTER adapter_broken_stop
#define REF_NAME "broken: stop of the first alarm only marks it"
#elif TIMER_BROKEN == 4
#define REF_ADAPTER adapter_broken_past
#define REF_NAME "broken: a compare in the past is missed"
#elif TIMER_BROKEN == 5
#define REF_ADAPTER adapter_broken_unmask
#define REF_NAME "broken: interrupts on one store early"
#else
#define REF_ADAPTER adapter_ref
#define REF_NAME "reference, no lock (ours)"
#endif

struct node { struct node *next; uint32_t due; volatile uint8_t pending; };
static struct node nodes[TIMER_N];
static struct node *volatile head;

static int is_due(uint32_t due, uint32_t now)
{
#if TIMER_BROKEN == 1
    return now >= due;
#elif TIMER_BROKEN == 2
    return (int32_t)(now + 1u - due) >= 0;
#else
    return (int32_t)(now - due) >= 0;
#endif
}

static int before(uint32_t a, uint32_t b, uint32_t now)
{
#if TIMER_BROKEN == 1
    (void)now;
    return a < b;
#else
    return (int32_t)(a - now) < (int32_t)(b - now);
#endif
}

static void unlink_node(struct node *n)
{
    for (struct node *volatile *pp = &head; *pp; pp = &(*pp)->next)
        if (*pp == n) { *pp = n->next; return; }
}

/* The compare for the first alarm. Then the time is read again: if that alarm
 * is due already (the compare was written at or behind the count, and an
 * equality comparator would not come), the interrupt is made pending. */
static void arm(void)
{
    struct node *h = head;
    if (!h) return;
    vt_set_alarm(h->due);
#if TIMER_BROKEN != 4
    if (is_due(h->due, (uint32_t)vt_now())) vt_pend();
#endif
}

static void ref_init(void)
{
    for (unsigned i = 0; i < TIMER_N; i++) { nodes[i].next = NULL; nodes[i].pending = 0; }
    head = NULL;
}

static int ref_start(unsigned id, uint32_t delay)
{
    struct node *n = &nodes[id];
    LOCK();
#if TIMER_BROKEN == 3
    unlink_node(n);   /* its stop may have left the node linked: never linked twice */
#else
    if (n->pending) unlink_node(n);
#endif
    uint32_t now = (uint32_t)vt_now();
    n->due = now + delay;
    n->pending = 1;
    struct node *volatile *pp = &head;
    while (*pp && !before(n->due, (*pp)->due, now)) pp = &(*pp)->next;   /* after the alarms due at the same time */
    n->next = *pp;
#if TIMER_BROKEN == 5
    UNLOCK();
    *pp = n;
    if (head == n) arm();
#else
    *pp = n;
    if (head == n) arm();
    UNLOCK();
#endif
    return 0;
}

static int ref_stop(unsigned id)
{
    struct node *n = &nodes[id];
    LOCK();
    if (!n->pending) { UNLOCK(); return 0; }
#if TIMER_BROKEN == 3
    if (n == head) { n->pending = 0; UNLOCK(); return 1; }
#endif
    int was_first = head == n;
    unlink_node(n);
    n->pending = 0;
    if (was_first) arm();
    UNLOCK();
    return 1;
}

/* The timer interrupt: every due alarm fires, in order; then the compare for the
 * next, and the time read again (arm), in a loop while the next is due already. */
static void ref_expire(void)
{
    for (;;) {
        uint32_t now = (uint32_t)vt_now();
        while (head && is_due(head->due, now)) {
            struct node *n = head;
            head = n->next;
            n->pending = 0;
            timer_fired((unsigned)(n - nodes));
        }
        if (!head) return;
        vt_set_alarm(head->due);
#if TIMER_BROKEN == 4
        return;
#else
        if (!is_due(head->due, (uint32_t)vt_now())) return;
#endif
    }
}

const timer_adapter REF_ADAPTER = {
    .name = REF_NAME, .init = ref_init, .start = ref_start, .stop = ref_stop, .expire = ref_expire, .poll = 0,
    .width = 32, .max_delay = 1u << 30,
    /* documented: ours: every point judged, in time and in order */
    .late = 0, .late_doc = 1, .early = 0, .order_doc = ORDER_DUE, .stop_doc = 1,
};
