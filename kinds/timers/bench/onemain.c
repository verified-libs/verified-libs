/* The board image of the timers kind's cost series in one context (lab/plans/2026-11-28-timers-cost.md, section 1;
 * the postponed step 2.2 of lab/plans/2026-11-28-timers-step2-boards.md): one configuration (BENCH_TIMER, an
 * adapter of ../timer.h) and the reference (adapter_ref, ../adapter_ref.c compiled as ref_timer.o into the fixed
 * part) as the baseline, each call timed by the board's time_call() (firmware/common/<board>/board.h, unchanged),
 * as the pools kind's image (kinds/pools/bench/main.c) does it. One context: no interrupt is enabled.
 *
 * The time source, the start state and the verdict are the concurrency check's (../trial.h), so a timed call is
 * judged by the same code as a trial there: case_begin (N alarms pending, alarm i due at base + 10 (i + 1)), the
 * call, case_finish (the services, then the count past every due time), verdict(). A verdict that is not V_OK
 * counts in errors (the record must have 0).
 *
 * Operations (OPS), each RUNS times per N (1, 10, 100) and cache state, a new start state for every call:
 *   0..2  start: the new alarm due first, in the middle, last (trial.h case_ops)
 *   3..5  stop: of the first, the middle, the last alarm
 *   6     expire with nothing due: a periodic tick only (the library's tick with no alarm due)
 *   7     expire with one due: the timer interrupt's handler with the first alarm due (the count at its due
 *         time), called with the interrupt not taken; for a periodic tick, the tick that reaches it
 *   8     poll with nothing due (the main-loop configurations)
 *   9     poll with one due (the count at the first alarm's due time; for a periodic tick the ticks to it ran)
 * An operation the configuration does not have (no stop, no expire, no poll, not periodic) is left at count 0.
 * Before the expiry is timed, the interrupt's pending bit and a reached compare are cleared, as taking the
 * interrupt does (trial.h call()); that is outside the timed window.
 *
 * The smoke (the host's choice, in the low byte of the run number, SEL[3]: SMOKE_MODE, as the concurrency image's):
 * N = 1 only and RUNS_SMOKE calls per case, so that every step of a run is tried, shrunk, before the series; the
 * header says which (n_count, runs).
 *
 * The Raspberry Pi Pico 2 (OFF_CALLS; tools-v1.21.51): with the cache off a case is OFF_CALLS calls, not RUNS. Its
 * code then comes from the QSPI flash, nearly all of a run's time went there, and in every record until then the
 * RUNS calls of a case with the cache off took the same number of cycles. With the cache on it is RUNS, as on the
 * other boards. The result block's version word says it (2, and the calls in its high half); the results' runs is
 * the number with the cache on.
 *
 * Every call is timed at the base 0. For a width below 64 bits each case is also run once, untimed, at the base
 * just below the wrap (as the concurrency check's second base), so the verdict covers C5 on the board; its errors
 * count the same.
 *
 * In a bundle (onetimer.py, the slots of ../slots.txt): the boot stub of version 2 starts the image the host named
 * in the selection words; the image records the address it runs from (VTOR) and the host's run number. The
 * placement bytes (BENCH_PLACE) lie between the fixed part and the adapter, FAR bytes (BENCH_SHIFT) between the
 * adapter and the library objects compiled apart (onetimer.py LAYOUT). */
#include <stdint.h>
#include <string.h>
#include "board.h"
#include "board_uart.h"   /* only for BOARD_SELECT_ADDR, on the board that has one (RP2350) */
#include "select.h"
VL_SELECT_DEFINE

#define LOGN 160            /* the callbacks of one call's case: at most N + 2 */
#define EVN 1               /* the host's event list is a reading aid; none here */
#include "trial.h"

#ifndef BENCH_TIMER
#error BENCH_TIMER: the adapter of the configuration
#endif
#define RUNS 256u
#define RUNS_SMOKE 16u
#define SMOKE_MODE 0x53u           /* "S": the run number's low byte for a smoke */
#define NN 3u
#define OPS 10u

#define RESULT_MAGIC 0x564C5443u   /* "VLTC" */
#if BOARD_ID == 6u                 /* the Raspberry Pi Pico 2: fewer calls per case with the cache off */
#define OFF_CALLS 16u
#define RESULT_VERSION (2u | OFF_CALLS << 16)
#else
#define RESULT_VERSION 1u
#endif

