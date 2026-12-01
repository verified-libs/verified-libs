/* The board image of the Protocol Buffers kind (lab/plans/2026-11-29-protobuf-kind.md, sections 5 and 7): one
 * configuration (BENCH_CODEC, a pb_codec of ../codec.h) and our reference (pb_ref, ../ref_codec.c) as the baseline,
 * in one context, each call timed by the board's time_call() (firmware/common/<board>/board.h, unchanged), as the
 * timers kind's cost image (kinds/timers/bench/onemain.c) does it. No interrupt is enabled.
 *
 * For the reference and then the configuration, each on the messages it supports (and the run asks for):
 *   1. cycles: the timed value set of each message (vectors.h vl_timed), RUNS calls of each operation with the cache
 *      off, then on:
 *        op 0  encode, from the library's form already filled (load() once before, untimed)
 *        op 1  decode, then read every field once (decode + read_all in one timed call), from the input in RAM
 *      A call whose result is wrong (an error, or read_all's checksum not the reference's) counts in timed_err.
 *      The checksum is the boards' (bsum.c vl_bsum: the canonical text's fields as fixed-width bytes, not the text).
 *   2. the host tests' four sets, untimed, cache on (vectors.h): each valid case decoded (its checksum) and encoded
 *      (our reference decodes the bytes, its checksum), each accept case decoded, each malformed and capacity case
 *      decoded; a bit per case (valid: differs; accept: differs; malformed, capacity: accepted). The board's
 *      verdicts are judged against the host's (step A) by the records tool.
 *   3. the read check (section 7): the case's input with VL_MARKER_LEN bytes of VL_MARKER_BYTE right behind it,
 *      decoded with its own length: 0 refused, 1 accepted without the marker in the values, 2 the marker read (a read
 *      past the input).
 *   4. the stack: each operation of the timed set once on a painted stack of our own (../stackpaint.h), the null
 *      codec's depth for the same call subtracted (null_stack in the header).
 * The guards: 16 bytes before and after every RAM input section of the image (the slot linker script that
 * bench/onepb.py writes: __vl_guards_start to __vl_guards_end, the address of each), painted at start; checked
 * after every call of 2 and 3 and after each batch of 1 and 4. A broken guard counts in guard_broken (the first:
 * its index << 16 | the library << 8 | the phase).
 *
 * The smoke (the run number's low byte, SEL[3]: SMOKE_MODE, as the timers kind's): M1 and M2 and RUNS_SMOKE calls, so
 * that every step is tried, shrunk, the controls' too (the read check and control 2's fifth Point are Config cases);
 * the header says which (msgs, runs).
 *
 * In a bundle (bench/onepb.py, the slots of ../slots.txt): the boot stub of version 2 starts the image the host
 * named; the image records the address it runs from (VTOR) and the host's run number. The placement bytes
 * (BENCH_PLACE) lie between the fixed part and the configuration's code, FAR bytes (BENCH_SHIFT) between that and the
 * library objects (onepb.py LAYOUT). */
#include <stdint.h>
#include <string.h>
#ifndef VL_HOST_RUN
#include "board.h"
#include "board_uart.h"   /* only for BOARD_SELECT_ADDR, on the board that has one (RP2350) */
#include "select.h"
#else
#include "host_board.h"   /* the host run of this file (bench/hostrun.sh): the sets' verdicts, no board */
#endif
#include "codec.h"
#include "bsum.h"
#include "stackpaint.h"
#include "vectors.h"
VL_SELECT_DEFINE

#ifndef BENCH_CODEC
#error BENCH_CODEC: the pb_codec of the configuration
#endif
#define RUNS 256u
#define RUNS_SMOKE 16u
#define SMOKE_MODE 0x53u           /* "S": the run number's low byte for a smoke */
#define NMSG 7u
#define NOPS 2u
#define IOBUF 512u                 /* the input and output buffers (the largest case is under 400 bytes) */
#define STACK_WORDS 1024u          /* the painted stack: 4 KB */
#define GUARD_WORDS 4u
#define GUARD_PAINT 0x47A4D5E1u

#define RESULT_MAGIC 0x564C5042u   /* "VLPB" */
#define RESULT_VERSION 1u

