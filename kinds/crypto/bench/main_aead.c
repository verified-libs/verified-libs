/* The cryptographic-primitives kind's benchmark image of an AEAD configuration (BENCH_ADAPTER, an aead_adapter,
 * ../aead_kind.h), as bench/main.c is SHA-256's; timed by the board's time_call() (firmware/common/<board>/board.h,
 * unchanged). The same program for all three primitives.
 *
 * 1. The first setup: the library's own start (init) and its first key setup, timed together, once, before anything else
 *    of the library runs; the cache on. 0 where it has neither. It holds the cold start of code and tables.
 * 2. The known answers (kat_aead.c): the five sets of bench/gen-aead.py, the cache on; the stored cases from the bundle's
 *    vector block at AEAD_BLOCK_ADDR, outside the slots. Their folds and the block's SHA-256 go into the result block; the
 *    host compares. Where an answer is wrong by itself (kat_aead.h bad) or the block has no part for the primitive,
 *    nothing is timed.
 * 3. The timed operations, the cache off and on (OPS; bench/gen-aead.py says how the calls differ and gives each
 *    operation's fold, which the host compares): setup; seal and open of 0, 64, 1024 and 4096 bytes; 4096 bytes sealed
 *    through the streamed form in pieces of 64; for AES also with a 256-bit key. 12 bytes of additional data, a 16-byte
 *    tag. In separate buffers where the library takes them, else in place; the copy for that is outside the time. seal
 *    and open do not contain the key setup, except where the library has none. Beside them our SHA-256 of 64 and 1024
 *    bytes, which only shows whether two runs of a board were alike.
 * 4. The configuration's stack per operation, as main.c: STACK_PAINT bytes painted, the deepest changed word.
 * Built with AEAD_LONG (the primitives of AES; onecrypto.py), for libraries that take seconds for a message:
 *   a call longer than the Cortex-M0+ boards' 24-bit counter holds, 16.7 million cycles, is counted whole (long_call.h);
 *   where the first call of an operation takes more than 2^24 cycles, on any board, two calls are made in the place of
 *     eight; the sums have 64 bits;
 *   an operation of which one call would be longer than the 2^32 cycles a count holds, as its shorter message says before
 *     it runs (too_long()), is not timed, and its bit is set in results.too_long.
 * The results are left in RAM at the start of .results; RESULT_WORDS in onecrypto.py and the reader in run-crypto.py
 * follow struct results. BENCH_PLACE and BENCH_SHIFT as in main.c. */
#include <stdint.h>
#include <string.h>
#include "board.h"
#include "board_uart.h"   /* only for BOARD_SELECT_ADDR, on the board that has one (RP2350) */
#include "select.h"
VL_SELECT_DEFINE
#include "../aead_kind.h"
#include "../ref_sha256.h"
#include "../kat_aead.h"
#include "kat_aead_cases.h"

#ifndef BENCH_ADAPTER
#error BENCH_ADAPTER: the adapter of the configuration
#endif
#ifndef AEAD_BLOCK_ADDR
#error AEAD_BLOCK_ADDR: where the bundle's vector block lies
#endif
#define NOPS 13u
#define NBASE 2u
#define LONGEST 4096u
#define STACK_PAINT 8192u
#define PAINT 0xA5A5A5A5u

#define RESULT_MAGIC 0x564C4132u   /* "VLA2" */
#ifdef AEAD_LONG
#define RESULT_VERSION 2u
struct stat { uint32_t min, max, sum, first, count, sum_high; };
#else
#define RESULT_VERSION 1u

