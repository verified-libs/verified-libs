/* The cryptographic-primitives kind's benchmark image (from the kind skeleton's bench/main.c): one configuration
 * (BENCH_ADAPTER) and our reference (adapter_ref) as the baseline, SHA-256, timed by the board's time_call()
 * (firmware/common/<board>/board.h, unchanged).
 *
 * 1. The board's known answers (kat.c): the five sets of bench/gen-vectors.py through the configuration, before
 *    anything is timed, with the cache on. Each set's fold (the SHA-256 of the library's digests, made by our
 *    reference, never by the library) goes into the result block; the host compares (kat_expected.json).
 * 2. The timed operations, for the reference and the configuration, the cache off and on, RUNS calls each:
 *      one:0, one:64, one:1024, one:4096         one-shot of that many bytes
 *      stream:4096/64, stream:4096/1             init, 4096 bytes in updates of 64 or 1, final, as one call
 *    One byte of the message changes between calls; every digest is compared with the reference's (untimed).
 * 3. The configuration's stack per operation (cache on, once, untimed): the stack below the caller is painted
 *    (STACK_PAINT bytes) and the deepest word the call changed is found.
 * The results are left in RAM at the start of .results (struct results), as in the other kinds' images; a fault
 * stops the image before "done" (the host reports it). In a bundle (onecrypto.py, the slots of ../slots.txt): the boot
 * stub of version 2 starts the image the host named; the image records VTOR and the host's run number, as the
 * skeleton's. BENCH_PLACE bytes lie between the fixed part and the adapter, BENCH_SHIFT bytes (FAR) between the
 * adapter and the library. RESULT_WORDS in onecrypto.py and the reader in run-crypto.py follow struct results. */
#include <stdint.h>
#include <string.h>
#include "board.h"
#include "board_uart.h"   /* only for BOARD_SELECT_ADDR, on the board that has one (RP2350) */
#include "select.h"
VL_SELECT_DEFINE
#include "../crypto_kind.h"
#include "../ref_sha256.h"
#include "../kat.h"

#ifndef BENCH_ADAPTER
#error BENCH_ADAPTER: the adapter of the configuration
#endif
#define RUNS 32u
#define NOPS 6u
#define LONGEST 4096u
#define STACK_PAINT 4096u
#define PAINT 0xA5A5A5A5u

#define RESULT_MAGIC 0x564C4331u   /* "VLC1" */
#define RESULT_VERSION 1u

struct stat { uint32_t min, max, sum, first, count; };
struct cryptores { struct stat s[2][NOPS]; uint32_t errors; };   /* [cache][op] */
struct katres { uint32_t cases; uint32_t fold[8]; };
struct results {
    uint32_t magic, version, done, clock_hz, runs, nops, nlibs, ctx_bytes;
    struct katres kat[KAT_NSETS];
    struct cryptores lib[2];          /* 0 the reference (baseline), 1 the configuration */
    uint32_t stack[NOPS];             /* the configuration's stack per operation, bytes (0: not measured) */
    uint32_t dwt_stalls, board_id, read_overhead, empty_call_min;
    uint32_t image_base;              /* the vector table this image runs from (VTOR, set by the boot stub) */
    uint32_t nonce;                   /* the fourth selection word: the host's number for this start */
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

extern const sha256_adapter BENCH_ADAPTER, adapter_ref;

static uint8_t buf[KAT_BUF] __attribute__((aligned(8)));
static uint8_t ctx[CRYPTO_CTX_MAX] __attribute__((aligned(16)));
static uint8_t dig[32] __attribute__((aligned(4)));
static const sha256_adapter *cur;

/* the timed operations: a = the message, b = its length; the result is the digest's first word */
static uint32_t word(const uint8_t *d)
{
    return (uint32_t)d[0] | (uint32_t)d[1] << 8 | (uint32_t)d[2] << 16 | (uint32_t)d[3] << 24;
}
static uint32_t op_one(uintptr_t a, uintptr_t b) { cur->oneshot((const uint8_t *)a, b, dig); return word(dig); }
static uint32_t op_stream(uintptr_t a, uintptr_t b, uint32_t piece)
{
    cur->init(ctx);
    for (uint32_t i = 0; i < b; i += piece)
        cur->update(ctx, (const uint8_t *)a + i, piece);
    cur->final(ctx, dig);
    return word(dig);
}
static uint32_t op_stream64(uintptr_t a, uintptr_t b) { return op_stream(a, b, 64); }
static uint32_t op_stream1(uintptr_t a, uintptr_t b) { return op_stream(a, b, 1); }

static const struct { rb_op op; uint32_t len; } OPS[NOPS] = {
    { op_one, 0 }, { op_one, 64 }, { op_one, 1024 }, { op_one, 4096 }, { op_stream64, 4096 }, { op_stream1, 4096 },
};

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
    if (s->count == 0) { s->min = s->max = s->sum = s->first = c; s->count = 1; return; }
    if (c < s->min) s->min = c;
    if (c > s->max) s->max = c;
    s->sum += c;
    s->count++;
}

