/*
 * GenMC model check: block and zero-copy APIs of C SPSC queues between two
 * threads. Same scheme as spsc_c.c, but the data moves in chunks:
 *
 *   producer: sends the bytes 1..N in calls of up to PCHUNK bytes;
 *   consumer: receives in calls of up to CCHUNK bytes and asserts every byte
 *             arrives in order and intact.
 *
 * A call may move fewer bytes than asked (buffer full/empty, or the linear
 * block ends at the wrap); the rest goes in a later call. Each thread makes
 * at most MAXCALLS calls; executions that need more are pruned with
 * __VERIFIER_assume (this bounds the search; full, empty, partial transfers
 * and the split at the wrap are all still reached with CAP = 4 and N = 5).
 *
 * The variant is chosen with -DLIB_<NAME>:
 *   LWRB_BLOCK     lwrb_write / lwrb_read with several bytes per call
 *   LWRB_ZC        zero-copy: lwrb_get_linear_block_{write,read}_{address,length},
 *                  data written/read in place, then lwrb_advance / lwrb_skip
 *   MICORING_MANY  mring_push_many / mring_pop_many (SPSC mode)
 *   MICORING_PEEK  consumer: mring_peek, then mring_pop(ring, NULL) to discard
 *   ZEPHYR_BLOCK   Zephyr ring_buf_put / ring_buf_get, CONFIG_SMP code
 *   ZEPHYR_ZC      Zephyr zero-copy: ring_buf_put_ptr / ring_buf_commit and
 *                  ring_buf_get_ptr / ring_buf_consume, CONFIG_SMP code
 */
#include <assert.h>
#include <pthread.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <string.h>
#include <genmc.h>

#ifndef N
#define N 5
#endif
#ifndef PCHUNK
#define PCHUNK 3
#endif
#ifndef CCHUNK
#define CCHUNK 2
#endif
/* Enough calls to finish with some failed (full/empty) attempts in between.
 * The single-element peek variant moves one byte per call, so it needs more.
 * run.sh rejects a pass with 0 complete executions (bound too tight: every
 * execution pruned, nothing checked). */
#ifndef MAXCALLS
#if defined(LIB_MICORING_PEEK)
#define MAXCALLS (N + 1)
#else
#define MAXCALLS 4
#endif
#endif
#define CAP 4

/* GenMC cannot track memcpy/memmove with a run-time length, which would hide
 * the buffer accesses from the race check; byte loops with the same semantics
 * replace them in the library code (as in lwrb_spsc.c and spsc_c.c). */
static void *model_memcpy(void *dst, const void *src, size_t n)
{
    uint8_t *d = dst;
    const uint8_t *s = src;
    for (size_t i = 0; i < n; i++) d[i] = s[i];
    return dst;
}
static void *model_memmove(void *dst, const void *src, size_t n)
{
    uint8_t *d = dst;
    const uint8_t *s = src;
    if (d < s) for (size_t i = 0; i < n; i++) d[i] = s[i];
    else for (size_t i = n; i-- > 0;) d[i] = s[i];
    return dst;
}

#if 0   /* one block per library below, each "#elif" (tools-v1.20.0: each block is its library's) */
#elif defined(LIB_LWRB_BLOCK) || defined(LIB_LWRB_ZC)
#include "lwrb/lwrb.h"
/* lwrb_init (from v3.4.0) clears the whole structure with memset, which
 * GenMC cannot model over atomic objects ("Invalid call to memset()"). The
 * structure here is a static object, zero from the start, and lwrb_init runs
 * before the threads exist: clearing it to zero changes nothing, so the model
 * leaves the write out and only checks that zero is the value asked for. */
static void *model_memset(void *dst, int c, size_t n)
{
    (void)n;
    assert(c == 0);
    return dst;
}
#define memcpy model_memcpy
#define memset model_memset
#include "lwrb/lwrb.c" /* GenMC checks one translation unit */
#undef memcpy
#undef memset
static lwrb_t rb;
static uint8_t storage[CAP];
static void q_init(void) { lwrb_init(&rb, storage, CAP); }

#if defined(LIB_LWRB_BLOCK)
static size_t q_write(const uint8_t *src, size_t n) { return lwrb_write(&rb, src, n); }
static size_t q_read(uint8_t *dst, size_t n) { return lwrb_read(&rb, dst, n); }
#else
/* The DMA pattern: ask for the linear block, fill/drain it in place, then
 * publish with lwrb_advance / release with lwrb_skip. */
static size_t q_write(const uint8_t *src, size_t n)
{
    uint8_t *a = lwrb_get_linear_block_write_address(&rb);
    size_t len = lwrb_get_linear_block_write_length(&rb);
    if (len > n) len = n;
    for (size_t i = 0; i < len; i++) a[i] = src[i];
    return lwrb_advance(&rb, len);
}
static size_t q_read(uint8_t *dst, size_t n)
{
    const uint8_t *a = lwrb_get_linear_block_read_address(&rb);
    size_t len = lwrb_get_linear_block_read_length(&rb);
    if (len > n) len = n;
    for (size_t i = 0; i < len; i++) dst[i] = a[i];
    return lwrb_skip(&rb, len);
}
#endif

