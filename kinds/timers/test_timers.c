/* The scenario test of the software-timers kind on the host, in one context
 * (lab/plans/2026-11-28-timers-kind.md, sections 3 and 4): random sequences of
 * start, stop and advance for each configuration, judged against a model of
 * ours after every step.
 *
 * The time source (timer.h) is the test's 64-bit count. vt_now() gives it
 * masked to the configuration's width; the timer interrupt comes when the
 * count reaches the compare (an equality comparator: a compare at or behind
 * the count comes a whole wrap later, never at 64 bits) or when the library
 * made it pending (vt_pend). After every call the test "services": it takes
 * the interrupts due (the configuration's expire) and runs its main-loop work
 * (poll).
 *
 * With drift on, the count goes on by one at every read of the time, so time
 * passes inside a call and a compare can be written behind the count.
 *
 * Starts: the count begins at 0 and, for a width below 64 bits, just before
 * the top of that width (2^W - k), so every alarm of the first steps crosses
 * the wrap (C5). At 64 bits no wrap is tested: a 64-bit count does not wrap in
 * a device's life; it begins at 0 and at 2^40.
 *
 * The verdict, per alarm (an alarm is started only on an id the model holds as
 * idle; s and e are the count when its start began and ended, d its delay):
 *   C1  every alarm started and not stopped fires exactly once (one still
 *       pending LATE_NEVER ticks after its due time never fired);
 *   C2  never early: not before s + d, less the ticks the library documents
 *       it may be early (early);
 *   C2a not late: an alarm with e + d + late at or before the count at which
 *       a service began has fired by the end of that service ("late" is the
 *       configuration's documented bound);
 *   C3  in order: within one service, alarms fire in the order of their due
 *       times (alarms due at the same time in any order, unless the library
 *       documents one);
 *   C4  a stopped alarm never fires: once stop has returned, its callback does
 *       not run (one context: the callback cannot have started);
 *   and stop's answer, where the library gives one, is 1 exactly when the
 *   alarm was pending; interrupts are on again after every call.
 * C1, C2 and C4 are judged for every configuration. C2a, C3 and stop's answer
 * are judged where the library documents them (timer.h: late_doc, order_doc,
 * stop_doc; claims.tsv gives the sources), and otherwise observed and
 * reported, never failed.
 * Exit 0 if every verdict is as its class expects.
 * Usage: test_timers [NAME...]   only the configurations whose name contains one */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "timer.h"

#define SEQS 64
#define STEPS 20000
/* C1: an alarm still pending this many ticks after its due time, at the end of a sequence, never fired */
#define LATE_NEVER 4096u
#define LATE_UNBOUNDED (1u << 20)   /* the end's limit for a library with no documented bound on lateness */
#define SERVICE_MAX 10000

/* ---- the configurations ---- */
enum cls { WITHIN, OURS, CONTROL, ELSEWHERE };
static const char *CLS[] = { "within its documentation", "ours", "control", "control of the concurrency check" };
extern const timer_adapter adapter_ref, adapter_ref_primask, adapter_broken_modular, adapter_broken_early,
    adapter_broken_stop, adapter_broken_past, adapter_broken_unmask;