struct stat { uint32_t min, max, sum, first, count; };
#endif
struct opres { struct stat s; uint32_t fold[8]; };
struct katres { uint32_t cases; uint32_t fold[8]; };
struct results {
    uint32_t magic, version, done, clock_hz, nops, primitive, ctx_bytes, stream_bytes;
    uint32_t key_lens, nonce_lens, tag_lens, buffers, tag_check, after_refusal, null_len0_ok, flags;   /* the descriptor's */
    uint32_t block_found, vectors_sha256[8], refused_output, kat_bad;
    struct katres kat[KAT_AEAD_NSETS];
    uint32_t first_setup;
    struct opres op[2][NOPS];         /* [cache][operation]; count 0: the library or the primitive has none */
    struct stat base[2][NBASE];       /* our SHA-256 of 64 and 1024 bytes */
    uint32_t stack[NOPS];             /* bytes, 0: not measured */
    uint32_t dwt_stalls, board_id, read_overhead, empty_call_min;
    uint32_t image_base;              /* the vector table this image runs from (VTOR, set by the boot stub) */
    uint32_t nonce;                   /* the fourth selection word: the host's number for this start */
#ifdef AEAD_LONG
    uint32_t too_long[2];             /* [cache]: a bit per operation that was not timed */
#endif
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

extern const aead_adapter BENCH_ADAPTER;
#define AD (&BENCH_ADAPTER)

static uint8_t msg[LONGEST + KAT_AEAD_GUARD] __attribute__((aligned(8)));
static uint8_t out[LONGEST + KAT_AEAD_GUARD] __attribute__((aligned(8)));
static uint8_t ctx[AEAD_CTX_MAX] __attribute__((aligned(16)));
static uint8_t key[32] __attribute__((aligned(4))), nonce[16] __attribute__((aligned(4)));
static uint8_t aad[12] __attribute__((aligned(4))), tag[KAT_AEAD_TAGBUF] __attribute__((aligned(4)));
static uint32_t key_len, nonce_len;

/* the timed operations: a = the input, b = its length; the output is out (in == out in place), for open msg where the
 * buffers are separate */
static uint32_t op_first(uintptr_t a, uintptr_t b)
{
    (void)a; (void)b;
    if (AD->init) AD->init();
    return AD->setup ? AD->setup(ctx, key, key_len) : AEAD_OK;
}
static uint32_t op_setup(uintptr_t a, uintptr_t b) { (void)a; (void)b; return AD->setup(ctx, key, key_len); }
static uint32_t op_seal(uintptr_t a, uintptr_t b)
{
    return AD->seal(ctx, key, key_len, nonce, nonce_len, aad, sizeof aad, (const uint8_t *)a, b, out, tag, 16);
}
static uint32_t op_open(uintptr_t a, uintptr_t b)
{
    return AD->open(ctx, key, key_len, nonce, nonce_len, aad, sizeof aad, (const uint8_t *)a, b, tag, 16,
                    AD->buffers == AEAD_IN_PLACE ? out : msg);
}
static uint32_t op_stream(uintptr_t a, uintptr_t b)
{
    size_t w = 0, last = 0;
    if (AD->start(ctx, 0, key, key_len, nonce, nonce_len, sizeof aad, b, 16) || AD->aad(ctx, 0, aad, sizeof aad))
        return AEAD_ERROR;
    for (uint32_t i = 0; i < b; i += 64) {
        size_t n = AD->update(ctx, 0, (const uint8_t *)a + i, 64, out + w);
        if (n == AEAD_FAILED) return AEAD_ERROR;
        w += n;
    }
    return AD->finish(ctx, 0, out + w, &last, tag, 16);
}

enum { SETUP, SEAL, OPEN, STREAM };
static const struct { rb_op op; uint16_t len; uint8_t what, k256; } OPS[NOPS] = {
    { op_setup, 64, SETUP, 0 },
    { op_seal, 0, SEAL, 0 }, { op_seal, 64, SEAL, 0 }, { op_seal, 1024, SEAL, 0 }, { op_seal, 4096, SEAL, 0 },
    { op_open, 0, OPEN, 0 }, { op_open, 64, OPEN, 0 }, { op_open, 1024, OPEN, 0 }, { op_open, 4096, OPEN, 0 },
    { op_stream, 4096, STREAM, 0 },
    { op_setup, 64, SETUP, 1 }, { op_seal, 4096, SEAL, 1 }, { op_open, 4096, OPEN, 1 },
};

static void fill(uint8_t *p, uint32_t n, uint32_t start)
{
    for (uint32_t i = 0; i < n; i++)
        p[i] = aead_pat(start + i);
}

#ifdef AEAD_LONG
#include "long_call.h"
#else
#define counted time_call
#endif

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
#ifdef AEAD_LONG
    if (s->sum < c) s->sum_high++;
#endif
    s->count++;
}

#ifdef AEAD_LONG
/* whether one call of operation k may be longer than 2^32 cycles: from a shorter message's longest call, times what k
 * takes at most of it (its bytes; a 256-bit key's 14 rounds for 10; the pieces of the streamed form) */
static int too_long(int cache, uint32_t k)
{
    static const uint8_t FROM[NOPS] = { 0, 0, 0, 2, 3, 0, 0, 6, 7, 3, 0, 3, 7 }, TIMES[NOPS] = { 0, 0, 0, 16, 4, 0, 0, 16, 4, 6, 0, 6, 6 };
    if (TIMES[k] == 0) return 0;
    if (results.too_long[cache] >> FROM[k] & 1u) return 1;
    return results.op[cache][FROM[k]].s.max > 0xFFFFFFFFu / TIMES[k];
}
#endif