#elif defined(LIB_ZEPHYR_BLOCK) || defined(LIB_ZEPHYR_ZC)
/* Zephyr ring_buf v4.5.0 in its CONFIG_SMP code (see spsc_c.c). Capacity
 * CAP (Zephyr reserves no slot). */
#define CONFIG_SMP 1
#define CONFIG_MP_MAX_NUM_CPUS 2
#define memcpy model_memcpy
#include <zephyr/sys/ring_buffer.h>
#undef memcpy
static struct ring_buf rb;
static uint8_t storage[CAP];
static void q_init(void) { ring_buf_init(&rb, CAP, storage); }
#if defined(LIB_ZEPHYR_BLOCK)
static size_t q_write(const uint8_t *src, size_t n) { return ring_buf_put(&rb, src, (uint32_t)n); }
static size_t q_read(uint8_t *dst, size_t n) { return ring_buf_get(&rb, dst, (uint32_t)n); }
#else
static size_t q_write(const uint8_t *src, size_t n)
{
    uint8_t *a;
    size_t len = ring_buf_put_ptr(&rb, &a, 0);
    if (len > n) len = n;
    for (size_t i = 0; i < len; i++) a[i] = src[i];
    ring_buf_commit(&rb, len);
    return len;
}
static size_t q_read(uint8_t *dst, size_t n)
{
    uint8_t *a;
    size_t len = ring_buf_get_ptr(&rb, &a, 0);
    if (len > n) len = n;
    for (size_t i = 0; i < len; i++) dst[i] = a[i];
    ring_buf_consume(&rb, len);
    return len;
}
#endif

#elif defined(LIB_QP_BLOCK) || defined(LIB_QP_PUT_BLOCK) || defined(LIB_QP_GET_BLOCK)
/* QuantumLeaps LFRB's block calls (v4.1.0, ring_buf_block.c), on both sides, or on one with the single call on the
 * other. A buffer of CAP elements holds CAP - 1. */
#define memcpy model_memcpy
#include "ring_buf.h"
#include "ring_buf.c"         /* GenMC checks one translation unit */
#include "ring_buf_block.c"
#undef memcpy
static RingBuf q;
static RingBufElement sto[CAP];
static void q_init(void) { RingBuf_ctor(&q, sto, CAP); }
static size_t q_write(const uint8_t *src, size_t n)
{
#if defined(LIB_QP_GET_BLOCK)
    (void)n;
    return RingBuf_put(&q, src[0]) ? 1 : 0;
#else
#if defined(PROBE_WRAP)
    /* head is the producer's own: a relaxed read of it is not a race */
    size_t head = atomic_load_explicit(&q.head, memory_order_relaxed);
#endif
    size_t w = RingBuf_put_block(&q, src, (RingBufCtr)n);
#if defined(PROBE_WRAP)
    assert(!(head + w > CAP));   /* reachable: one block split at the wrap */
#endif
    return w;
#endif
}
static size_t q_read(uint8_t *dst, size_t n)
{
#if defined(LIB_QP_PUT_BLOCK)
    (void)n;
    return RingBuf_get(&q, dst) ? 1 : 0;
#else
    return RingBuf_get_block(&q, dst, (RingBufCtr)n);
#endif
}

#elif defined(LIB_MICORING_MANY) || defined(LIB_MICORING_PEEK)
/* Built in its documented SPSC mode (generated mring_config.h, see
 * fetch-libs.sh), as in spsc_c.c. */
#define memcpy model_memcpy
#define memmove model_memmove
#include "mring.h"
#include "mring.c" /* GenMC checks one translation unit */
#undef memcpy
#undef memmove
static mring_t q;
static uint8_t storage[CAP];
static void q_init(void) { mring_init(&q, storage, sizeof storage, CAP, 1); }

#if defined(LIB_MICORING_MANY)
static size_t q_write(const uint8_t *src, size_t n)
{
    size_t done = 0;
    mring_err_t e = mring_push_many(&q, src, n, &done);
    assert(e == MRING_OK);
    return done;
}
static size_t q_read(uint8_t *dst, size_t n)
{
    size_t done = 0;
    mring_err_t e = mring_pop_many(&q, dst, n, &done);
    assert(e == MRING_OK);
    return done;
}
#else
static size_t q_write(const uint8_t *src, size_t n)
{
    (void)n;
    return mring_push(&q, src) == MRING_OK ? 1 : 0;
}
static size_t q_read(uint8_t *dst, size_t n)
{
    (void)n;
    if (mring_peek(&q, dst) != MRING_OK) return 0;
    mring_err_t e = mring_pop(&q, NULL);   /* discard the peeked element */
    assert(e == MRING_OK);
    return 1;
}
#endif

#elif defined(LIB_MICORING_ZC)
/* micoring's zero-copy interface (mring_zc.h, v1.0.1) in the SPSC mode of the generated mring_config.h: one reservation
 * per call, of one or two spans, filled or read in place, then committed or released whole. */
#include "mring_zc.h"
/* GenMC follows neither memset on these structs nor a byte loop in its place (accesses of two sizes to one field), so
 * the library's two uses, a whole control object and a whole lease, clear them field by field; padding is not cleared */
