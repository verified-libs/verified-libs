/* The board's known-answer sets (kat.h): exactly the cases of bench/gen-vectors.py, in its order. */
#include <string.h>
#include "kat.h"
#include "ref_sha256.h"
#include "kat_cases.h"

uint8_t kat_pat(uint32_t i) { return (uint8_t)((i * 167u + 13u) ^ (i >> 8)); }

static void fill(uint8_t *p, uint32_t n, uint32_t start)
{
    for (uint32_t i = 0; i < n; i++)
        p[i] = kat_pat(start + i);
}

struct fold { ref_sha256_ctx c; uint32_t n; };

static void add(struct fold *f, const uint8_t d[32])
{
    ref_sha256_update(&f->c, d, 32);
    f->n++;
}

static void done(struct fold *f, struct kat_set *o)
{
    o->cases = f->n;
    ref_sha256_final(&f->c, o->fold);
}

/* the message at p (n bytes) in equal pieces of chunk, through init/update/final */
static void streamed(const sha256_adapter *ad, void *ctx, const uint8_t *p, uint32_t n, uint32_t chunk, uint8_t *d)
{
    ad->init(ctx);
    for (uint32_t i = 0; i < n; i += chunk)
        ad->update(ctx, p + i, n - i < chunk ? n - i : chunk);
    kat_unset(d); ad->final(ctx, d);
}

void kat_run(const sha256_adapter *ad, void *ctx, uint8_t *buf, struct kat_set out[KAT_NSETS])
{
    static const uint32_t counts[KAT_SETS] = KAT_COUNTS;
    (void)counts;
    struct fold f;
    uint8_t d[KAT_DIGEST_BUF];

    /* short: CAVP SHA256ShortMsg, one-shot */
    ref_sha256_init(&f.c); f.n = 0;
    for (uint32_t i = 0; i < sizeof SHORT_LEN / sizeof SHORT_LEN[0]; i++) {
        memcpy(buf, SHORT_MSG + SHORT_OFF[i], SHORT_LEN[i]);
        kat_unset(d); ad->oneshot(buf, SHORT_LEN[i], d);
        add(&f, d);
    }
    done(&f, &out[0]);

    /* monte: SHAVS 6.4, the first BOARD_MONTE checkpoints; M = MD[i-3] || MD[i-2] || MD[i-1] in buf */
    ref_sha256_init(&f.c); f.n = 0;
    memcpy(buf, MONTE_SEED, 32);
    for (uint32_t j = 0; j < BOARD_MONTE; j++) {
        memcpy(buf + 32, buf, 32);
        memcpy(buf + 64, buf, 32);
        for (uint32_t i = 3; i < 1003; i++) {
            kat_unset(d); ad->oneshot(buf, 96, d);
            memmove(buf, buf + 32, 64);
            memcpy(buf + 64, d, 32);
        }
        add(&f, buf + 64);
        memcpy(buf, buf + 64, 32);
    }
    done(&f, &out[1]);

    /* lengths: the pattern one-shot, then the long ones in 256-byte updates */
    ref_sha256_init(&f.c); f.n = 0;
    for (uint32_t i = 0; i < sizeof BOARD_LENGTHS / sizeof BOARD_LENGTHS[0]; i++) {
        fill(buf, BOARD_LENGTHS[i], 0);
        kat_unset(d); ad->oneshot(buf, BOARD_LENGTHS[i], d);
        add(&f, d);
    }
    for (uint32_t i = 0; i < sizeof BOARD_STREAMED / sizeof BOARD_STREAMED[0]; i++) {
        ad->init(ctx);
        for (uint32_t k = 0; k < BOARD_STREAMED[i]; k += 256) {
            fill(buf, 256, k);
            ad->update(ctx, buf, 256);
        }
        kat_unset(d); ad->final(ctx, d);
        add(&f, d);
    }
    done(&f, &out[2]);

    /* stream: equal pieces, then every two-piece split */
    ref_sha256_init(&f.c); f.n = 0;
    fill(buf, 256, 0);
    for (uint32_t n = 0; n <= STREAM_MAX; n++)
        for (uint32_t c = 0; c < sizeof STREAM_CHUNKS / sizeof STREAM_CHUNKS[0]; c++) {
            streamed(ad, ctx, buf, n, STREAM_CHUNKS[c], d);
            add(&f, d);
        }
    for (uint32_t s = 0; s < sizeof SPLIT_LENGTHS / sizeof SPLIT_LENGTHS[0]; s++)
        for (uint32_t p = 0; p <= SPLIT_LENGTHS[s]; p++) {
            ad->init(ctx);
            ad->update(ctx, buf, p);
            ad->update(ctx, buf + p, SPLIT_LENGTHS[s] - p);
            kat_unset(d); ad->final(ctx, d);
            add(&f, d);
        }
    done(&f, &out[3]);

    /* edge cases; (NULL, 0) only where the library documents it, a valid pointer with length 0 otherwise */
    const uint8_t *none = ad->null_len0_ok ? NULL : buf + KAT_BUF - 1;
    ref_sha256_init(&f.c); f.n = 0;
    kat_unset(d); ad->oneshot(none, 0, d); add(&f, d);                                  /* (NULL, 0) one-shot */
    ad->init(ctx); ad->update(ctx, none, 0); kat_unset(d); ad->final(ctx, d); add(&f, d);   /* (NULL, 0) update */
    fill(buf, 100, 0);                                                    /* an empty update between pieces */
    ad->init(ctx); ad->update(ctx, buf, 30); ad->update(ctx, none, 0); ad->update(ctx, buf + 30, 70);
    kat_unset(d); ad->final(ctx, d); add(&f, d);
    fill(buf, 120, 0);                                                    /* a used context initialised again */
    ad->init(ctx); ad->update(ctx, buf, 77); kat_unset(d); ad->final(ctx, d); add(&f, d);
    ad->init(ctx); ad->update(ctx, buf, 120); kat_unset(d); ad->final(ctx, d); add(&f, d);
    ad->init(ctx); ad->update(ctx, buf, 50); kat_unset(d); ad->final(ctx, d); add(&f, d);   /* a second message after final */
    if (!ad->reuse_after_final)
        ad->init(ctx);
    ad->update(ctx, buf, 90); kat_unset(d); ad->final(ctx, d); add(&f, d);
    for (uint32_t off = 1; off <= 3; off++)                               /* the input at offsets 1..3 */
        for (uint32_t i = 0; i < sizeof UNALIGNED_LENGTHS / sizeof UNALIGNED_LENGTHS[0]; i++) {
            uint32_t n = UNALIGNED_LENGTHS[i];
            fill(buf + off, n, 0);
            kat_unset(d); ad->oneshot(buf + off, n, d); add(&f, d);
            streamed(ad, ctx, buf + off, n, 64, d); add(&f, d);
        }
    fill(buf, 64, 0);                                                     /* the digest at offsets 1..3 */
    for (uint32_t off = 1; off <= 3; off++) {
        kat_unset(d); ad->oneshot(buf, 64, d + off);
        add(&f, d + off);
    }
    done(&f, &out[4]);
}