/* the key of operation k set, and whether the library and its primitive have the operation at all */
static int op_ready(uint32_t k)
{
    int chacha = AD->primitive == AEAD_CHACHA20_POLY1305;
    key_len = chacha || OPS[k].k256 ? 32 : 16;
    if ((OPS[k].k256 && chacha) || !kat_aead_takes(AD, key_len, nonce_len, 16)
        || (OPS[k].what == SETUP && AD->setup == NULL) || (OPS[k].what == STREAM && AD->start == NULL))
        return 0;
    fill(key, key_len, AB_KEY_AT);
    fill(msg, LONGEST, AB_MSG_AT);
    return 1;
}

/* everything of call i that is not timed; the input to give */
static const uint8_t *op_before(uint32_t k, uint32_t i)
{
    const uint32_t n = OPS[k].len, ip = AD->buffers == AEAD_IN_PLACE;
    fill(nonce, nonce_len, AB_NONCE_AT + i);
    if (OPS[k].what != STREAM && AD->setup)
        (void)AD->setup(ctx, key, key_len);
    if (ip || OPS[k].what == OPEN)
        memcpy(out, msg, n);
    if (OPS[k].what == OPEN) {
        (void)op_seal((uintptr_t)(ip ? out : msg), n);
        if (!ip)
            memset(msg, 0x5A, n);               /* open must write the message again */
        return out;
    }
    return ip ? out : msg;
}

BENCH_HARNESS static void timed(int cache)
{
    for (uint32_t k = 0; k < NOPS; k++) {
        volatile struct opres *r = &results.op[cache][k];
        const uint32_t n = OPS[k].len, text = n < 16 ? n : 16;
        uint32_t calls = n <= 64 ? 32 : 8;
        ref_sha256_ctx f;
        uint8_t d[32];
        if (!op_ready(k))
            continue;
#ifdef AEAD_LONG
        if (too_long(cache, k)) {
            results.too_long[cache] |= 1u << k;
            continue;
        }
#endif
        ref_sha256_init(&f);
        for (uint32_t i = 0; i < calls; i++) {
            uint32_t got;
            msg[i] ^= (uint8_t)(i * 29u + 1u);
            const uint8_t *in = op_before(k, i);
            stat_add(&r->s, counted(OPS[k].op, (uintptr_t)in, n, &got));
#ifdef AEAD_LONG
            if (i == 0 && n > 64 && r->s.first >> 24)
                calls = 2;
#endif
            uint8_t s = (uint8_t)got;
            if (OPS[k].what == SETUP) {
                if (AD->buffers == AEAD_IN_PLACE)
                    memcpy(out, msg, n);
                s |= (uint8_t)op_seal((uintptr_t)(AD->buffers == AEAD_IN_PLACE ? out : msg), n);
            }
            ref_sha256_update(&f, &s, 1);
            if (OPS[k].what != OPEN)
                ref_sha256_update(&f, tag, 16);
            if (OPS[k].what != SETUP)
                ref_sha256_update(&f, OPS[k].what == OPEN && AD->buffers != AEAD_IN_PLACE ? msg : out, text);
        }
        ref_sha256_final(&f, d);
        for (uint32_t w = 0; w < 8; w++)
            r->fold[w] = (uint32_t)d[4 * w] << 24 | (uint32_t)d[4 * w + 1] << 16 | (uint32_t)d[4 * w + 2] << 8 | d[4 * w + 3];
    }
}

static uint32_t op_ref(uintptr_t a, uintptr_t b)
{
    uint8_t d[32];
    ref_sha256((const uint8_t *)a, b, d);
    return d[0];
}

BENCH_HARNESS static void baseline(int cache)
{
    static const uint16_t LEN[NBASE] = { 64, 1024 };
    fill(msg, LONGEST, AB_MSG_AT);
    for (uint32_t k = 0; k < NBASE; k++)
        for (uint32_t i = 0; i < (LEN[k] <= 64 ? 32u : 8u); i++) {
            uint32_t got;
            stat_add(&results.base[cache][k], counted(op_ref, (uintptr_t)msg, LEN[k], &got));
        }
}