static const unsigned NS[NN] = { 1, 10, 100 };
static unsigned n_count = NN;
static uint32_t runs = RUNS;

struct stat { uint32_t min, max, sum, first, count; };
struct timeres {
    struct stat s[2][NN][OPS];     /* [cache][N][operation] */
    uint32_t errors[2];            /* per cache state: calls whose verdict was not V_OK */
    uint32_t first_error, first_case;   /* the fault code (trial.h) and cache << 16 | N index << 8 | operation */
};
struct results {
    uint32_t magic, version, done, clock_hz, runs, nn, ops, nlibs, width, periodic, has;   /* has: bit k, op k */
    uint32_t n_count;              /* how many of NS were run: NN, or 1 in a smoke */
    struct timeres lib[2];         /* 0 the reference (baseline), 1 the configuration */
    uint32_t dwt_stalls, board_id, read_overhead, empty_call_min;
    uint32_t image_base;           /* the vector table this image runs from (VTOR, set by the boot stub) */
    uint32_t nonce;                /* the fourth selection word: the host's number for this start */
};
__attribute__((section(".results")))
volatile struct results results;

#define BENCH_HARNESS __attribute__((noinline, aligned(32), section(".text.bench_harness")))

#ifndef BENCH_PLACE
#define BENCH_PLACE 0
#endif
#if BENCH_PLACE > 0
__attribute__((section(".bench_place"), used, aligned(1)))
static const uint8_t bench_place[BENCH_PLACE] = {0};
#endif
#ifndef BENCH_SHIFT
#define BENCH_SHIFT 0
#endif
#if BENCH_SHIFT > 0
__attribute__((section(".bench_shift"), used, aligned(1)))
static const uint8_t bench_shift[BENCH_SHIFT] = {0};
#endif

/* ---- abort and a failed assert (the adapters' stand-ins for kernel functions, the libraries' asserts): the
 * image stops, done stays 0, and the host sees it (one context: nothing to return to) ---- */
void abort(void)
{
    __asm volatile("cpsid i" ::: "memory");
    for (;;) {}
}
void __assert_func(const char *file, int line, const char *fn, const char *expr)
{
    (void)file; (void)line; (void)fn; (void)expr;
    abort();
}

/* ---- interrupts off: PRIMASK (no interrupt is enabled; the PRIMASK row pays for it as it would) ---- */
static inline uint32_t get_primask(void)
{
    uint32_t p;
    __asm volatile("mrs %0, primask" : "=r"(p));
    return p;
}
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
static void fire(void) {}

static uint32_t empty_op(uintptr_t a, uintptr_t b) { (void)a; (void)b; return 0; }

BENCH_HARNESS static uint32_t empty_call_min(void)
{
    uint32_t ret, m = 0xFFFFFFFFu;
    for (uint32_t i = 0; i < 64; i++) {
        uint32_t c = time_call(empty_op, 0, 0, &ret);
        if (c < m) m = c;
    }
    return m;
}

BENCH_HARNESS static void stat_add(volatile struct stat *s, uint32_t c)
{
    if (c == 0) results.dwt_stalls++;
    if (s->count == 0) { s->min = s->max = s->sum = s->first = c; s->count = 1; return; }
    if (c < s->min) s->min = c;
    if (c > s->max) s->max = c;
    s->sum += c;
    s->count++;
}

static unsigned has_op(const timer_adapter *a, unsigned k)
{
    if (k < 3) return 1;
    if (k < 6) return a->stop != 0;
    if (k == 6) return a->expire && a->periodic;
    if (k == 7) return a->expire != 0;
    return a->poll != 0;
}

/* One call of operation k at N = n from base: the start state, the call (timed into s, or untimed if s is 0), the
 * services and the verdict. Returns the fault code. */