extern const timer_adapter adapter_coro_htimer, adapter_coro_timer;
extern const timer_adapter adapter_mbed_ticker, adapter_mbed_ticker_16, adapter_mbed_ticker_24;
extern const timer_adapter adapter_wheel_machines, adapter_wheel_machines_equal;
extern const timer_adapter adapter_multitimer;
extern const timer_adapter adapter_lwip;
extern const timer_adapter adapter_embassy;
extern const timer_adapter adapter_app_timer;
extern const timer_adapter adapter_app_timer_cc;
extern const timer_adapter adapter_app_timer_fr;
extern const timer_adapter adapter_app_timer_rw;
extern const timer_adapter adapter_equeue;
extern const timer_adapter adapter_rtic;
extern const timer_adapter adapter_threadx;
extern const timer_adapter adapter_timeout;
static const struct { const timer_adapter *ad; enum cls c; } TARGETS[] = {
    { &adapter_ref, OURS },
    { &adapter_ref_primask, OURS },
    { &adapter_broken_modular, CONTROL },
    { &adapter_broken_early, CONTROL },
    { &adapter_broken_stop, CONTROL },
    { &adapter_broken_past, CONTROL },
    { &adapter_broken_unmask, ELSEWHERE },
    { &adapter_coro_htimer, WITHIN },
    { &adapter_coro_timer, WITHIN },
    { &adapter_mbed_ticker, WITHIN },
    { &adapter_mbed_ticker_16, WITHIN },   /* the host tests only: the same code on narrower counts */
    { &adapter_mbed_ticker_24, WITHIN },
    { &adapter_wheel_machines, WITHIN },
    { &adapter_wheel_machines_equal, WITHIN },   /* the host tests only: judged on the order of alarms due together */
    { &adapter_multitimer, WITHIN },
    { &adapter_app_timer, WITHIN },
    { &adapter_app_timer_cc, WITHIN },
    { &adapter_app_timer_fr, WITHIN },
    { &adapter_app_timer_rw, WITHIN },
    { &adapter_equeue, WITHIN },
    { &adapter_timeout, WITHIN },
    { &adapter_lwip, WITHIN },
    { &adapter_threadx, WITHIN },
    { &adapter_embassy, WITHIN },
    { &adapter_rtic, WITHIN },
};

/* ---- the time source ---- */
static const timer_adapter *ad;
static uint64_t vt_count, vt_mask, alarm_at;
static unsigned vt_width, drift;
static int armed, vt_pending, masked;

static void note_op(char what, unsigned id, uint64_t v);
static uint64_t cur_seed, cur_base;   /* the sequence and step running, for the dump */
static unsigned cur_drift;
static long cur_step;

uint64_t vt_now(void)
{
    uint64_t v = vt_count & vt_mask;
    vt_count += drift;
    return v;
}
void vt_set_alarm(uint64_t t)
{
    note_op('A', 0, t);
    uint64_t dist = (t - (vt_count & vt_mask)) & vt_mask;
    if (dist == 0) {
        if (vt_width >= 64) { armed = 0; return; }
        dist = vt_mask + 1;
    }
    armed = 1;
    alarm_at = vt_count + dist;
}
void vt_pend(void) { vt_pending = 1; }
void vt_cancel(void) { armed = 0; vt_pending = 0; note_op('C', 0, 0); }
unsigned timer_irq_disable(void) { unsigned was = (unsigned)masked; masked = 1; return was; }
void timer_irq_restore(unsigned was) { masked = (int)was; }

/* ---- the model ---- */
enum { IDLE, PENDING };
static struct { int state, stopped, late_seen; uint64_t lo, hi, seq; } m[TIMER_N];
enum fault { F_OK, F_TWICE, F_EARLY, F_LATE, F_ORDER, F_AFTER_STOP, F_STOP_ANSWER, F_MASKED, F_REFUSED, F_STORM, NF };
static const char *FAULT[] = { "ok", "C1: fired twice or never started", "C2: fired early", "C2a: not fired in time (late, or never)",
                               "C3: out of order", "C4: fired after its stop", "stop's answer wrong", "interrupts left off",
                               "a start refused", "the interrupt never stopped coming" };
static long fault_n[NF], faults, fires, steps;
/* what was observed of the points the library does not document (timer.h), and of its documented early margin */
static long obs_order, obs_late, obs_stop, obs_stops, obs_early;
static uint64_t obs_late_max, obs_early_max, start_seq, pass_last_seq;
static uint64_t entry_count;   /* the count when the service (or the periodic tick) that runs a callback began */
static char first[300];
static uint64_t pass_last_due;
static int pass_open, pass_any;
static unsigned max_pending, n_pending;