struct stat { uint32_t min, max, sum, first, count; };
struct libres {
    struct stat s[2][NMSG][NOPS];  /* [cache][message][operation]: cycles */
    uint32_t timed_err[2];         /* per cache state: timed calls with a wrong result */
    uint32_t first_err;            /* cache << 16 | message << 8 | operation of the first, + 1 (0: none) */
    uint32_t enc_len[NMSG];        /* the timed set's encoded bytes */
    uint32_t stack[NMSG][NOPS];    /* bytes, the null codec's subtracted; 0xFFFFFFFF: ran to the end of the stack */
    uint32_t valid_dec[2], valid_enc[2], accept[1], malformed[3], capacity[1];   /* bits per case */
    uint32_t readcheck;
    uint32_t guard_broken, guard_first;
};
struct results {
    uint32_t magic, version, done, clock_hz, runs, msgs, supported, nlibs;
    uint32_t n_valid, n_accept, n_malformed, n_capacity, n_guards;
    struct libres lib[2];          /* 0 the reference (baseline), 1 the configuration */
    uint32_t null_stack[NMSG][NOPS];
    uint32_t dwt_stalls, board_id, read_overhead, empty_call_min;
    uint32_t image_base;           /* the vector table this image runs from (VTOR, set by the boot stub) */
    uint32_t nonce;                /* the fourth selection word: the host's number for this start */
};
__attribute__((section(".results")))
volatile struct results results;

#define BENCH_HARNESS __attribute__((noinline, aligned(32), section(".text.bench_harness")))
#ifndef BOARD_VTOR
#define BOARD_VTOR() (*(volatile uint32_t *)0xE000ED08u)
#endif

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

/* ---- abort and a failed assert (a library's assert, a Rust panic handler that aborts): the image stops, done
 * stays 0, and the host sees it ---- */
#ifndef VL_HOST_RUN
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
#endif

extern const pb_codec pb_ref, pb_null, BENCH_CODEC;
extern const uint32_t __vl_guards_start[], __vl_guards_end[];   /* the slot linker script's table */

static const pb_codec *cod;
static uint8_t inbuf[IOBUF + VL_MARKER_LEN], outbuf[IOBUF];
static vl_values vals, readv;
static size_t out_len;
static uint32_t paint_stack[STACK_WORDS] __attribute__((aligned(8)));
static uint32_t msgs = (1u << NMSG) - 1, runs = RUNS;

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

/* ---- the guards ---- */
static void guards_paint(void)
{
    for (const uint32_t *g = __vl_guards_start; g < __vl_guards_end; g++)
        for (unsigned k = 0; k < GUARD_WORDS; k++) ((volatile uint32_t *)*g)[k] = GUARD_PAINT ^ (uint32_t)(g - __vl_guards_start);
}
static void guards_check(volatile struct libres *r, unsigned lib, unsigned phase)
{
    for (const uint32_t *g = __vl_guards_start; g < __vl_guards_end; g++) {
        uint32_t want = GUARD_PAINT ^ (uint32_t)(g - __vl_guards_start);
        for (unsigned k = 0; k < GUARD_WORDS; k++)
            if (((volatile uint32_t *)*g)[k] != want) {
                if (r->guard_broken++ == 0) r->guard_first = (uint32_t)(g - __vl_guards_start) << 16 | lib << 8 | phase;
                ((volatile uint32_t *)*g)[k] = want;   /* painted again, so the next break is seen apart */
            }
    }
}

/* ---- the timed operations: time_call(op, message, length) ---- */
static uint32_t op_encode(uintptr_t msg, uintptr_t unused)
{
    (void)unused;
    return (uint32_t)cod->encode((unsigned)msg, outbuf, IOBUF, &out_len);
}
static uint32_t op_decode(uintptr_t msg, uintptr_t len)
{
    uint32_t rc = (uint32_t)cod->decode((unsigned)msg, inbuf, (size_t)len);
    cod->read_all((unsigned)msg, &readv);
    return rc;
}

static void put_input(const vl_case *c)
{
    memcpy(inbuf, c->bytes, c->len);
}
/* A case's values: our reference's decode of its bytes, as the host tests' encode takes them (vectors_check.c checks that
 * they are the reference's values, byte for byte). Untimed; our reference's own form is overwritten. */