BENCH_HARNESS static enum fault one(unsigned k, unsigned n, uint64_t base, volatile struct stat *s)
{
    uint32_t c, ret = 0;
    enum op mo = k < 3 ? OP_START : k < 6 ? OP_STOP : OP_NONE;
    case_ops(n, 0, mo, k % 3, OP_NONE, 0);
    uint64_t t_call = case_begin(base, n, 0);
    fired = 0; masked_after_isr = masked_after_main = 0;
    if (k == 6) {                                   /* a tick with nothing due */
        vt_count += 1;
    } else if (k == 7 || k == 9) {                  /* the count at the first alarm's due time */
        advance_to(base + 9);                       /* (a periodic tick: the ticks on the way ran) */
        vt_count = base + 10;
        if (ad->periodic && k == 9) { vt_pending = 0; ad->expire(); }   /* the tick that reaches it, then poll */
    }
    if (k == 6 || k == 7) {                         /* taking the interrupt clears its pending bit (trial.h call) */
        vt_pending = 0;
        if (armed_cmp && vt_count >= alarm_at) armed_cmp = 0;
    }
    rb_op f = k < 3 ? (rb_op)ad->start : k < 6 ? (rb_op)ad->stop : k < 8 ? (rb_op)ad->expire : (rb_op)ad->poll;
    uintptr_t a0 = mo != OP_NONE ? mop.id : 0, a1 = mo == OP_START ? mop.delay : 0;
    if (s) { c = time_call(f, a0, a1, &ret); stat_add(s, c); }
    else ret = f(a0, a1);
    mop.rc = (int)ret;
    if (get_primask()) masked_after_main = 1;
    t_call = mo != OP_NONE ? t_call : vt_count;
    case_finish(t_call, t_call);
    return verdict();
}

BENCH_HARNESS static void run_all(const timer_adapter *a, volatile struct timeres *r, int cache)
{
    ad = a;
    vt_width = a->width;
    vt_mask = vt_width >= 64 ? ~0ull : (1ull << vt_width) - 1;
    uint64_t wrap = vt_width >= 64 ? 0 : vt_mask + 1 - 5;
#ifdef OFF_CALLS
    const uint32_t calls = cache ? runs : OFF_CALLS;
#else
#define calls runs
#endif
    for (unsigned ni = 0; ni < n_count; ni++)
        for (unsigned k = 0; k < OPS; k++) {
            if (!has_op(a, k)) continue;
            for (uint32_t i = 0; i <= calls; i++) {
                int at_wrap = i == calls;
                if (at_wrap && vt_width >= 64) break;
                enum fault f = one(k, NS[ni], at_wrap ? wrap : 0, at_wrap ? 0 : &r->s[cache][ni][k]);
                if (f != V_OK) {
                    if (r->errors[0] + r->errors[1] == 0) { r->first_error = f; r->first_case = (uint32_t)cache << 16 | ni << 8 | k; }
                    r->errors[cache]++;
                }
            }
        }
}

extern const timer_adapter adapter_ref;
extern const timer_adapter BENCH_TIMER;

int main(void)
{
    board_init();
    memset((void *)&results, 0, sizeof results);
    results.magic = RESULT_MAGIC;
    results.version = RESULT_VERSION;
    results.clock_hz = board_clock_hz();
    if ((SEL[3] & 0xFFu) == SMOKE_MODE) { n_count = 1; runs = RUNS_SMOKE; }
    results.runs = runs;
    results.n_count = n_count;
    results.nn = NN;
    results.ops = OPS;
    results.nlibs = 2;
    results.width = BENCH_TIMER.width;
    results.periodic = (uint32_t)BENCH_TIMER.periodic;
    for (unsigned k = 0; k < OPS; k++) if (has_op(&BENCH_TIMER, k)) results.has |= 1u << k;
    results.board_id = BOARD_ID;
    results.read_overhead = BOARD_READ_OVERHEAD;
    results.dwt_stalls = board_counter_running() ? 0u : 0xFFFFFFFFu;
    results.image_base = *(volatile uint32_t *)0xE000ED08u;   /* VTOR */
    results.nonce = SEL[3];
    results.empty_call_min = empty_call_min();
    const timer_adapter *libs[2] = { &adapter_ref, &BENCH_TIMER };
    for (int l = 0; l < 2; l++) {
        board_cache(0);
        run_all(libs[l], &results.lib[l], 0);
        board_cache(1);
        run_all(libs[l], &results.lib[l], 1);
    }
    results.done = 1;
    board_idle();
    return 0;
}