/* VL_DUMP set: the last calls before a configuration's first fault, for reading it */
#define OPN 8192
static struct { char what; unsigned id; uint64_t count, v; } ops[OPN];
static long nops;
/* VL_DUMP_CALLS: every start and stop of the sequence, for a replay */
#define CALLN 200000
static struct { char what; unsigned id; uint64_t count, v; } calls[CALLN];
static long ncalls;
static void note_op(char what, unsigned id, uint64_t v)
{
    if ((what == 's' || what == 'x') && ncalls < CALLN) {
        calls[ncalls].what = what; calls[ncalls].id = id; calls[ncalls].count = vt_count; calls[ncalls].v = v; ncalls++;
    }
    ops[nops % OPN].what = what; ops[nops % OPN].id = id; ops[nops % OPN].count = vt_count; ops[nops % OPN].v = v;
    nops++;
}

static void fault(enum fault f, unsigned id, const char *what)
{
    fault_n[f]++;
    /* VL_DUMP=k: the log before the first fault of kind k (1 = C1 ... as FAULT); VL_DUMP=1 and no kind: the first */
    const char *dk = getenv("VL_DUMP_KIND");
    if (dk && atoi(dk) == (int)f && fault_n[f] == 1 && getenv("VL_DUMP")) {
        if (getenv("VL_DUMP_CALLS"))
            for (long i = 0; i < ncalls; i++)
                printf("    call %c %u %#llx %#llx\n", calls[i].what, calls[i].id, (unsigned long long)calls[i].count,
                       (unsigned long long)calls[i].v);
        printf("    first %s: id %u at %#llx; the model: due %#llx-%#llx; sequence seed %#llx, base %#llx, drift %u, step %ld\n",
               FAULT[f], id, (unsigned long long)vt_count,
               id < TIMER_N ? (unsigned long long)m[id].lo : 0ull, id < TIMER_N ? (unsigned long long)m[id].hi : 0ull,
               (unsigned long long)cur_seed, (unsigned long long)cur_base, cur_drift, cur_step);
        for (long i = nops > OPN ? nops - OPN : 0; i < nops; i++)
            if ((ops[i % OPN].id == id && strchr("sxF", ops[i % OPN].what)) || i >= nops - 12)
                printf("    op %c id %u at %#llx, value %#llx\n", ops[i % OPN].what, ops[i % OPN].id,
                       (unsigned long long)ops[i % OPN].count, (unsigned long long)ops[i % OPN].v);
    }
    if (faults++ == 0) {
        snprintf(first, sizeof first, "%s: id %u, count %#llx (%s)", FAULT[f], id, (unsigned long long)vt_count, what);
        if (getenv("VL_DUMP") && !getenv("VL_DUMP_KIND"))
            for (long i = nops > OPN ? nops - OPN : 0; i < nops; i++)
                printf("    op %c id %u at %#llx, value %#llx\n", ops[i % OPN].what, ops[i % OPN].id,
                       (unsigned long long)ops[i % OPN].count, (unsigned long long)ops[i % OPN].v);
    }
}

void timer_fired(unsigned id)
{
    uint64_t t = vt_count;
    fires++;
    if (id >= TIMER_N) { fault(F_TWICE, id, "an id out of range"); return; }
    note_op('F', id, 0);
    if (m[id].state != PENDING) {
        fault(m[id].stopped ? F_AFTER_STOP : F_TWICE, id, m[id].stopped ? "after stop" : "not pending");
        return;
    }
    /* how late, from the count at which its service or tick began (time passing inside it is not lateness) */
    if (m[id].late_seen && !ad->late_doc && entry_count > m[id].hi && entry_count - m[id].hi > obs_late_max)
        obs_late_max = entry_count - m[id].hi;
    if (t + ad->early < m[id].lo) fault(F_EARLY, id, "before s + d, less what is documented");
    else if (t < m[id].lo) {   /* early, within what the library documents */
        obs_early++;
        if (m[id].lo - t > obs_early_max) obs_early_max = m[id].lo - t;
    }
    /* out of order: this alarm was surely due before the one fired just before it in this service */
    if (pass_open && pass_any && m[id].hi < pass_last_due) {
        if (ad->order_doc == ORDER_DUE) fault(F_ORDER, id, "an earlier due after a later");
        else obs_order++;   /* not documented: observed */
    }
    /* documented for alarms due at the same time: in the order they were started */
    if (ad->order_doc == ORDER_SAME_ACT && pass_open && pass_any && m[id].lo == m[id].hi && m[id].lo == pass_last_due
        && m[id].seq < pass_last_seq)
        fault(F_ORDER, id, "due at the same time, started earlier, fired later");
    if (pass_open) { pass_last_due = m[id].lo; pass_last_seq = m[id].seq; pass_any = 1; }
    m[id].state = IDLE;
    n_pending--;
}

