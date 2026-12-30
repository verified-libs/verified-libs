/* The concurrency check of the software-timers kind on the host: an interrupt at
 * every instruction of main's start or stop (lab/plans/2026-11-28-timers-kind.md,
 * sections 3 and 4). The method is the pools concurrency series'
 * (kinds/pools-isr/contract.c): main's call runs with the x86 trap flag, so the
 * CPU stops after every instruction (SIGTRAP); at instruction k the signal
 * handler runs the interrupt, which runs to completion there, for every k until
 * main's call ends first. "Interrupts off" is the test's flag
 * (timer_irq_disable/timer_irq_restore, timer.h): an interrupt point while it is
 * set is held pending and taken when it is cleared, as on a Cortex-M.
 *
 * The cases: N alarms pending (N = 1, 10, 100; alarm i due at base + 10 (i + 1)),
 * the count at base (and, below 64 bits, base just before the top of the width,
 * so the due times wrap), then
 *   S1  the timer interrupt runs the expiry (expire): main's call begins one
 *       tick before the first alarm is due, and at instruction k the count
 *       moves on by that tick; the interrupt comes if the compare as it then
 *       stands is reached (see tick). Main starts a new alarm (due first, in
 *       the middle, last) or stops the first, middle or last alarm. Only for
 *       configurations whose expiry runs in the interrupt.
 *   S2  the interrupt starts a new alarm or stops one, with nothing due; main
 *       does the same set of calls.
 * After main's call and the interrupt, the test services the time source (the
 * interrupts the library asked for, its poll), then moves the count past every
 * due time and services again. The verdict, per alarm:
 *   - an alarm started and not stopped fires exactly once, never before its due
 *     time;
 *   - a stopped alarm: stop answered 1 (removed): it never fires; answered 0
 *     (not pending): it fired exactly once; the library does not say: at most
 *     once;
 *   - within one interrupt or one service, alarms fire in the order of their due
 *     times, where the library documents it (order_doc; timer.h);
 *   - an alarm fires no earlier than its due time less what the library
 *     documents (early), and stop's answer is judged only where documented;
 *   - interrupts are on again after main's call and after the interrupt;
 *   - a crash (a list corrupted by a trial) fails the trial.
 * Exit 0 if every judged verdict is as its class expects.
 * Usage: contract [NAME...]   only the configurations whose name contains one */
#define _GNU_SOURCE
#include <setjmp.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/time.h>
#include <ucontext.h>
#include "timer.h"

