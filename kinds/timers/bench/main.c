/* The board image of the timers kind's concurrency series: the interrupt sweep
 * (lab/plans/2026-11-28-timers-step2-boards.md, 2.1). One image per
 * configuration (TIMERS_ISR_ADAPTER, an adapter of ../timer.h), all of a board
 * in one bundle behind the first series' boot stub, which starts the image the
 * host selects (select.h); the host reads the result block at the start of
 * RAM. The sweep and the latency are the pools concurrency series'
 * (kinds/pools-isr/main.c), copied, not shared.
 *
 * A trial is the host check's (contract.c), judged by the same code (../trial.h):
 * the start state (N alarms pending), main's call, the interrupt, the services
 * after it, the verdict. Here main's call runs with SysTick as a one-shot armed
 * d core cycles before it, for d = 1, 2, 3, ... until the interrupt has come
 * after the call SWEEP_TAIL times in a row (or d reaches SWEEP_DMAX). The
 * SysTick handler is the interrupt of the case:
 *   S1  the timer interrupt: the virtual count goes on by one tick, and the
 *       expiry runs if the compare is then reached (or the library made the
 *       interrupt pending), as contract.c's tick. The tick is taken when the
 *       interrupt is: with interrupts off it comes when they are on again (the
 *       model allows main's call to read the count before or after it);
 *   S2  a start or a stop, with nothing due.
 * "Interrupts off" is PRIMASK (timer_irq_disable/timer_irq_restore of timer.h).
 * The interrupted PC goes into a coverage bitmap (one bit per halfword of the
 * first COV_WORDS * 64 bytes of the image). Every case runs with the cache off
 * and then on (board_cache).
 *
 * A trial that faults is a failed trial ("a crash"), as on the host: the fault
 * vectors are the image's (vectors_to_ram: the board's table names its own
 * idle handler), and the handler returns to crashed(), which jumps back to the
 * trial's start, also from a fault in the interrupt's own call. A NULL pointer
 * does not fault on a Cortex-M (address 0 is the vector table: its first word,
 * the initial stack pointer, then points at the selection words below it), so a
 * broken list faults a step or two later than on the host. A trial whose call
 * does not return is caught by SysTick armed again from the trial's interrupt on
 * (HANG_CYCLES), the same way ("a call did not return"); a call that hangs with
 * interrupts off is not caught and stops the run.
 *
 * The smoke (the host's choice, in the low byte of the run number, SEL[3]: SMOKE_MODE): the same sweep at
 * N = 1 only, so that every step of a run is tried, shrunk, before the long jobs.
 *
 * The Raspberry Pi Pico 2 (OFF_STEP; tools-v1.21.51): with the cache off its code comes from the QSPI flash, some 40
 * times slower than from the cache, and a sweep of every d at N = 1 alone took up to an hour. There the cache-off
 * sweep is at N = 1 and takes every OFF_STEP-th d; its first d moves on by one from case to case among the cases of
 * the same call of main's (d_first below), so that together they stop that call at other cycles. With the cache on
 * the sweep is the other boards': N = 1, 10 and 100, every d. The result block's version word says it (2, and the
 * step in its high half). The largest latency with the cache off is then the largest over the d tried.
 *
 * The interrupts-off time: as kinds/pools-isr/main.c (the SysTick latency; the
 * reference without a lock calibrates it first, in the same image).
 */
#include <stdint.h>
#include <string.h>
#include "board.h"
#include "board_uart.h"   /* only for BOARD_SELECT_ADDR, on the board that has one (RP2350) */
#include "select.h"
VL_SELECT_DEFINE

#define LOGN 160            /* the callbacks of one trial: at most N + 2 */
#define EVN 1               /* the host's event list is a reading aid; none here */
#include "trial.h"

#ifndef TIMERS_ISR_ADAPTER
#error TIMERS_ISR_ADAPTER: the adapter of the configuration
#endif
#ifndef S1_CLASS
#error S1_CLASS, S2_CLASS: 0 within, 1 ours, 2 control, 3 outside, 4 not applicable (contract.c TARGETS)
#endif

#define RESULT_MAGIC 0x564C5431u   /* "VLT1" */
#if BOARD_ID == 6u                 /* the Raspberry Pi Pico 2: the thinned sweep with the cache off */
#define OFF_STEP 11u               /* odd: every 11th d */
#define RESULT_VERSION (2u | OFF_STEP << 16)
#else
#define RESULT_VERSION 1u
#endif
#define SWEEP_TAIL 16u
#define SWEEP_DMAX 65536u
#define COV_WORDS 2048u            /* 128 KB of code, a bit per halfword */
#define LAT_OK 0x10000u
#define HANG_CYCLES 0xFFFFFFu      /* the hang guard: SysTick's longest one-shot */
#define SMOKE_MODE 0x53u           /* "S": the run number's low byte for a smoke */

