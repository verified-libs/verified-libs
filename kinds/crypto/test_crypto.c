/* The cryptographic-primitives kind's host test (make test): SHA-256, every adapter of configs.txt, built plain
 * (-O2), with the address and undefined-behaviour sanitizers, and for i386 (a 32-bit size_t, as on the boards).
 * Our reference is checked first against the same sets (it is the second oracle beside the files).
 *
 * The host sets (names as the records and the pages carry them):
 *   CAVP SHA256ShortMsg   65 messages, one-shot, against the file's digests
 *   CAVP SHA256LongMsg    64 messages, one-shot
 *   CAVP SHA256Monte      100 checkpoints (SHAVS 6.4)
 *   generated lengths     the pattern at 0..1024, 4096, 65536 and 1 MiB, one-shot, against hashlib's digests
 *   streaming splits      the pattern at 0..256: every two-piece split, and equal pieces of 1, 3, 55, 56, 63, 64,
 *                         65, 127, 128, 129 bytes, against the one-shot digests
 *   edge cases            the board's edge set (kat.c), and the input at offsets 1..3 at every length 0..256,
 *                         one-shot and in 64-byte pieces
 *   board sets            kat.c's five sets (as every bench image runs them), their folds against kat_expected
 * Prints one line per adapter and set, "KAT<TAB>adapter<TAB>set<TAB>vectors<TAB>passed", the first failures of a
 * set with their case, and "crypto test: N adapters, M vectors, F failed"; exits 1 on a failure. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "crypto_kind.h"
#include "ref_sha256.h"
#include "kat.h"
#include "kat_host.h"

/* one configuration per binary (bench/hostbuild.py: -DVL_TEST_ADAPTER=<adapter>), after our reference */
extern const sha256_adapter adapter_ref, VL_TEST_ADAPTER;
static const sha256_adapter *const ADAPTERS[] = { &adapter_ref, &VL_TEST_ADAPTER };

static unsigned long all_vectors, all_failed;
static _Alignas(16) uint8_t ctx[CRYPTO_CTX_MAX];
static _Alignas(8) uint8_t big[(1u << 20) + 8];

struct set { const char *name; unsigned long n, passed, shown; };

static void check(const sha256_adapter *ad, struct set *s, const uint8_t *got, const uint8_t *want, const char *what,
                  unsigned long a, unsigned long b)
{
    s->n++;
    if (memcmp(got, want, 32) == 0) {
        s->passed++;
        return;
    }
    if (s->shown++ < 5)
        printf("FAIL %s: %s: %s %lu %lu\n", ad->name, s->name, what, a, b);
}

static void report(const sha256_adapter *ad, struct set *s)
{
    printf("KAT\t%s\t%s\t%lu\t%lu\n", ad->name, s->name, s->n, s->passed);
    all_vectors += s->n;
    all_failed += s->n - s->passed;
}

static void pattern(uint8_t *p, size_t n)
{
    for (size_t i = 0; i < n; i++)
        p[i] = kat_pat((uint32_t)i);
}

static void stream(const sha256_adapter *ad, const uint8_t *p, size_t n, size_t chunk, uint8_t *d)
{
    ad->init(ctx);
    for (size_t i = 0; i < n; i += chunk)
        ad->update(ctx, p + i, n - i < chunk ? n - i : chunk);
    kat_unset(d); ad->final(ctx, d);
}

static const uint8_t *length_md(size_t n)
{
    for (size_t i = 0; i < sizeof HOST_LENGTHS / sizeof HOST_LENGTHS[0]; i++)
        if (HOST_LENGTHS[i] == n)
            return HOST_LENGTH_MD + 32 * i;
    return NULL;
}