/* ---- the configurations ---- */
enum cls { WITHIN, OURS, CONTROL, OUTSIDE, NA };
static const char *CLS[] = { "within its documentation", "ours", "control", "outside its documentation", "" };
extern const timer_adapter adapter_ref, adapter_ref_primask, adapter_broken_unmask;
extern const timer_adapter adapter_coro_htimer, adapter_coro_timer;
extern const timer_adapter adapter_mbed_ticker, adapter_mbed_ticker_16, adapter_mbed_ticker_24;
extern const timer_adapter adapter_wheel_machines;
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
/* per scenario: S1 (the interrupt runs the expiry), S2 (the interrupt starts or stops) */
static const struct { const timer_adapter *ad; enum cls s1, s2; } TARGETS[] = {
    { &adapter_ref, CONTROL, CONTROL },
    { &adapter_ref_primask, OURS, OURS },
    { &adapter_broken_unmask, CONTROL, NA },
    /* hard timers: co_htimer_tick_isr in the interrupt, the main loop's calls under the injected lock (co_htimer.h:9 at d2d7b3b);
     * from an interrupt only a callback's restart is documented (:109), so a start or stop there is outside */
    { &adapter_coro_htimer, WITHIN, OUTSIDE },
    /* soft timers: co_sched_run in the main loop; nothing about interrupts (co_timer.h) */
    { &adapter_coro_timer, NA, OUTSIDE },
    /* its handler runs in the ticker's interrupt; Timeout and TimerEvent, whose calls these are: "Synchronization level:
     * Interrupt safe" (Timeout.h, TimerEvent.h at 016ad04); the last two on the host only: narrower counts */
    { &adapter_mbed_ticker, WITHIN, WITHIN },
    { &adapter_mbed_ticker_16, WITHIN, WITHIN },
    { &adapter_mbed_ticker_24, WITHIN, WITHIN },
    /* its expiry is a drain in the main loop, behind one &mut borrow; nothing about interrupts (README.md, src/lib.rs) */
    { &adapter_wheel_machines, NA, OUTSIDE },
    { &adapter_multitimer, NA, OUTSIDE },   /* its expiry runs in the main loop; nothing about interrupts (README.md) */
    /* app_timer_target_count_reached "inside the interrupt handler"; start and stop "in higher-priority interrupt
     * contexts" behind set_interrupts_enabled (app_timer_api.h) */
    { &adapter_app_timer, WITHIN, WITHIN },
    { &adapter_app_timer_cc, WITHIN, WITHIN },
    { &adapter_app_timer_fr, WITHIN, WITHIN },
    { &adapter_app_timer_rw, WITHIN, WITHIN },
    /* its expiry runs in equeue_dispatch, in the main loop; equeue_call_in and equeue_cancel "irq safe" (equeue.h at 3a8a8b1) */
    { &adapter_equeue, NA, WITHIN },
    /* its expiry runs in timeouts_get, in the main loop; nothing about interrupts (timeout.h) */
    { &adapter_timeout, NA, OUTSIDE },
    { &adapter_lwip, NA, OUTSIDE },         /* NO_SYS: sys_check_timeouts from the main loop (timeouts.c) */
    /* expiration in the timer interrupt (TX_TIMER_PROCESS_IN_ISR); activate, deactivate and change "Allowed From
     * ... ISRs" (ThreadX's chapter 4) */
    { &adapter_threadx, WITHIN, WITHIN },
    /* the queue behind a critical section in the driver's schedule_wake and alarm, as embassy-time-driver documents;
     * nothing about calling schedule_wake from an interrupt */
    { &adapter_embassy, WITHIN, OUTSIDE },
    /* on_monotonic_interrupt "in the interrupt handler of the hardware timer", the queue in global critical sections;
     * nothing about awaiting or dropping a delay in an interrupt */
    { &adapter_rtic, WITHIN, OUTSIDE },
};

#include "trial.h"   /* the time source, the log, the case, the services and the verdict (shared with the boards) */

unsigned timer_irq_disable(void)
{
    unsigned was = masked;
    masked = 1;
    __asm__ volatile("" ::: "memory");
    return was;
}
static void take_pending(void)
{
    if (!pending || masked || in_isr) return;
    if (s1_mode && !vt_pending) { pending = 0; fired = 1; return; }   /* its pending bit was cleared: it does not come */
    fire();
}
void timer_irq_restore(unsigned was)
{
    __asm__ volatile("" ::: "memory");
    masked = was;
    if (!was) take_pending();
}

static void fire(void)
{
    note_ev('I', iop.op);
    in_isr = 1;
    pending = 0;
    pass_no++;
    iop.rc = call(iop.op, iop.id, iop.delay);
    if (masked) masked_after_isr = 1;
    pass_no++;
    fired = 1;
    in_isr = 0;
}

static void on_trap(int sig, siginfo_t *si, void *ucv)
{
    (void)sig; (void)si;
    if (!armed || in_isr) return;
    step = step + 1;
    if (!fired && !pending && point && step >= point) {
        if (s1_mode) tick();
        if (s1_mode && !vt_pending) fired = 1;   /* the tick reached no compare: no interrupt */
        else if (masked) pending = 1;
        else fire();
    }
    if (fired)
        ((ucontext_t *)ucv)->uc_mcontext.gregs[REG_EFL] &= ~0x100LL;
}