static void clear_ring(mring_zc_t *r)
{
    r->storage = 0; r->storage_size = 0; r->elem_size = 0; r->capacity = 0; r->mask = 0; r->head = 0; r->tail = 0;
#if MRING_CONCURRENCY_MODE >= MRING_CONCURRENCY_SPSC_PADDED
    r->producer_cached_tail = 0; r->consumer_cached_head = 0;
#endif
    r->write_generation = 0; r->write_start = 0; r->write_count = 0; r->write_active = 0;
    r->read_generation = 0; r->read_start = 0; r->read_count = 0; r->read_active = 0;
    r->instance_epoch = 0; r->profile_config_id = 0; r->abi_version = 0; r->initialized = 0;
}
static void clear_lease(mring_zc_lease_t *l)
{
    l->_ring = 0; l->_epoch = 0; l->_generation = 0; l->_start = 0; l->_direction = 0; l->count = 0; l->span_count = 0;
    l->spans[0].data = 0; l->spans[0].count = 0; l->spans[0].bytes = 0;
    l->spans[1].data = 0; l->spans[1].count = 0; l->spans[1].bytes = 0;
}
#define memset(p, c, n) _Generic((p), mring_zc_t *: clear_ring, mring_zc_lease_t *: clear_lease)(p)
#include "mring_zc.c" /* GenMC checks one translation unit */
#undef memset
static mring_zc_t ring_zc;
static mring_zc_t *q;   /* through a variable: GenMC 0.20.0 stops at a comparison with the address of an object it knows */
static uint8_t storage[CAP];
static void q_init(void) { q = &ring_zc; mring_zc_init(q, storage, sizeof storage, CAP, 1, 1); }
static size_t q_write(const uint8_t *src, size_t n)
{
    mring_zc_lease_t l;
    if (mring_zc_write_reserve(q, n, false, &l) != MRING_ZC_OK) return 0;
    for (size_t s = 0, i = 0; s < l.span_count; s++)
        for (size_t k = 0; k < l.spans[s].count; k++) l.spans[s].data[k] = src[i++];
    mring_zc_err_t e = mring_zc_write_commit(q, &l, l.count);
    assert(e == MRING_ZC_OK);
    return l.count;
}
static size_t q_read(uint8_t *dst, size_t n)
{
    mring_zc_lease_t l;
    if (mring_zc_read_reserve(q, n, false, &l) != MRING_ZC_OK) return 0;
    for (size_t s = 0, i = 0; s < l.span_count; s++)
        for (size_t k = 0; k < l.spans[s].count; k++) dst[i++] = l.spans[s].data[k];
    mring_zc_err_t e = mring_zc_read_release(q, &l, l.count);
    assert(e == MRING_ZC_OK);
    return l.count;
}

#else
#error "define LIB_LWRB_BLOCK, LIB_LWRB_ZC, LIB_MICORING_MANY or LIB_MICORING_PEEK"
#endif

#include "block_probe.h"

static void *producer(void *arg)
{
    (void)arg;
    uint8_t src[N];
    for (size_t i = 0; i < N; i++) src[i] = (uint8_t)(i + 1);
    size_t sent = 0;
    for (int k = 0; k < MAXCALLS && sent < N; k++) {
        size_t want = N - sent < PCHUNK ? N - sent : PCHUNK;
#if defined(PROBE_WRAP) && (defined(LIB_LWRB_BLOCK) || defined(LIB_LWRB_ZC))
        /* w_ptr is producer-owned: a relaxed read of it is not a race */
        size_t wp = atomic_load_explicit(&rb.w_ptr, memory_order_relaxed);
#endif
        size_t w = q_write(src + sent, want);
        assert(w <= want);
        PROBE_PRODUCER(w, want);
#if defined(PROBE_WRAP) && defined(LIB_LWRB_BLOCK)
        assert(!(wp + w > CAP));        /* reachable: one lwrb_write split at the wrap */
#elif defined(PROBE_WRAP) && defined(LIB_LWRB_ZC)
        assert(!(w > 0 && w < want && wp + w == CAP)); /* reachable: linear block ended at the wrap */
#endif
        sent += w;
    }
    __VERIFIER_assume(sent == N);
    return 0;
}

static void *consumer(void *arg)
{
    (void)arg;
    uint8_t dst[CCHUNK];
    size_t got = 0;
    for (int k = 0; k < MAXCALLS && got < N; k++) {
        size_t want = N - got < CCHUNK ? N - got : CCHUNK;
        size_t r = q_read(dst, want);
        assert(r <= want);
        PROBE_CONSUMER(r, want);
        for (size_t i = 0; i < r; i++) assert(dst[i] == (uint8_t)(got + i + 1));
        got += r;
    }
    __VERIFIER_assume(got == N);
    return 0;
}

int main(void)
{
    pthread_t p, c;
    q_init();
    pthread_create(&p, 0, producer, 0);
    pthread_create(&c, 0, consumer, 0);
    pthread_join(p, 0);
    pthread_join(c, 0);
    return 0;
}