static void one(const sha256_adapter *ad)
{
    uint8_t d[KAT_DIGEST_BUF];
    if (ad->ctx_size() > CRYPTO_CTX_MAX) {
        printf("FAIL %s: its context takes %u bytes, more than the harness's %u\n", ad->name, ad->ctx_size(),
               CRYPTO_CTX_MAX);
        all_failed++;
        return;
    }
    struct set s;
#define SET(n) s = (struct set){ n, 0, 0, 0 }
    SET("CAVP SHA256ShortMsg");
    for (size_t i = 0; i < sizeof CAVP_SHORT / sizeof CAVP_SHORT[0]; i++) {
        memcpy(big, CAVP_SHORT[i].msg, CAVP_SHORT[i].len);
        kat_unset(d); ad->oneshot(big, CAVP_SHORT[i].len, d);
        check(ad, &s, d, CAVP_SHORT[i].md, "length", CAVP_SHORT[i].len, 0);
    }
    report(ad, &s);
    SET("CAVP SHA256LongMsg");
    for (size_t i = 0; i < sizeof CAVP_LONG / sizeof CAVP_LONG[0]; i++) {
        memcpy(big, CAVP_LONG[i].msg, CAVP_LONG[i].len);
        kat_unset(d); ad->oneshot(big, CAVP_LONG[i].len, d);
        check(ad, &s, d, CAVP_LONG[i].md, "length", CAVP_LONG[i].len, 0);
    }
    report(ad, &s);
    SET("CAVP SHA256Monte");
    {
        uint8_t m[96];
        memcpy(m, HOST_MONTE_SEED, 32);
        for (unsigned j = 0; j < 100; j++) {
            memcpy(m + 32, m, 32);
            memcpy(m + 64, m, 32);
            for (unsigned i = 3; i < 1003; i++) {
                kat_unset(d); ad->oneshot(m, 96, d);
                memmove(m, m + 32, 64);
                memcpy(m + 64, d, 32);
            }
            check(ad, &s, m + 64, MONTE_MD + 32 * j, "checkpoint", j, 0);
            memcpy(m, m + 64, 32);
        }
    }
    report(ad, &s);
    SET("generated lengths");
    pattern(big, 1u << 20);
    for (size_t i = 0; i < sizeof HOST_LENGTHS / sizeof HOST_LENGTHS[0]; i++) {
        kat_unset(d); ad->oneshot(big, HOST_LENGTHS[i], d);
        check(ad, &s, d, HOST_LENGTH_MD + 32 * i, "length", HOST_LENGTHS[i], 0);
    }
    report(ad, &s);
    SET("streaming splits");
    static const size_t chunks[] = { 1, 3, 55, 56, 63, 64, 65, 127, 128, 129 };
    for (size_t n = 0; n <= 256; n++) {
        for (size_t p = 0; p <= n; p++) {
            ad->init(ctx);
            ad->update(ctx, big, p);
            ad->update(ctx, big + p, n - p);
            kat_unset(d); ad->final(ctx, d);
            check(ad, &s, d, length_md(n), "length/split", n, p);
        }
        for (size_t c = 0; c < sizeof chunks / sizeof chunks[0]; c++) {
            stream(ad, big, n, chunks[c], d);
            check(ad, &s, d, length_md(n), "length/piece", n, chunks[c]);
        }
    }
    report(ad, &s);
    SET("edge cases");
    {
        static _Alignas(8) uint8_t buf[KAT_BUF];
        struct kat_set ks[KAT_NSETS];
        kat_run(ad, ctx, buf, ks);   /* its edge set: compared as a fold below and here by its count */
        static _Alignas(8) uint8_t u[256 + 8];
        for (size_t off = 1; off <= 3; off++)
            for (size_t n = 0; n <= 256; n++) {
                pattern(u + off, n);
                kat_unset(d); ad->oneshot(u + off, n, d);
                check(ad, &s, d, length_md(n), "offset/length one-shot", off, n);
                stream(ad, u + off, n, 64, d);
                check(ad, &s, d, length_md(n), "offset/length streamed", off, n);
            }
        s.n += ks[4].cases;
        if (memcmp(ks[4].fold, KAT_FOLDS + 32 * 4, 32) == 0)
            s.passed += ks[4].cases;
        else if (s.shown++ < 5)
            printf("FAIL %s: edge cases: the board's edge set's fold\n", ad->name);
    }
    report(ad, &s);
    SET("board sets");
    {
        static _Alignas(8) uint8_t buf[KAT_BUF];
        struct kat_set ks[KAT_NSETS];
        kat_run(ad, ctx, buf, ks);
        for (unsigned k = 0; k < KAT_NSETS; k++) {
            s.n += ks[k].cases;
            if (ks[k].cases == KAT_FOLD_COUNTS[k] && memcmp(ks[k].fold, KAT_FOLDS + 32 * k, 32) == 0)
                s.passed += ks[k].cases;
            else if (s.shown++ < 5)
                printf("FAIL %s: board set %s: %u cases, the fold differs\n", ad->name, KAT_SET_NAMES[k], ks[k].cases);
        }
    }
    report(ad, &s);
}

int main(void)
{
    for (size_t a = 0; a < sizeof ADAPTERS / sizeof ADAPTERS[0]; a++)
        one(ADAPTERS[a]);
    printf("crypto test: %zu adapters, %lu vectors, %lu failed\n", sizeof ADAPTERS / sizeof ADAPTERS[0], all_vectors,
           all_failed);
    return all_failed != 0;
}