static int load_values(const vl_case *c)
{
    memset(&vals, 0, sizeof vals);
    if (pb_ref.decode(c->msg, c->bytes, c->len)) return 1;
    pb_ref.read_all(c->msg, &vals);
    return cod->load(c->msg, &vals);
}
/* Our reference's checksum of bytes that the configuration wrote (the encode check). */
static uint32_t ref_sum(unsigned msg, const uint8_t *b, size_t n)
{
    if (pb_ref.decode(msg, b, n)) return 0;
    memset(&readv, 0, sizeof readv);
    pb_ref.read_all(msg, &readv);
    return vl_bsum(msg, &readv);
}

BENCH_HARNESS static void cycles(volatile struct libres *r, int cache)
{
    for (unsigned t = 0; t < vl_n_timed; t++) {
        const vl_case *c = &vl_timed[t];
        unsigned m = c->msg;
        if (!(msgs & cod->supported & (1u << m))) continue;
        for (unsigned op = 0; op < NOPS; op++) {
            uint32_t bad = 0;
            if (op == 0) { if (load_values(c)) bad = 1; }
            else put_input(c);
            for (uint32_t i = 0; i < runs && !bad; i++) {
                uint32_t ret;
                memset(&readv, 0, sizeof readv);
                uint32_t cyc = time_call(op == 0 ? op_encode : op_decode, m, c->len, &ret);
                stat_add(&r->s[cache][m][op], cyc);
                if (ret) bad = 1;
                else if (op == 1 && vl_bsum(m, &readv) != c->sum) bad = 1;
                else if (op == 0 && i == 0) {
                    r->enc_len[m] = (uint32_t)out_len;
                    if (ref_sum(m, outbuf, out_len) != c->sum) bad = 1;
                }
            }
            if (bad) {
                if (!r->first_err) r->first_err = ((uint32_t)cache << 16 | m << 8 | op) + 1;
                r->timed_err[cache]++;
            }
            guards_check(r, cod == &pb_ref ? 0 : 1, 1);
        }
    }
}

static void setbit(volatile uint32_t *w, unsigned i) { w[i / 32] |= 1u << (i % 32); }

BENCH_HARNESS static void sets(volatile struct libres *r, unsigned lib)
{
    for (unsigned i = 0; i < vl_n_valid; i++) {
        const vl_case *c = &vl_valid[i];
        if (!(msgs & cod->supported & (1u << c->msg))) continue;
        put_input(c);
        memset(&readv, 0, sizeof readv);
        if (cod->decode(c->msg, inbuf, c->len)) setbit(r->valid_dec, i);
        else { cod->read_all(c->msg, &readv); if (vl_bsum(c->msg, &readv) != c->sum) setbit(r->valid_dec, i); }
        guards_check(r, lib, 2);
        if (load_values(c) || cod->encode(c->msg, outbuf, IOBUF, &out_len) || ref_sum(c->msg, outbuf, out_len) != c->sum)
            setbit(r->valid_enc, i);
        guards_check(r, lib, 3);
    }
    for (unsigned i = 0; i < vl_n_accept; i++) {
        const vl_case *c = &vl_accept[i];
        if (!(msgs & cod->supported & (1u << c->msg))) continue;
        put_input(c);
        memset(&readv, 0, sizeof readv);
        if (cod->decode(c->msg, inbuf, c->len)) setbit(r->accept, i);
        else { cod->read_all(c->msg, &readv); if (vl_bsum(c->msg, &readv) != c->sum) setbit(r->accept, i); }
        guards_check(r, lib, 4);
    }
    for (unsigned i = 0; i < vl_n_malformed; i++) {
        const vl_case *c = &vl_malformed[i];
        if (!(msgs & cod->supported & (1u << c->msg))) continue;
        put_input(c);
        if (cod->decode(c->msg, inbuf, c->len) == 0) setbit(r->malformed, i);
        guards_check(r, lib, 5);
    }
    for (unsigned i = 0; i < vl_n_capacity; i++) {
        const vl_case *c = &vl_capacity[i];
        if (!(msgs & cod->supported & (1u << c->msg))) continue;
        put_input(c);
        if (cod->decode(c->msg, inbuf, c->len) == 0) setbit(r->capacity, i);
        guards_check(r, lib, 6);
    }
    if (msgs & cod->supported & (1u << vl_readcheck.msg)) {
        put_input(&vl_readcheck);
        memset(inbuf + vl_readcheck.len, VL_MARKER_BYTE, VL_MARKER_LEN);
        memset(&readv, 0, sizeof readv);
        if (cod->decode(vl_readcheck.msg, inbuf, vl_readcheck.len)) r->readcheck = 0;
        else {
            cod->read_all(vl_readcheck.msg, &readv);
            r->readcheck = memchr(readv.config.name.s, VL_MARKER_BYTE, readv.config.name.len) ? 2u : 1u;
        }
        guards_check(r, lib, 7);
    }
}