__attribute__((noinline)) static void run_main(void)
{
    step = 0; pending = 0; fired = 0; masked = 0; masked_after_isr = masked_after_main = 0;
    armed = 1;
    __asm__ volatile("pushfq\n orq $0x100, (%%rsp)\n popfq" ::: "memory", "cc");
    mop.rc = call(mop.op, mop.id, mop.delay);
    __asm__ volatile("pushfq\n andq $~0x100, (%%rsp)\n popfq" ::: "memory", "cc");
    armed = 0;
    if (masked) masked_after_main = 1;
    if (point && !fired) {   /* a point after the call: the tick (S1) or the interrupt (S2) comes after it */
        if (s1_mode) tick();
        if (s1_mode && !vt_pending) fired = 1;
        else fire();
    }
}

/* ---- a crash is a failed trial ---- */
static sigjmp_buf crash_env;
static volatile int crash_armed;
static void on_crash(int sig, siginfo_t *si, void *ucv)
{
    (void)si; (void)ucv;
    if (crash_armed) { crash_armed = 0; siglongjmp(crash_env, sig); }
    signal(sig, SIG_DFL);
    raise(sig);
}

/* One trial: the start state, main's call with the interrupt at point pt (0: none), the services, the verdict. */
static enum fault trial(uint64_t base, unsigned n, int s1, long pt)
{
    s1_mode = s1;
    int sig = sigsetjmp(crash_env, 1);
    if (sig != 0) {
        __asm__ volatile("pushfq\n andq $~0x100, (%%rsp)\n popfq" ::: "memory", "cc");
        setitimer(ITIMER_REAL, &(struct itimerval){ { 0, 0 }, { 0, 0 } }, NULL);
        armed = 0; in_isr = 0; pending = 0; masked = 0;
        return sig == SIGALRM ? V_HANG : V_CRASH;
    }
    crash_armed = 1;
    /* a list made circular by a trial would loop for ever: two seconds a trial */
    setitimer(ITIMER_REAL, &(struct itimerval){ { 0, 0 }, { 2, 0 } }, NULL);
    uint64_t t_call = case_begin(base, n, s1);
    point = pt;
    run_main();
    /* the model: main's call and the interrupt's. In S1 the count moved by one tick inside main's call (if the
     * point was inside it), so a start of main read t_call or t_call + 1; nothing else moves the count there. */
    case_finish(t_call, s1 && pt ? t_call + 1 : t_call);
    setitimer(ITIMER_REAL, &(struct itimerval){ { 0, 0 }, { 0, 0 } }, NULL);
    crash_armed = 0;
    return verdict();
}

static long trials, failures, fault_n[NF];
static char first[400];

/* VL_DUMP set: the first failed trial of a configuration in full, for reading it (the log, the model) */
static void dump(uint64_t base, long k)
{
    printf("    dump: base %#llx, point %ld, interrupt %s; main rc %d, interrupt rc %d\n", (unsigned long long)base, k,
           fired ? "taken" : "not taken", mop.rc, iop.rc);
    for (int i = 0; i < nlog && i < LOGN; i++)
        printf("    fired id %u at %#llx (pass %d), due %#llx-%#llx\n", lg[i].id, (unsigned long long)lg[i].t, lg[i].pass,
               (unsigned long long)due[lg[i].id], (unsigned long long)due_hi[lg[i].id]);
    for (int i = 0; i < nev && i < EVN; i++)
        printf("    event %c at count %#llx, value %#llx, step %ld%s\n", ev[i].what, (unsigned long long)ev[i].count,
               (unsigned long long)ev[i].v, ev[i].step, ev[i].masked ? ", interrupts off" : "");
    for (unsigned id = 0; id < TIMER_N; id++)
        if (started[id]) printf("    alarm %u: due %#llx%s answer %d\n", id, (unsigned long long)due[id], stopped[id] ? ", stopped," : ",", answer[id]);
}