extern const timer_adapter adapter_ref;           /* the calibration of the latency: never masks */
extern const timer_adapter TIMERS_ISR_ADAPTER;

static const unsigned NS[3] = { 1, 10, 100 };

/* ---- the result block (the host reads it over the debug port) ---- */
struct scen_res {
    uint32_t trials, inside, before, after;  /* trials; the interrupt during, before, after main's call */
    uint32_t faults[NF];                     /* per fault code (trial.h) */
    uint32_t first_fault, first_case, first_d;   /* first_case: n index << 16 | main op << 12 | where << 8 | iop << 4 | iwhere */
    uint32_t lat_min, lat_max, lat_max_case, lat_max_d, lat_n;
};
struct results {
    uint32_t magic, version, done, clock_hz, board_id, image_base, nonce, faults_total;
    uint32_t s1_class, s2_class, width, n_max;   /* n_max: the largest N swept (1 in a smoke); with OFF_STEP, with the cache on */
    struct scen_res r[2][2];                 /* [cache off, on][S1, S2] */
    uint32_t cal_lat_min[2], cal_lat_n[2];   /* the reference's smallest latency, per cache state */
    uint32_t cov_outside;
    uint32_t cov[COV_WORDS];
};
__attribute__((section(".results")))
volatile struct results results;

static inline uint32_t get_primask(void)
{
    uint32_t p;
    __asm volatile("mrs %0, primask" : "=r"(p));
    return p;
}

/* ---- abort and a failed assert (the adapters' stand-ins for kernel functions, the libraries' asserts): an
 * undefined instruction, so a HardFault, so a failed trial ("a crash"), as a signal is on the host ---- */
void abort(void)
{
    __asm volatile("udf #0");
    for (;;) {}
}
void __assert_func(const char *file, int line, const char *fn, const char *expr)
{
    (void)file; (void)line; (void)fn; (void)expr;
    abort();
}

/* ---- interrupts off: PRIMASK ---- */
unsigned timer_irq_disable(void)
{
    uint32_t was = get_primask();
    __asm volatile("cpsid i" ::: "memory");
    masked = 1;
    return (unsigned)was;
}
void timer_irq_restore(unsigned was)
{
    masked = was;
    __asm volatile("" ::: "memory");
    if (!was) __asm volatile("cpsie i" ::: "memory");
}

/* ---- SysTick as a one-shot ---- */
#define SYST_CSR (*(volatile uint32_t *)0xE000E010u)
#define SYST_RVR (*(volatile uint32_t *)0xE000E014u)
#define SYST_CVR (*(volatile uint32_t *)0xE000E018u)
#define ICSR     (*(volatile uint32_t *)0xE000ED04u)
#define PENDSTCLR (1u << 25)
static inline void systick_stop(void)
{
    SYST_CSR = 0;
    __asm volatile("dsb" ::: "memory");
    ICSR = PENDSTCLR;
    __asm volatile("dsb\n isb" ::: "memory");
}
static inline void systick_arm(uint32_t d)
{
    systick_stop();
    SYST_RVR = d;
    SYST_CVR = 0;
    SYST_CSR = 7u;                         /* core clock, interrupt, enable */
}

static volatile uint32_t phase;   /* 0 before main's call, 1 during, 2 after */
static volatile uint32_t fired_phase, lat, guard_on;
static uintptr_t cov_base;
static int cov_on;
static unsigned n_count = 3;      /* how many of NS are swept: 1 in a smoke */
#ifdef OFF_STEP
static uint32_t d_first = 1, d_step = 1;   /* the sweep's first d and its step: 1 and 1 but with the cache off */
#else
#define d_first 1u
#define d_step 1u
#endif

