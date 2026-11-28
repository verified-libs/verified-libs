/* The part of the timers kind's concurrency check that does not depend on the platform, shared by the host check
 * (contract.c: main's call under the x86 trap flag) and the board image (bench/main.c: main's call under a SysTick
 * one-shot at every cycle), so that both judge a trial with the same code: the time source the library sees, the
 * log of its callbacks, the case (the start state, main's and the interrupt's calls), the services after the
 * call, and the verdict. Moved from contract.c unchanged. The includer defines what is the platform's:
 * timer_irq_disable and timer_irq_restore, and the interrupt (fire). LOGN and EVN may be set smaller before
 * including (the boards' RAM). */
#ifndef VL_TRIAL_H
#define VL_TRIAL_H
#include <string.h>
#include "timer.h"

/* ---- the time source and interrupts off ---- */
static const timer_adapter *ad;
static volatile uint64_t vt_count, alarm_at;
static uint64_t vt_mask;
static unsigned vt_width;
static volatile int armed_cmp, vt_pending;
/* S1: the interrupt is the timer interrupt, raised as the hardware raises it. Main's call begins with the count
 * one tick before the first alarm's due time; at instruction k the count moves on by that tick (tick), and the
 * interrupt becomes pending only if the compare as it stands then is reached (or the library has made it pending).
 * It is taken at once, or, with interrupts off, when they are on again, and only if its pending bit is still
 * set: a driver that cleared it meanwhile (vt_cancel) means it does not come, as on a Cortex-M. A vt_pend of the
 * library inside main's call is taken after the call (or at the tick), not at once: the check places one interrupt
 * at every instruction, not two. */
static int s1_mode;
static volatile unsigned masked;
static volatile int in_isr, armed, pending, fired, masked_after_isr, masked_after_main;
static volatile long step, point;
static void fire(void);
static void tick(void);

/* the time source's events of the trial, for the dump (VL_DUMP); an event of the interrupt can overwrite one of
 * main's that it interrupted (the list is a reading aid, not part of the verdict) */
#ifndef EVN
#define EVN 256
#endif
static struct { char what; uint64_t count, v; long step; int masked; } ev[EVN];
static int nev;
static void note_ev(char what, uint64_t v)
{
    if (nev < EVN) { ev[nev].what = what; ev[nev].count = vt_count; ev[nev].v = v; ev[nev].step = step; ev[nev].masked = (int)masked; }
    nev++;
}

uint64_t vt_now(void) { return vt_count & vt_mask; }
/* One write of a compare register: the count read once, the new compare in place before it is armed, so that a
 * tick between two of these lines (an interrupt at every instruction) never meets a half-written compare. */
void vt_set_alarm(uint64_t t)
{
    uint64_t c = vt_count;
    uint64_t dist = (t - (c & vt_mask)) & vt_mask;
    if (dist == 0) {
        if (vt_width >= 64) { armed_cmp = 0; return; }
        dist = vt_mask + 1;
    }
    armed_cmp = 0;
    __asm__ volatile("" ::: "memory");
    alarm_at = c + dist;
    __asm__ volatile("" ::: "memory");
    armed_cmp = 1;
    note_ev('S', alarm_at);
}
void vt_pend(void) { vt_pending = 1; note_ev('P', 0); }
void vt_cancel(void) { armed_cmp = 0; vt_pending = 0; note_ev('C', 0); }
/* ---- the log of the callbacks ---- */
#ifndef LOGN
#define LOGN 4096
#endif
static struct { unsigned id; uint64_t t; int pass; } lg[LOGN];
static int nlog, pass_no;
void timer_fired(unsigned id)
{
    if (nlog < LOGN) { lg[nlog].id = id; lg[nlog].t = vt_count; lg[nlog].pass = pass_no; }
    nlog++;
}

/* ---- the case ---- */
enum op { OP_NONE, OP_EXPIRE, OP_START, OP_STOP };
static struct { enum op op; unsigned id; uint32_t delay; int rc; } mop, iop;
static uint64_t due[TIMER_N], due_hi[TIMER_N];   /* due: the earliest due time; due_hi: the latest */
static int started[TIMER_N], stopped[TIMER_N], answer[TIMER_N];

static int call(enum op op, unsigned id, uint32_t delay)
{
    if (op == OP_EXPIRE) {   /* the timer interrupt taken: its pending bit is cleared, whatever set it */
        vt_pending = 0;
        if (armed_cmp && vt_count >= alarm_at) armed_cmp = 0;
        ad->expire();
        return 0;
    }
    if (op == OP_START) return ad->start(id, delay);
    if (op == OP_STOP) return ad->stop(id);
    return 0;
}

static void tick(void)
{
    vt_count += 1;
    if (ad->periodic || (armed_cmp && vt_count >= alarm_at)) vt_pending = 1;   /* a periodic tick raises it every tick */
    note_ev('T', vt_pending);
}

static void service(void)
{
    pass_no++;
    int n = 0;
    while (ad->expire && (vt_pending || (armed_cmp && vt_count >= alarm_at)) && n++ < 1000) {
        vt_pending = 0;                       /* one line: taking it clears its pending bit */
        if (armed_cmp && vt_count >= alarm_at) armed_cmp = 0;
        ad->expire();
    }
    if (ad->poll) ad->poll();
    pass_no++;
}

/* After the trial: time passes with interrupts on, to target, the timer interrupt taken at the count at which its
 * compare is reached (as test_timers.c advance_to). */