static void check_case(uint64_t base, unsigned n, int s1, enum op mo, unsigned where, enum op io, unsigned iwhere)
{
    case_ops(n, s1, mo, where, io, iwhere);
    enum fault f = trial(base, n, s1, 0);
    long steps_alone = step;
    if (f != V_OK) {
        fault_n[f]++;
        if (failures++ == 0) snprintf(first, sizeof first, "%u pending, main's call alone: %s", n, FAULT[f]);
        return;
    }
    for (long k = 1; k <= steps_alone + 1; k++) {
        f = trial(base, n, s1, k);
        trials++;
        if (f != V_OK) {
            fault_n[f]++;
            if (failures == 0 && getenv("VL_DUMP")) dump(base, k);
            if (failures++ == 0)
                snprintf(first, sizeof first, "%u pending, base %#llx, main %s #%u, interrupt %s #%u, at instruction %ld of %ld: %s",
                         n, (unsigned long long)base, mo == OP_START ? "start" : "stop", where,
                         io == OP_EXPIRE ? "expire" : io == OP_START ? "start" : "stop", iwhere, k, steps_alone, FAULT[f]);
        }
    }
}

static int report(const char *scen, enum cls c)
{
    int pass = failures == 0;
    int as_expected = c == OUTSIDE || pass == (c != CONTROL);
    const char *word = c == CONTROL ? (pass ? "NOT CAUGHT" : "caught") : c == OUTSIDE ? (pass ? "nothing observed" : "observed")
                                                                    : (pass ? "pass" : "FAIL");
    printf("%-44s %s %-26s %8ld trials  %s%s\n", ad->name, scen, CLS[c], trials, word, as_expected ? "" : "  <-- NOT AS EXPECTED");
    if (!pass) {
        printf("    in %ld trials; first: %s\n    by kind:", failures, first);
        for (int i = 1; i < NF; i++) if (fault_n[i]) printf(" %s: %ld;", FAULT[i], fault_n[i]);
        printf("\n");
    }
    fflush(stdout);
    return as_expected;
}

int main(int argc, char **argv)
{
    struct sigaction sa;
    memset(&sa, 0, sizeof sa);
    sa.sa_sigaction = on_trap;
    sa.sa_flags = SA_SIGINFO | SA_NODEFER;
    sigaction(SIGTRAP, &sa, NULL);
    sa.sa_sigaction = on_crash;
    sigaction(SIGSEGV, &sa, NULL);
    sigaction(SIGBUS, &sa, NULL);
    sigaction(SIGALRM, &sa, NULL);
    sigaction(SIGABRT, &sa, NULL);   /* a library's failed assertion (abort) fails the trial, as a crash */
    int bad = 0;
    static const unsigned NS[] = { 1, 10, 100 };
    for (size_t t = 0; t < sizeof TARGETS / sizeof TARGETS[0]; t++) {
        ad = TARGETS[t].ad;
        if (argc > 1) {
            int want = 0;
            for (int i = 1; i < argc; i++) want |= strstr(ad->name, argv[i]) != 0;
            if (!want) continue;
        }
        vt_width = ad->width;
        vt_mask = vt_width >= 64 ? ~0ull : (1ull << vt_width) - 1;
        uint64_t bases[2] = { 0, vt_width >= 64 ? 0 : vt_mask + 1 - 5 };
        int nb = vt_width >= 64 ? 1 : 2;
        for (int s1 = 1; s1 >= 0; s1--) {
            enum cls c = s1 ? TARGETS[t].s1 : TARGETS[t].s2;
            if (c == NA) continue;
            trials = failures = 0; memset(fault_n, 0, sizeof fault_n); first[0] = 0;
            for (int b = 0; b < nb; b++)
                for (size_t ni = 0; ni < 3; ni++)
                    for (int mo = OP_START; mo <= OP_STOP; mo++)
                        for (unsigned w = 0; w < 3; w++) {
                            if (mo == OP_STOP && !ad->stop) continue;   /* a library with no stop */
                            if (s1) check_case(bases[b], NS[ni], 1, mo, w, OP_EXPIRE, 0);
                            else
                                for (int io = OP_START; io <= OP_STOP; io++)
                                    for (unsigned iw = 0; iw < 3; iw++)
                                        if (io != OP_STOP || ad->stop) check_case(bases[b], NS[ni], 0, mo, w, io, iw);
                        }
            if (!report(s1 ? "S1" : "S2", c)) bad++;
        }
    }
    printf("exit %d: %s\n", bad ? 1 : 0, bad ? "a verdict not as expected" : "every judged verdict as expected");
    return bad ? 1 : 0;
}
