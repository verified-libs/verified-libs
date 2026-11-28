/* The interface of the software-timers kind (lab/plans/2026-11-28-timers-kind.md,
 * section 2): one library's one-shot timers, bound to the test's controlled
 * time source. An adapter owns TIMER_N timer objects, named by id 0..TIMER_N-1.
 *
 * The time source is the test's, the same on the host and on every board: no
 * hardware timer is used for time.
 *   vt_now()          the test's count, masked to the adapter's width
 *   vt_set_alarm(t)   the compare: the timer interrupt comes when the count
 *                     next reaches t (masked); a compare at or behind the count
 *                     comes only when the count has come round again (an
 *                     equality comparator; plan, decision T5)
 *   vt_pend()         the timer interrupt is made pending now (as setting it
 *                     pending in the NVIC), for a library that finds a due
 *                     alarm outside the interrupt
 *   vt_cancel()       the compare is off and a pending timer interrupt is
 *                     cleared (as a driver disabling its compare and clearing
 *                     the interrupt's pending bit)
 * The timer interrupt is one line: taking it clears its pending bit, whether a
 * compare or vt_pend set it.
 * Callbacks: the adapter's callback calls timer_fired(id); the test records the
 * id, the time and the context.
 * Interrupts off: timer_irq_disable/timer_irq_restore, the test's flag on the
 * host and PRIMASK on a board (as pool.h's pool_irq_*). */
#ifndef VL_TIMER_H
#define VL_TIMER_H
#include <stdint.h>

#define TIMER_N 128u

typedef struct {
    const char *name;
    void (*init)(void);
    int (*start)(unsigned id, uint32_t delay);   /* 0 started; anything else: the library refused */
    int (*stop)(unsigned id);                    /* 1 it was pending and is removed, 0 it was not, -1 the library does not say */
    void (*expire)(void);                        /* the timer interrupt's handler, or 0 (the expiry runs in poll) */
    void (*poll)(void);                          /* the main loop's work, or 0 */
    unsigned width;                              /* bits of the time the library's hook takes: 16, 24, 32 or 64 */
    uint32_t late;                               /* C2a: ticks after its due time by which an alarm must have fired */
    uint32_t max_delay;                          /* the largest delay the test gives (the library's limit, or the test's) */
    int periodic;                                /* 1: the library takes a periodic tick (expire once per tick, no compare,
                                                    and the count moves only by ticks); 0: now and set alarm */
    uint32_t min_delay;                          /* the smallest delay the library takes (0 if any) */
    /* What the library documents about the contract's points (claims.tsv, with the sources). A point it documents
     * is judged against that; a point it says nothing about is observed and reported, never failed. 0 is "nothing
     * stated" for each. C1 and C4 are judged for every configuration. */
    uint32_t early;                              /* C2: ticks before its due time an alarm may fire, as documented */
    int late_doc;                                /* C2a: 1 the bound `late` is documented (judged), 0 no bound stated */
    int order_doc;                               /* C3: ORDER_* below */
    int stop_doc;                                /* stop's answer: 1 documented (judged), 0 not stated (observed) */
} timer_adapter;

/* C3, what the library documents about the order of expiries */
#define ORDER_NONE     0   /* nothing stated: observed */
#define ORDER_DUE      1   /* in the order of the due times: judged (our reference) */
#define ORDER_SAME_ACT 2   /* alarms due at the same time in the order they were started: judged; across due times
                              nothing stated: observed */

uint64_t vt_now(void);
void vt_set_alarm(uint64_t t);
void vt_pend(void);
void vt_cancel(void);
void timer_fired(unsigned id);
unsigned timer_irq_disable(void);
void timer_irq_restore(unsigned was);

#endif