/* ---- a crash or a hang ends the trial, as on the host ---- */
/* GCC's own setjmp and longjmp: newlib's carry an exception table that pulls in the unwinder */
static void *crash_env[5];
static volatile int crash_armed, crash_kind;
__attribute__((used, noreturn)) static void crashed(void)
{
    __asm volatile("cpsie i" ::: "memory");
    masked = 0;
    __builtin_longjmp(crash_env, 1);
}
/* The handlers return, through the exception frame, to crashed() in thread mode.
 * - A fault in thread mode (EXC_RETURN 0xFFFFFFF9): the fault's own frame gets crashed() as its PC.
 * - A fault in the interrupt's own call (in the SysTick handler: EXC_RETURN 0xFFFFFFF1): the fault returns to
 *   isr_unwind() in the SysTick handler, which gives the SysTick frame (isr_frame, saved at its entry) crashed()
 *   as its PC and returns from SysTick: so both exceptions end.
 * The xPSR written keeps the stacked alignment bit (9), which says how the frame was padded, and, for a return to
 * the handler, its exception number. A fault outside a trial stops the image (the host sees done 0). On the cores
 * that have them (not the Cortex-M0+), the fault status registers are cleared, so that a later fault is its own. */
static uint32_t *volatile isr_frame;
__attribute__((naked, used)) static void isr_unwind(void)
{
    __asm volatile(".syntax unified\n"
                   "ldr r0, =isr_frame\n"
                   "ldr r0, [r0]\n"
                   "mov sp, r0\n"
                   "ldr r1, =crashed\n"
                   "movs r3, #1\n"
                   "bics r1, r3\n"            /* a stacked PC has bit 0 clear */
                   "str r1, [r0, #24]\n"
                   "ldr r2, [r0, #28]\n"
                   "ldr r3, =0x200\n"
                   "ands r2, r3\n"
                   "ldr r3, =0x01000000\n"
                   "orrs r2, r3\n"
                   "str r2, [r0, #28]\n"
                   "ldr r0, =0xFFFFFFF9\n"
                   "bx  r0\n"
                   ".ltorg\n");
}
__attribute__((used)) void crash_return(uint32_t *frame, int kind, uint32_t exc_return)
{
    if (!crash_armed) for (;;) {}
#if __ARM_ARCH >= 7
    *(volatile uint32_t *)0xE000ED28u = *(volatile uint32_t *)0xE000ED28u;   /* CFSR: write 1 to clear */
    *(volatile uint32_t *)0xE000ED2Cu = *(volatile uint32_t *)0xE000ED2Cu;   /* HFSR */
#endif
    crash_armed = 0;
    crash_kind = kind;
    if ((exc_return & 0xFu) == 0x9u) {          /* from thread mode */
        frame[6] = (uint32_t)(uintptr_t)&crashed & ~1u;   /* a stacked PC has bit 0 clear */
        frame[7] = (frame[7] & 0x200u) | 1u << 24;
    } else if ((exc_return & 0xFu) == 0x1u && in_isr && isr_frame) {   /* from the interrupt's call */
        frame[6] = (uint32_t)(uintptr_t)&isr_unwind & ~1u;
        frame[7] = (frame[7] & 0x3FFu) | 1u << 24;
    } else {
        for (;;) {}
    }
}
__attribute__((naked)) void Fault_Handler(void)
{
    __asm volatile("mrs r0, msp\n"
                   "movs r1, #1\n"
                   "mov r2, lr\n"
                   "ldr r3, =crash_return\n"
                   "bx  r3\n"
                   ".ltorg\n");
}

/* The board's vector table (firmware/common/<board>/startup.c, not changed) names Default_Handler for the faults.
 * The image copies the table into RAM, puts Fault_Handler at HardFault (and MemManage, BusFault, UsageFault where the
 * core has them) and points VTOR at the copy. VT_WORDS covers the 16 system vectors and the first interrupts (the
 * NUCLEO-H723ZG's table has 166 entries: the rest are not copied); only SysTick and the faults are used, all among
 * the first 16, and no interrupt is enabled. */
#define VT_WORDS 128u
__attribute__((aligned(512))) static uint32_t vt_ram[VT_WORDS];
static void vectors_to_ram(void)
{
    const uint32_t *vt = (const uint32_t *)(uintptr_t)*(volatile uint32_t *)0xE000ED08u;
    for (unsigned i = 0; i < VT_WORDS; i++) vt_ram[i] = vt[i];
    vt_ram[3] = (uint32_t)(uintptr_t)&Fault_Handler;
#if __ARM_ARCH >= 7
    vt_ram[4] = vt_ram[5] = vt_ram[6] = (uint32_t)(uintptr_t)&Fault_Handler;
#endif
    __asm volatile("dsb" ::: "memory");
    *(volatile uint32_t *)0xE000ED08u = (uint32_t)(uintptr_t)vt_ram;
    __asm volatile("dsb\n isb" ::: "memory");
}