BENCH_HARNESS static void scenario(const sha256_adapter *ad, volatile struct cryptores *r, int cache)
{
    uint8_t d[32];
    for (uint32_t k = 0; k < NOPS; k++)
        for (uint32_t i = 0; i < RUNS; i++) {
            buf[i % LONGEST] ^= (uint8_t)(i * 29u + 1u);
            ref_sha256(buf, OPS[k].len, d);                 /* the expected digest, untimed */
            uint32_t want = word(d), got;
            cur = ad;
            uint32_t c = time_call(OPS[k].op, (uintptr_t)buf, OPS[k].len, &got);
            if (c == 0) results.dwt_stalls++;
            stat_add(&r->s[cache][k], c);
            if (got != want) r->errors++;
        }
}

/* the stack an operation takes: the STACK_PAINT bytes below the stack pointer are painted (the loop keeps its values
 * in registers), the operation is called, and the deepest changed word gives the bytes from the stack pointer at the
 * call down; that includes the operation's wrapper (op_one or op_stream, a few words), as the result says */
BENCH_HARNESS static uint32_t stack_of(uint32_t k)
{
    uint32_t sp;
    __asm volatile("mov %0, sp" : "=r"(sp));
    volatile uint32_t *lo = (volatile uint32_t *)(uintptr_t)((sp - STACK_PAINT) & ~3u);
    volatile uint32_t *hi = (volatile uint32_t *)(uintptr_t)(sp & ~3u);
    for (volatile uint32_t *p = lo; p < hi; p++) *p = PAINT;
    OPS[k].op((uintptr_t)buf, OPS[k].len);
    for (volatile uint32_t *p = lo; p < hi; p++)
        if (*p != PAINT)
            return (uint32_t)((uintptr_t)hi - (uintptr_t)p);
    return 0;
}

int main(void)
{
    board_init();
    memset((void *)&results, 0, sizeof results);
    results.magic = RESULT_MAGIC;
    results.version = RESULT_VERSION;
    results.clock_hz = board_clock_hz();
    results.runs = RUNS;
    results.nops = NOPS;
    results.nlibs = 2;
    results.board_id = BOARD_ID;
    results.read_overhead = BOARD_READ_OVERHEAD;
    results.dwt_stalls = board_counter_running() ? 0u : 0xFFFFFFFFu;
    results.image_base = *(volatile uint32_t *)0xE000ED08u;   /* VTOR */
    results.nonce = SEL[3];
    results.ctx_bytes = BENCH_ADAPTER.ctx_size();
    results.empty_call_min = empty_call_min();
    if (results.ctx_bytes <= CRYPTO_CTX_MAX) {
        struct kat_set ks[KAT_NSETS];
        board_cache(1);
        kat_run(&BENCH_ADAPTER, ctx, buf, ks);
        for (uint32_t i = 0; i < KAT_NSETS; i++) {
            results.kat[i].cases = ks[i].cases;
            for (uint32_t w = 0; w < 8; w++)
                results.kat[i].fold[w] = (uint32_t)ks[i].fold[4 * w] << 24 | (uint32_t)ks[i].fold[4 * w + 1] << 16
                                         | (uint32_t)ks[i].fold[4 * w + 2] << 8 | ks[i].fold[4 * w + 3];
        }
        uint32_t x = 0x12345678u;
        for (uint32_t i = 0; i < LONGEST; i++) { x ^= x << 13; x ^= x >> 17; x ^= x << 5; buf[i] = (uint8_t)x; }
        const sha256_adapter *libs[2] = { &adapter_ref, &BENCH_ADAPTER };
        for (int k = 0; k < 2; k++) {
            board_cache(0);
            scenario(libs[k], &results.lib[k], 0);
            board_cache(1);
            scenario(libs[k], &results.lib[k], 1);
        }
        cur = &BENCH_ADAPTER;
        for (uint32_t k = 0; k < NOPS; k++)
            results.stack[k] = stack_of(k);
    }
    results.done = 1;
    board_idle();
    return 0;
}