static void service(void)
{
    uint64_t t0 = vt_count;
    entry_count = t0;
    pass_open = 1;
    pass_any = 0;
    int n = 0;
    while (ad->expire && (vt_pending || (armed && vt_count >= alarm_at))) {
        if (++n > SERVICE_MAX) { fault(F_STORM, 0, "service"); vt_pending = armed = 0; break; }
        vt_pending = 0;                       /* one line: taking it clears its pending bit */
        if (armed && vt_count >= alarm_at) armed = 0;
        note_op('I', 0, 0);
        ad->expire();
    }
    if (ad->poll) ad->poll();
    pass_open = 0;
    if (masked) { fault(F_MASKED, 0, "after a call"); masked = 0; }
    for (unsigned i = 0; i < TIMER_N; i++)
        if (m[i].state == PENDING && m[i].hi + ad->late <= t0) {
            if (ad->late_doc) {
                if (!m[i].late_seen) fault(F_LATE, i, "due at or before the service began");
            } else if (!m[i].late_seen) {   /* no bound documented: observed (how late it fires: timer_fired) */
                obs_late++;
            }
            m[i].late_seen = 1;
        }
}

/* Time passes with interrupts on, to target: the timer interrupt comes at the count at which its compare is
 * reached, or at once when it is pending, as the hardware raises it, on the way; then the count is target. (A
 * driver contract such as Zephyr's asks for the interrupt by the time it set: one announcement of many ticks
 * long after it would be a late driver, not a test of the library.) */
static void advance_to(uint64_t target)
{
    if (ad->periodic) {   /* a periodic tick: the interrupt once per tick, the count moves only by ticks */
        while (vt_count < target) {
            vt_count++;
            note_op('I', 0, 0);
            entry_count = vt_count;
            ad->expire();
            if (masked) { fault(F_MASKED, 0, "after the tick"); masked = 0; }
        }
        return;
    }
    for (int n = 0; ad->expire && n < SERVICE_MAX; n++) {
        if (vt_pending) { service(); continue; }
        if (armed && alarm_at <= target) { if (alarm_at > vt_count) vt_count = alarm_at; service(); continue; }
        break;
    }
    if (target > vt_count) vt_count = target;
}

static uint64_t rng;
static uint64_t rnd(void) { rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17; return rng; }
static uint32_t r(uint32_t n) { return (uint32_t)(rnd() % n); }

static uint32_t delay_of(void)
{
    uint32_t p = r(100), d;
    if (p < 25) d = r(3);
    else if (p < 50) d = 3 + r(18);
    else if (p < 80) d = 21 + r(980);
    else if (p < 95) d = r(100000);
    else d = r(1u << 29);
    if (d < ad->min_delay) d = ad->min_delay;
    return d > ad->max_delay ? ad->max_delay : d;
}