__attribute__((used)) void isr_sweep(uint32_t *frame, uint32_t exc_return)
{
    uint32_t v = SYST_CVR;                 /* first: the cycles since the count ran out */
    uint32_t rvr = SYST_RVR;
    systick_stop();
    if (guard_on) {                        /* the hang guard: main's call did not return */
        guard_on = 0;
        crash_return(frame, 2, exc_return);
        return;
    }
    if (fired) return;                     /* defensive: one interrupt per trial */
    isr_frame = frame;
    lat = rvr == 0xFFFFFFu ? 0xFFFFFFu - v : 0xFFFFFFFFu;
    fired_phase = phase;
    if (fired_phase == 1 && cov_on) {
        uintptr_t off = ((frame[6] & ~1u) - cov_base) >> 1;
        if (off < COV_WORDS * 32u) results.cov[off >> 5] |= 1u << (off & 31u);
        else results.cov_outside++;
    }
    if (s1_mode) {
        tick();
        if (!vt_pending) {                 /* the tick reached no compare: no interrupt */
            fired = 1;
            guard_on = 1;
            systick_arm(HANG_CYCLES);
            return;
        }
    }
    in_isr = 1;
    pass_no++;
    iop.rc = call(iop.op, iop.id, iop.delay);
    if (get_primask()) masked_after_isr = 1;
    pass_no++;
    fired = 1;
    in_isr = 0;
    guard_on = 1;                          /* from here a call that does not return is a hang (HANG_CYCLES) */
    systick_arm(HANG_CYCLES);
}
__attribute__((naked)) void SysTick_Handler(void)
{
    __asm volatile("mrs r0, msp\n"
                   "mov r1, lr\n"
                   "ldr r2, =isr_sweep\n"
                   "bx  r2\n"
                   ".ltorg\n");
}

/* ---- one trial: d = 0 is main's call alone ---- */
static enum fault trial(uint64_t base, unsigned n, int s1, uint32_t d)
{
    s1_mode = s1;
    if (__builtin_setjmp(crash_env)) {
        int k = crash_kind;
        systick_stop();
        guard_on = 0; in_isr = 0; masked = 0;
        if (!fired) fired_phase = phase;
        return k == 2 ? V_HANG : V_CRASH;
    }
    crash_armed = 1;
    uint64_t t_call = case_begin(base, n, s1);
    fired = 0; phase = 0; masked_after_isr = masked_after_main = 0; fired_phase = 2; isr_frame = 0;
    if (d) {
        systick_arm(d);
        while (SYST_CVR == 0 && !fired) {}     /* the count has started (or run out already, for a small d) */
        SYST_RVR = 0xFFFFFFu;
    }
    phase = 1;
    __asm volatile("" ::: "memory");
    mop.rc = call(mop.op, mop.id, mop.delay);
    __asm volatile("" ::: "memory");
    phase = 2;
    if (get_primask()) masked_after_main = 1;
    if (d) {
        for (uint32_t g = 0; !fired && g < 4u * SWEEP_DMAX; g++) {}
        if (!fired) { systick_stop(); fired_phase = 2; lat = 0xFFFFFFFFu; }
    } else {
        fired = 0;                             /* main's call alone: no interrupt */
    }
    guard_on = 1;                              /* the services: a hang there is a failed trial too */
    systick_arm(HANG_CYCLES);
    case_finish(t_call, s1 && d ? t_call + 1 : t_call);
    systick_stop();
    guard_on = 0;
    crash_armed = 0;
    return verdict();
}

static uint32_t case_code(unsigned ni, enum op mo, unsigned w, enum op io, unsigned iw)
{
    return (uint32_t)ni << 16 | (uint32_t)mo << 12 | w << 8 | (uint32_t)io << 4 | iw;
}

static void run_case(volatile struct scen_res *c, uint64_t base, unsigned ni, int s1, enum op mo, unsigned w,
                     enum op io, unsigned iw)
{
    unsigned n = NS[ni];
    uint32_t cs = case_code(ni, mo, w, io, iw);
    case_ops(n, s1, mo, w, io, iw);
#ifdef OFF_STEP
    /* S2: 12 cases share a call of main's (two bases, six calls of the interrupt's), S1: two */
    d_first = d_step == 1 ? 1 : 1 + (s1 ? (base ? 5u : 0u) : (base ? 6u : 0u) + (io == OP_STOP ? 3u : 0u) + iw) % d_step;
#endif
    enum fault f = trial(base, n, s1, 0);       /* main's call alone first, as the host check */
    if (f != V_OK) {
        if (c->faults[f]++ == 0 && !c->first_fault) { c->first_fault = f; c->first_case = cs; c->first_d = 0; }
        results.faults_total++;
        return;
    }
    for (uint32_t d = d_first, tail = 0; d <= SWEEP_DMAX && tail < SWEEP_TAIL; d += d_step) {
        f = trial(base, n, s1, d);
        c->trials++;
        uint32_t ph = fired_phase;
        if (ph == 0) c->before++;
        else if (ph == 1) c->inside++;
        else c->after++;
        tail = ph == 2 ? tail + 1 : 0;
        if (ph == 1 && lat < LAT_OK) {
            c->lat_n++;
            if (lat < c->lat_min) c->lat_min = lat;
            if (lat > c->lat_max) { c->lat_max = lat; c->lat_max_case = cs; c->lat_max_d = d; }
        }
        if (f != V_OK) {
            if (c->faults[f]++ == 0 && !c->first_fault) { c->first_fault = f; c->first_case = cs; c->first_d = d; }
            results.faults_total++;
        }
    }
}