/* ---- the stack ---- */
struct stack_arg { unsigned msg, op; size_t len; };
static void stack_fn(void *p)
{
    const struct stack_arg *a = p;
    if (a->op == 0) (void)op_encode(a->msg, 0);
    else (void)op_decode(a->msg, a->len);
}
BENCH_HARNESS static void stack_of(const pb_codec *c, volatile uint32_t out[NMSG][NOPS])
{
    cod = c;
    for (unsigned t = 0; t < vl_n_timed; t++) {
        const vl_case *v = &vl_timed[t];
        unsigned m = v->msg;
        if (!(msgs & c->supported & (1u << m))) continue;
        for (unsigned op = 0; op < NOPS; op++) {
            struct stack_arg a = { m, op, v->len };
            if (op == 0) (void)load_values(v);
            else put_input(v);
            uint32_t d = vl_stack_run(stack_fn, &a, paint_stack, STACK_WORDS);
            out[m][op] = d >= STACK_WORDS * 4u ? 0xFFFFFFFFu : d;
        }
    }
}

BENCH_HARNESS static void run_lib(const pb_codec *c, unsigned lib)
{
    volatile struct libres *r = &results.lib[lib];
    cod = c;
    board_cache(0);
    cycles(r, 0);
    board_cache(1);
    cycles(r, 1);
    sets(r, lib);
    stack_of(c, r->stack);
    for (unsigned m = 0; m < NMSG; m++)
        for (unsigned op = 0; op < NOPS; op++)
            if (r->stack[m][op] != 0xFFFFFFFFu && results.null_stack[m][op] != 0xFFFFFFFFu && r->stack[m][op])
                r->stack[m][op] -= results.null_stack[m][op];
    guards_check(r, lib, 8);
}

int main(void)
{
    board_init();
    memset((void *)&results, 0, sizeof results);
    if (vl_n_valid > 32u * 2 || vl_n_accept > 32u || vl_n_malformed > 32u * 3 || vl_n_capacity > 32u
        || vl_n_timed > NMSG)
        abort();   /* a set past its bits in struct libres: done stays 0 */
    guards_paint();
    results.magic = RESULT_MAGIC;
    results.version = RESULT_VERSION;
    results.clock_hz = board_clock_hz();
    if ((SEL[3] & 0xFFu) == SMOKE_MODE) { msgs = 1u << VL_READING | 1u << VL_CONFIG; runs = RUNS_SMOKE; }
    results.runs = runs;
    results.msgs = msgs;
    results.supported = BENCH_CODEC.supported;
    results.nlibs = 2;
    results.n_valid = vl_n_valid;
    results.n_accept = vl_n_accept;
    results.n_malformed = vl_n_malformed;
    results.n_capacity = vl_n_capacity;
    results.n_guards = (uint32_t)(__vl_guards_end - __vl_guards_start);
    results.board_id = BOARD_ID;
    results.read_overhead = BOARD_READ_OVERHEAD;
    results.dwt_stalls = board_counter_running() ? 0u : 0xFFFFFFFFu;
    results.image_base = BOARD_VTOR();   /* VTOR */
    results.nonce = SEL[3];
    results.empty_call_min = empty_call_min();
    board_cache(1);
    stack_of(&pb_null, results.null_stack);
    run_lib(&pb_ref, 0);
    run_lib(&BENCH_CODEC, 1);
    results.done = 1;
#ifdef VL_HOST_RUN
    host_dump((const volatile uint32_t *)&results, sizeof results / 4);
#endif
    board_idle();
    return 0;
}