static void advance_to(uint64_t target)
{
    if (ad->periodic) {   /* a periodic tick: the interrupt once per tick */
        while (vt_count < target) { vt_count++; vt_pending = 0; ad->expire(); }
        return;
    }
    for (int n = 0; ad->expire && n < 1000; n++) {
        if (vt_pending) { service(); continue; }
        if (armed_cmp && alarm_at <= target) { if (alarm_at > vt_count) vt_count = alarm_at; service(); continue; }
        break;
    }
    if (target > vt_count) vt_count = target;
}

enum fault { V_OK, V_TWICE, V_MISSING, V_EARLY, V_ORDER, V_AFTER_STOP, V_STOP_ANSWER, V_MASKED, V_CRASH, V_REFUSED, V_HANG, NF };
static const char *FAULT[] = { "ok", "an alarm fired twice", "an alarm never fired", "an alarm fired early",
                               "out of order", "fired although stop said removed", "stop said not pending, it never fired",
                               "interrupts left off", "a crash", "a start refused", "a call did not return (2 s)" };

/* t0, t1: the counts at which the library may have read the time for this start (S1: before or after the tick) */
static void note_start(unsigned id, uint32_t delay, int rc, uint64_t t0, uint64_t t1)
{
    if (rc == 0) { started[id] = 1; stopped[id] = 0; due[id] = t0 + delay; due_hi[id] = t1 + delay; }
}
/* two stops of one alarm (main's and the interrupt's): the alarm counts as removed if either said so */
static void note_stop(unsigned id, int ans)
{
    if (!started[id]) return;
    if (!ad->stop_doc) ans = -1;   /* not documented: judged as a stop that does not say (at most once) */
    if (!stopped[id]) { stopped[id] = 1; answer[id] = ans; }
    else if (ans > answer[id]) answer[id] = ans;
}

static enum fault verdict(void)
{
    if (masked_after_main || masked_after_isr) return V_MASKED;
    if (mop.op == OP_START && mop.rc) return V_REFUSED;
    if (iop.op == OP_START && fired && iop.rc) return V_REFUSED;
    if (nlog > LOGN) return V_TWICE;
    int count[TIMER_N] = { 0 };
    for (int i = 0; i < nlog; i++) {
        unsigned id = lg[i].id;
        if (id >= TIMER_N || !started[id]) return V_TWICE;
        if (++count[id] > 1) return V_TWICE;
        if (lg[i].t + ad->early < due[id]) return V_EARLY;   /* as early as documented, no earlier */
        if (ad->order_doc == ORDER_DUE && i && lg[i - 1].pass == lg[i].pass && due[lg[i - 1].id] > due_hi[id])
            return V_ORDER;
    }
    for (unsigned id = 0; id < TIMER_N; id++) {
        if (!started[id]) continue;
        if (!stopped[id]) { if (count[id] != 1) return V_MISSING; continue; }
        if (answer[id] == 1 && count[id]) return V_AFTER_STOP;
        if (answer[id] == 0 && count[id] != 1) return V_STOP_ANSWER;
    }
    return V_OK;
}


/* ---- a trial, without the platform's part (main's call with the interrupt) ---- */
/* The start state: N alarms pending, alarm i due at base + 10 (i + 1); for S1 the count one tick before the first is
 * due. Returns the count at which main's call begins. */
static uint64_t case_begin(uint64_t base, unsigned n, int s1)
{
    vt_count = base; armed_cmp = vt_pending = 0; masked = 0;
    memset(started, 0, sizeof started); memset(stopped, 0, sizeof stopped);
    ad->init();
    for (unsigned i = 0; i < n; i++) note_start(i, 10u * (i + 1), ad->start(i, 10u * (i + 1)), vt_count, vt_count);
    service();
    nlog = 0; pass_no = 0; nev = 0;
    if (s1) advance_to(base + 9);               /* one tick before the first alarm is due (tick); ticks on the way */
    return vt_count;
}
/* After main's call and the interrupt: the model of both calls (t_hi: the latest count main's call may have read),
 * the services, then the count past every due time. The verdict is verdict(). */
static void case_finish(uint64_t t_call, uint64_t t_hi)
{
    if (mop.op == OP_START) note_start(mop.id, mop.delay, mop.rc, t_call, t_hi);
    if (mop.op == OP_STOP) note_stop(mop.id, mop.rc);
    if (fired && iop.op == OP_START) note_start(iop.id, iop.delay, iop.rc, t_call, t_call);
    if (fired && iop.op == OP_STOP) note_stop(iop.id, iop.rc);
    service();
    uint64_t last = vt_count;
    for (unsigned id = 0; id < TIMER_N; id++) if (started[id] && due_hi[id] > last) last = due_hi[id];
    advance_to(last + ad->late + 1);
    service();
    advance_to(vt_count + 1);
    service();
}
/* main's call and the interrupt's of a case: where 0 first, 1 middle, 2 last; a new alarm's delay puts it there */
static void case_ops(unsigned n, int s1, enum op mo, unsigned where, enum op io, unsigned iwhere)
{
    unsigned pos[3] = { 0, n / 2, n - 1 };
    uint32_t dl[3] = { s1 ? ad->min_delay : 5u, 10u * (n / 2) + 5u, 10u * n + 5u };
    mop.op = mo; mop.id = mo == OP_START ? n : pos[where]; mop.delay = mo == OP_START ? dl[where] : 0;
    iop.op = io; iop.id = io == OP_START ? n + 1 : pos[iwhere]; iop.delay = io == OP_START ? dl[iwhere] : 0;
    if (io == OP_EXPIRE) iop.id = 0;
}

#endif