/* the cases of contract.c main(), for one scenario: the two bases (below 64 bits, the second just before the top,
 * so the due times wrap), N = 1, 10, 100, main's start or stop at each place, the interrupt's call at each place */
static void sweep_scen(volatile struct scen_res *c, int s1)
{
    uint64_t bases[2] = { 0, vt_width >= 64 ? 0 : vt_mask + 1 - 5 };
    int nb = vt_width >= 64 ? 1 : 2;
    c->lat_min = 0xFFFFFFFFu;
    cov_on = 1;
    for (int b = 0; b < nb; b++)
        for (unsigned ni = 0; ni < n_count; ni++)
            for (int mo = OP_START; mo <= OP_STOP; mo++)
                for (unsigned w = 0; w < 3; w++) {
                    if (mo == OP_STOP && !ad->stop) continue;   /* a library with no stop */
                    if (s1) run_case(c, bases[b], ni, 1, (enum op)mo, w, OP_EXPIRE, 0);
                    else
                        for (int io = OP_START; io <= OP_STOP; io++)
                            for (unsigned iw = 0; iw < 3; iw++)
                                if (io != OP_STOP || ad->stop) run_case(c, bases[b], ni, 0, (enum op)mo, w, (enum op)io, iw);
                }
}

/* The latency with interrupts never off: the reference without a lock, 10 pending, main's start in the middle and
 * the interrupt's start (S2); only the latencies count (the reference is a control and may fault here). */
static void calibrate(int cache)
{
    uint32_t mn = 0xFFFFFFFFu, n = 0;
    cov_on = 0;
    case_ops(10, 0, OP_START, 1, OP_START, 1);
    for (uint32_t d = 1, tail = 0; d <= SWEEP_DMAX && tail < SWEEP_TAIL; d++) {
        (void)trial(0, 10, 0, d);
        tail = fired_phase == 2 ? tail + 1 : 0;
        if (fired_phase == 1 && lat < LAT_OK) { n++; if (lat < mn) mn = lat; }
    }
    results.cal_lat_min[cache] = mn;
    results.cal_lat_n[cache] = n;
}

static void use(const timer_adapter *a)
{
    ad = a;
    vt_width = a->width;
    vt_mask = vt_width >= 64 ? ~0ull : (1ull << vt_width) - 1;
}

int main(void)
{
    board_init();
    memset((void *)&results, 0, sizeof results);
    results.magic = RESULT_MAGIC;
    results.version = RESULT_VERSION;
    results.clock_hz = board_clock_hz();
    results.board_id = BOARD_ID;
    results.image_base = *(volatile uint32_t *)0xE000ED08u;   /* VTOR */
    results.nonce = SEL[3];
    results.s1_class = S1_CLASS;
    results.s2_class = S2_CLASS;
    results.width = TIMERS_ISR_ADAPTER.width;
    if ((results.nonce & 0xFFu) == SMOKE_MODE) n_count = 1;
    results.n_max = NS[n_count - 1];
    cov_base = results.image_base;
    vectors_to_ram();
    for (int cache = 0; cache < 2; cache++) {
        board_cache(cache);
        use(&adapter_ref);
        calibrate(cache);
        use(&TIMERS_ISR_ADAPTER);
#ifdef OFF_STEP
        unsigned n_all = n_count;
        if (!cache) { n_count = 1; d_step = OFF_STEP; }
#endif
        if (S1_CLASS != 4) sweep_scen(&results.r[cache][0], 1);
        if (S2_CLASS != 4) sweep_scen(&results.r[cache][1], 0);
#ifdef OFF_STEP
        n_count = n_all; d_step = 1;
#endif
    }
    results.done = 1;
    board_idle();
    return 0;
}