static void sequence(uint64_t base, unsigned dr, uint64_t seed)
{
    rng = seed * 0x9E3779B97F4A7C15ull + 1;
    cur_seed = seed; cur_base = base; cur_drift = dr;
    nops = 0; ncalls = 0;
    vt_count = base; drift = 0; armed = vt_pending = 0; masked = 0;
    memset(m, 0, sizeof m);
    n_pending = 0;
    ad->init();
    drift = dr;
    for (long k = 0; k < STEPS; k++) {
        cur_step = k;
        uint32_t p = r(100);
        steps++;
        if (p < 40) {                                   /* start an idle id */
            unsigned id = r(TIMER_N), tries = 0;
            while (m[id].state == PENDING && tries++ < TIMER_N) id = (id + 1) % TIMER_N;
            if (m[id].state == PENDING) { advance_to(vt_count + 1); service(); continue; }
            uint32_t d = delay_of();
            uint64_t s = vt_count;
            note_op('s', id, d);
            /* pending from the start of the call: a library may fire it inside the call (a delay of 0) */
            m[id].state = PENDING; m[id].stopped = 0; m[id].late_seen = 0; m[id].seq = ++start_seq;
            m[id].lo = m[id].hi = s + d;
            if (++n_pending > max_pending) max_pending = n_pending;
            int rc = ad->start(id, d);
            uint64_t e = vt_count;
            if (rc) {
                fault(F_REFUSED, id, "start");
                if (m[id].state == PENDING) { m[id].state = IDLE; n_pending--; }
                service();
                continue;
            }
            if (m[id].state == PENDING) m[id].hi = e + d;
        } else if (p < 55) {                            /* stop any id */
            if (!ad->stop) { service(); continue; }     /* a library with no stop */
            unsigned id = r(TIMER_N);
            int was = m[id].state == PENDING;
            note_op('x', id, 0);
            int ans = ad->stop(id);
            if (ans >= 0 && ad->stop_doc && ans != was) fault(F_STOP_ANSWER, id, was ? "said not pending" : "said removed");
            if (ans >= 0 && !ad->stop_doc) { obs_stops++; if (ans != was) obs_stop++; }
            if (was) { m[id].state = IDLE; n_pending--; }
            m[id].stopped = 1;
        } else {                                        /* advance */
            uint32_t q = r(100);
            if (q < 40) advance_to(vt_count + 1);
            else if (q < 70) advance_to(vt_count + 2 + r(9));
            else if (q < 90) advance_to(vt_count + r(1000));
            else {
                uint64_t next = ~0ull;
                for (unsigned i = 0; i < TIMER_N; i++) if (m[i].state == PENDING && m[i].hi < next) next = m[i].hi;
                if (next != ~0ull && next > vt_count) advance_to(next + r(3));
            }
        }
        service();
    }
    /* drain: past every due time (and LATE_NEVER past it), then nothing may be pending (C1) */
    for (int round = 0; round < 4 && n_pending; round++) {
        uint64_t last = 0;
        for (unsigned i = 0; i < TIMER_N; i++) if (m[i].state == PENDING && m[i].hi > last) last = m[i].hi;
        uint64_t past = last + (ad->late > LATE_NEVER ? ad->late : LATE_NEVER) + 1;
        if (past > vt_count) advance_to(past);
        service();
        advance_to(vt_count + 1);
        service();
    }
    /* the owner's word (2026-12-16): a library with no documented bound on lateness (late_doc 0) and timers still
     * pending after the drain: time runs on, in steps of LATE_NEVER, up to LATE_UNBOUNDED past the last due time;
     * a timer that fires there is observed lateness (C2a), one still pending at the limit stays C1 */
    if (!ad->late_doc && n_pending) {
        uint64_t last = 0, lim;
        for (unsigned i = 0; i < TIMER_N; i++) if (m[i].state == PENDING && m[i].hi > last) last = m[i].hi;
        for (lim = last + LATE_UNBOUNDED; n_pending && vt_count < lim; service())
            advance_to(vt_count + LATE_NEVER < lim ? vt_count + LATE_NEVER : lim);
    }
    for (unsigned i = 0; i < TIMER_N; i++)
        if (m[i].state == PENDING) fault(F_TWICE, i, "never fired");
}