/* the stack an operation takes, as main.c's stack_of(): the bytes from the stack pointer at the call down to the deepest
 * changed word, the operation's wrapper included. 0, not measured, where the painted bytes would reach into .bss
 * (onecrypto.py refuses such an image before it is written) */
#if defined(__arm__)
extern uint32_t _ebss;
#endif
BENCH_HARNESS static uint32_t stack_of(uint32_t k)
{
    if (!op_ready(k))
        return 0;
    const uint8_t *in = op_before(k, 0);
#if !defined(__arm__)       /* bench/test_main_aead.py runs this program on the host, but for this */
    (void)in;
#else
    uint32_t sp;
    __asm volatile("mov %0, sp" : "=r"(sp));
    if (sp < (uint32_t)(uintptr_t)&_ebss + STACK_PAINT)
        return 0;
    volatile uint32_t *lo = (volatile uint32_t *)(uintptr_t)((sp - STACK_PAINT) & ~3u);
    volatile uint32_t *hi = (volatile uint32_t *)(uintptr_t)(sp & ~3u);
    for (volatile uint32_t *p = lo; p < hi; p++) *p = PAINT;
    OPS[k].op((uintptr_t)in, OPS[k].len);
    for (volatile uint32_t *p = lo; p < hi; p++)
        if (*p != PAINT)
            return (uint32_t)((uintptr_t)hi - (uintptr_t)p);
#endif
    return 0;
}

static void words_be(volatile uint32_t *w, const uint8_t *d)
{
    for (uint32_t i = 0; i < 8; i++)
        w[i] = (uint32_t)d[4 * i] << 24 | (uint32_t)d[4 * i + 1] << 16 | (uint32_t)d[4 * i + 2] << 8 | d[4 * i + 3];
}

int main(void)
{
    board_init();
    memset((void *)&results, 0, sizeof results);
    results.magic = RESULT_MAGIC;
    results.version = RESULT_VERSION;
    results.clock_hz = board_clock_hz();
    results.nops = NOPS;
    results.board_id = BOARD_ID;
    results.read_overhead = BOARD_READ_OVERHEAD;
    results.dwt_stalls = board_counter_running() ? 0u : 0xFFFFFFFFu;
    results.image_base = *(volatile uint32_t *)0xE000ED08u;   /* VTOR */
    results.nonce = SEL[3];
    results.primitive = AD->primitive;
    results.key_lens = AD->key_lens;
    results.nonce_lens = AD->nonce_lens;
    results.tag_lens = AD->tag_lens;
    results.buffers = AD->buffers;
    results.tag_check = AD->tag_check;
    results.after_refusal = AD->after_refusal;
    results.null_len0_ok = AD->null_len0_ok;
    results.flags = AD->flags;
    results.ctx_bytes = AD->ctx_size();
    results.stream_bytes = AD->stream_size();
    if (results.ctx_bytes <= AEAD_CTX_MAX && results.stream_bytes <= AEAD_CTX_MAX) {
        static const uint8_t NONCE_LEN[4] = AB_NONCE_LEN;
        uint32_t ret;
        board_cache(1);
        nonce_len = NONCE_LEN[AD->primitive & 3];
        key_len = AD->primitive == AEAD_CHACHA20_POLY1305 ? 32 : 16;
        fill(key, sizeof key, AB_KEY_AT);
        fill(aad, sizeof aad, AB_AAD_AT);
        if (AD->init || AD->setup)
            results.first_setup = counted(op_first, 0, 0, &ret);
        results.empty_call_min = empty_call_min();
        struct kat_aead_result ks;
        kat_aead_run(AD, ctx, msg, out, (const uint8_t *)AEAD_BLOCK_ADDR, &ks);
        results.block_found = ks.found;
        words_be(results.vectors_sha256, ks.vectors_sha256);
        results.refused_output = ks.refused_output;
        results.kat_bad = ks.bad;
        for (uint32_t i = 0; i < KAT_AEAD_NSETS; i++) {
            results.kat[i].cases = ks.set[i].cases;
            words_be(results.kat[i].fold, ks.set[i].fold);
        }
        if (ks.found && ks.bad == 0) {
            for (int c = 0; c < 2; c++) {
                board_cache(c);
                baseline(c);
                timed(c);
            }
            for (uint32_t k = 0; k < NOPS; k++)
#ifdef AEAD_LONG
                if (!(results.too_long[1] >> k & 1u))
#endif
                results.stack[k] = stack_of(k);
        }
    }
    results.done = 1;
    board_idle();
    return 0;
}