int main(int argc, char **argv)
{
    int bad = 0;
    for (size_t t = 0; t < sizeof TARGETS / sizeof TARGETS[0]; t++) {
        ad = TARGETS[t].ad;
        if (argc > 1) {
            int want = 0;
            for (int i = 1; i < argc; i++) want |= strstr(ad->name, argv[i]) != 0;
            if (!want) continue;
        }
        vt_width = ad->width;
        vt_mask = vt_width >= 64 ? ~0ull : (1ull << vt_width) - 1;
        memset(fault_n, 0, sizeof fault_n);
        faults = fires = steps = 0; max_pending = 0; first[0] = 0;
        obs_order = obs_late = obs_stop = obs_stops = obs_early = 0; obs_late_max = obs_early_max = 0;
        uint64_t bases[6];
        int nb = 0;
        bases[nb++] = 0;
        if (vt_width >= 64) bases[nb++] = 1ull << 40;
        else { uint64_t top = vt_mask + 1; bases[nb++] = top - 1; bases[nb++] = top - 2; bases[nb++] = top - 3;
               bases[nb++] = top - 50; bases[nb++] = top - 1000; }
        long seqs = 0;
        for (int b = 0; b < nb; b++)
            for (unsigned dr = 0; dr <= (ad->periodic ? 0u : 1u); dr++)   /* no time inside a call on a periodic tick */
                for (uint64_t s = 0; s < SEQS; s++, seqs++) sequence(bases[b], dr, (uint64_t)b << 32 | dr << 16 | s);
        enum cls c = TARGETS[t].c;
        int pass = faults == 0;
        int as_expected = c == ELSEWHERE || pass == (c != CONTROL);
        if (!as_expected) bad++;
        const char *word = c == CONTROL ? (pass ? "NOT CAUGHT" : "caught") : c == ELSEWHERE ? (pass ? "nothing here (as expected)" : "observed")
                                                                          : (pass ? "pass" : "FAIL");
        printf("%-48s %-32s %5ld sequences, %9ld steps, %8ld fires, up to %3u pending  %s%s\n", ad->name, CLS[c], seqs, steps,
               fires, max_pending, word, as_expected ? "" : "  <-- NOT AS EXPECTED");
        if (!pass) {
            printf("    %ld faults; first: %s\n    by kind:", faults, first);
            for (int i = 1; i < NF; i++) if (fault_n[i]) printf(" %s: %ld;", FAULT[i], fault_n[i]);
            printf("\n");
        }
        /* the points the library does not document: what was observed, never a fault */
        if (ad->early)
            printf("    C2, up to %u tick(s) early documented: %ld fired early, by at most %llu\n", (unsigned)ad->early,
                   obs_early, (unsigned long long)obs_early_max);
        if (!ad->late_doc) {
            if (obs_late)
                printf("    C2a, no bound documented: observed %ld alarms not fired by the end of a service that began at or"
                       " after their due time; they fired in a service (or tick) that began at most %llu tick(s) after it\n", obs_late,
                       (unsigned long long)obs_late_max);
            else
                printf("    C2a, no bound documented: observed every alarm fired by the end of the first service that began at"
                       " or after its due time\n");
        }
        if (ad->order_doc != ORDER_DUE) {
            if (obs_order)
                printf("    C3, order %s: observed out of order, %ld fires after an alarm due later in the same service\n",
                       ad->order_doc == ORDER_SAME_ACT ? "across due times not documented" : "not documented", obs_order);
            else
                printf("    C3, order %s: observed in order\n",
                       ad->order_doc == ORDER_SAME_ACT ? "across due times not documented" : "not documented");
        }
        if (!ad->stop_doc && obs_stops)
            printf("    stop's answer not documented: observed %ld of %ld answers not as pending\n", obs_stop, obs_stops);
        fflush(stdout);
    }
    printf("exit %d: %s\n", bad ? 1 : 0, bad ? "a verdict not as expected" : "every verdict as expected");
    return bad ? 1 : 0;
}
