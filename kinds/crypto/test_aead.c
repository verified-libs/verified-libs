/* The cryptographic-primitives kind's host test of an AEAD configuration (bench/hostbuild.py, where build.txt's line has
 * prim=...): built plain (-O2), with the address and undefined-behaviour sanitizers, and for i386 (a 32-bit size_t, as
 * on the boards). The answers are the published files' and, for the generated cases, OpenSSL's, which bench/gen-aead.py
 * first checked against every valid published case. We have no AEAD of our own to compare with; that this test can fail
 * is shown by bench/test_aead_control.py (adapters with one fault each).
 *
 * The host sets (names as the records and the pages carry them), each case sealed and opened unless it says otherwise:
 *   Wycheproof, valid         the file's valid cases, in every buffer form the library takes
 *   Wycheproof, changed tags  opened: refused, and the output as the library documents it
 *   RFC 8439 examples         2.8.2 and A.5
 *   generated lengths         message 0..200 with 0 and 12 bytes of additional data, additional data 0..200 with 0 and
 *                             64 bytes of message; 4096 bytes. In separate buffers where the library takes them
 *   in place                  the same, where the library takes both forms
 *   in place, host only       the same, where the boards give separate buffers (AEAD_HOST_IN_PLACE)
 *   in place, opened          the same, sealed into a second buffer and opened in place, where it documents only that
 *   streamed                  message 0..200 in pieces of 1, 15, 16, 17, 63, 64, 65 bytes, sealed and opened
 *                             (sealed only, "streamed, sealed", where the library streams in that direction alone)
 *   refusals                  opened after one change: each of the tag's bits; one bit of every byte of ciphertext,
 *                             additional data, nonce and key; ciphertext and additional data cut short to every length;
 *                             each tag bit in the streamed form too. Refused, and the output as documented
 *   shorter tags              for each tag length below 16 the library takes: sealed (the first bytes of the whole tag)
 *                             and opened, and refused with each bit changed (0 and 64 bytes of message)
 *   input shorter than the tag   0 to 15 bytes, for a call that takes ciphertext and tag as one input
 *   pointer offsets and repeated calls
 *                             every pointer at offsets 1..3; more messages on one key setup; a right message after a
 *                             refused one; NULL with length 0 where the library documents it; where there is a streamed
 *                             form, a streamed operation left after its start, in and after the additional data and in the
 *                             message, then a whole new message on the same context, streamed and by the one-call form
 *   block counter             Wycheproof's cases at the end of the 32-bit counter, through the library's own ChaCha20
 *   board sets                kat_aead.c's sets (as every bench image runs them), their folds against the generator's
 * For AES-GCM instead of RFC 8439's and the block counter's:
 *   NIST CAVP, encrypt; NIST CAVP, decrypt   every case of gcmtestvectors.zip (keys of 128, 192 and 256 bits, nonces of 1,
 *                             12 and 128 bytes, tags of 4 to 16), read from the file named as the program's argument
 *   counter wrap, ours        our own cases: the 32-bit block counter wraps inside messages of up to 8,208 bytes
 *                             (bench/gcm_wrap_vectors.py)
 *   long messages             1,048,584 bytes per key length, the block count past 65,535
 * For AES-CCM instead of them:
 *   NIST CAVP, encrypt; NIST CAVP, decrypt   every case of ccmtestvectors.zip (keys of 128, 192 and 256 bits, nonces of 7
 *                             to 13 bytes, tags of 4 to 16)
 *   nonce and tag lengths     every nonce length with every tag length, 0 and 64 bytes of message; refused with each bit of
 *                             the tag changed (in AES-CCM a shorter tag is another tag, so "shorter tags" is not run)
 *   long messages             65,519 to 65,537 bytes with nonces of 7, 12 and 13 bytes: around 2^16, the most a nonce of 13 allows
 *   long additional data      65,279 to 65,537 bytes: around 0xFF00, where its length is written in 6 bytes instead of 2
 *   too long for the nonce    65,536 and 65,537 bytes with a nonce of 13: an error, where the library documents one, and a
 *                             right message after it
 * Prints per set "KAT<TAB>adapter<TAB>set<TAB>vectors<TAB>passed", "NOT<TAB>adapter<TAB>set<TAB>vectors<TAB>why" for cases
 * the library does not take, "REFUSED<TAB>adapter<TAB>classes" (the output seen after a refused tag),
 * "LATER<TAB>adapter<TAB>set<TAB>vectors" (how many of a set's cases the test has had since tools-v1.21.43 only: a record made
 * before counts without them, bench/cryptohostverify.sh), the first failures
 * of a set with their case, and "aead test: ..., M vectors, F failed"; exits 1 on a failure. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "kat_aead.h"
#include "ref_sha256.h"
#include "kat_aead_host.h"

extern const aead_adapter VL_TEST_ADAPTER;
static const aead_adapter *const ad = &VL_TEST_ADAPTER;

#define LONG 4096u
static unsigned long all_vectors, all_failed;
static uint32_t seen;                          /* the classes of the output after a refused tag */
static _Alignas(16) uint8_t ctx[AEAD_CTX_MAX + 16];
/* each output in memory of its own (kat_aead.c gives the library exact copies in the address sanitizer's build) */
static uint8_t *X, *Y;

struct set { const char *name; unsigned long n, passed, shown; };
static struct set S;

static void begin(const char *name) { S = (struct set){ name, 0, 0, 0 }; }
static void ok(int good, const char *what, unsigned long a, unsigned long b, const char *why)
{
    S.n++;
    if (good) {
        S.passed++;
        return;
    }
    if (S.shown++ < 5)
        printf("FAIL %s: %s: %s %lu %lu: %s\n", ad->name, S.name, what, a, b, why);
}
static void report(void)
{
    if (S.n == 0)
        return;
    printf("KAT\t%s\t%s\t%lu\t%lu\n", ad->name, S.name, S.n, S.passed);
    all_vectors += S.n;
    all_failed += S.n - S.passed;
}
static void not_taken(const char *set, unsigned long n, const char *why)
{
    if (n)
        printf("NOT\t%s\t%s\t%lu\t%s\n", ad->name, set, n, why);
}

static void fill(uint8_t *p, uint32_t n, uint32_t start)
{
    for (uint32_t i = 0; i < n; i++)
        p[i] = aead_pat(start + i);
}

#define takes(k, n, t) kat_aead_takes(ad, k, n, t)      /* the library's own documentation decides what it is given */
static uint32_t key_setup(const uint8_t *key, uint32_t len)
{
    memset(ctx, 0xA5, AEAD_CTX_MAX);            /* a context is never handed over zeroed */
    return kat_aead_setup(ad, ctx, key, len);
}
#define FORMS(ip) for (int ip = ad->buffers == AEAD_IN_PLACE; ip <= (ad->buffers != AEAD_SEPARATE); ip++)

static uint8_t *room(uint8_t **p, uint32_t len)   /* len + guard bytes, exactly */
{
    free(*p);
    *p = malloc(len + KAT_AEAD_GUARD);
    if (*p == NULL)
        exit(2);
    return *p;
}

static uint8_t *copy_of(const uint8_t *p, uint32_t len)      /* exactly len bytes */
{
    uint8_t *c = malloc(len);
    if (c == NULL && len)
        exit(2);
    if (len)
        memcpy(c, p, len);
    return c;
}

/* why a sealed message is wrong, or NULL */
static const char *seal_is(const struct aead_msg *m, const uint8_t *ct, const uint8_t *tag, int ip)
{
    uint8_t t[KAT_AEAD_TAGBUF];
    if (ip && ad->buffers == AEAD_OPEN_IN_PLACE)
        return NULL;                            /* not documented: not done */
    uint32_t s = kat_aead_seal(ad, ctx, m, room(&X, m->len), t, ip);
    if (s) return s & AEAD_WROTE_PAST ? "seal wrote past an output" : "seal: an error";
    if (m->len && memcmp(X, ct, m->len)) return "seal: the ciphertext";
    return memcmp(t, tag, m->tag_len) ? "seal: the tag" : NULL;
}
static const char *open_is(struct aead_msg m, const uint8_t *ct, const uint8_t *tag, int ip)
{
    const uint8_t *plain = m.in;
    m.in = ct;
    uint32_t s = kat_aead_open(ad, ctx, &m, tag, room(&Y, m.len), ip);
    if (s) return s & AEAD_WROTE_PAST ? "open wrote past the output" : s == AEAD_REFUSED ? "open: refused" : "open: an error";
    return m.len && memcmp(Y, plain, m.len) ? "open: the plaintext" : NULL;
}
/* the output after a refusal, against what the library documents; plain: the right message, or NULL */
static const char *output_is(const struct aead_msg *m, const uint8_t *out, const uint8_t *plain, int ip)
{
    if (m->len < 16)                            /* too short to tell the classes apart */
        return NULL;
    uint32_t c = kat_aead_class(m, out, plain, ip);
    seen |= c;
    if (ad->after_refusal == AEAD_UNTOUCHED && c != AEAD_SEEN_UNTOUCHED) return "refused, but the output was written";
    if (ad->after_refusal == AEAD_ZEROED && c != AEAD_SEEN_ZEROED) return "refused, but the output is not zeroed";
    return NULL;
}
/* m->in is the (changed) ciphertext */
static const char *refused_is(const struct aead_msg *m, const uint8_t *tag, const uint8_t *plain, int ip)
{
    uint32_t s = kat_aead_open(ad, ctx, m, tag, room(&Y, m->len), ip);
    if (s != AEAD_REFUSED)
        return s & AEAD_WROTE_PAST ? "open wrote past the output" : s == AEAD_OK ? "open: accepted" : "open: an error, not a refusal";
    return output_is(m, Y, plain, ip);
}

static struct aead_msg of(const struct aead_vec *v, const uint8_t *blob, const uint8_t **ct, const uint8_t **tag)
{
    const uint8_t *p = blob + v->at;
    struct aead_msg m = { .key = p, .nonce = p + v->key_len, .key_len = v->key_len, .nonce_len = v->nonce_len,
                          .aad_len = v->aad_len, .len = v->len, .tag_len = v->tag_len };
    m.aad = m.nonce + m.nonce_len;
    m.in = m.aad + m.aad_len;
    *ct = m.in + m.len;
    *tag = *ct + m.len;
    return m;
}

static void published(const char *name, const struct aead_vec *v, unsigned long n, const uint8_t *blob, uint32_t nots)
{
    begin(name);
    for (unsigned long i = 0; i < n; i++) {
        const uint8_t *ct, *tag;
        struct aead_msg m = of(&v[i], blob, &ct, &tag);
        if (!takes(m.key_len, m.nonce_len, m.tag_len)) {
            nots++;
            continue;
        }
        const char *why = NULL;
        if (key_setup(m.key, m.key_len)) why = "the key setup";
        FORMS(ip) {
            if (v[i].valid) {
                if (!why) why = seal_is(&m, ct, tag, ip);
                if (!why) why = open_is(m, ct, tag, ip);
            } else {
                struct aead_msg c = m;
                c.in = ct;
                if (!why) why = refused_is(&c, tag, m.in, ip);
            }
        }
        ok(why == NULL, v[i].id, m.aad_len, m.len, why ? why : "");
    }
    report();
    not_taken(name, nots, "a key, nonce or tag length the library does not take");
}

#define NPIECES 7
static const uint32_t PIECES[NPIECES] = { 1, 15, 16, 17, 63, 64, 65 };
#define L (HOST_AEAD_LENGTHS + 1)

struct tables {
    const uint8_t *gen, *longest, *part;
    const struct aead_vec *edge;                /* board set 0, and its blob */
    unsigned long nedge;
    const uint8_t *edge_blob;
    const struct aead_sets *sets;               /* board sets 1 to 4 per set of key lengths */
    unsigned long nsets;
    uint32_t nkeys, keys[2], nonce_len;
};

/* the generated case i of key length k, in bench/gen-aead.py's order; its answer (ciphertext, tag) */
static uint8_t gkey[32], gnonce[16], gaad[HOST_AEAD_LENGTHS + 16], gmsg[LONG];
static uint32_t gmsg_len(uint32_t i) { uint32_t q = i / L; return q < 2 ? i % L : q == 2 ? 0 : 64; }
static uint32_t gaad_len(uint32_t i) { uint32_t q = i / L; return q == 0 ? 0 : q == 1 ? 12 : i % L; }
static const uint8_t *answer(const struct tables *t, uint32_t k, uint32_t i)
{
    const uint8_t *p = t->gen;
    for (uint32_t kk = 0; kk <= k; kk++)
        for (uint32_t j = 0; j < 4 * L; j++) {
            if (kk == k && j == i)
                return p;
            p += gmsg_len(j) + 16;
        }
    return NULL;
}
static struct aead_msg gen_msg(const struct tables *t, uint32_t k, uint32_t i)
{
    fill(gkey, t->keys[k], 1000);
    fill(gnonce, t->nonce_len, 2000 + i);
    fill(gaad, sizeof gaad, 5000);
    fill(gmsg, sizeof gmsg, 7000);
    return (struct aead_msg){ .key = gkey, .nonce = gnonce, .aad = gaad, .in = gmsg, .key_len = t->keys[k],
                              .nonce_len = t->nonce_len, .aad_len = gaad_len(i), .len = gmsg_len(i), .tag_len = 16 };
}

static void lengths(const struct tables *t, const char *name, int ip)
{
    begin(name);
    for (uint32_t k = 0; k < t->nkeys; k++) {
        if (!takes(t->keys[k], t->nonce_len, 16))
            continue;
        for (uint32_t i = 0; i < 4 * L; i++) {
            struct aead_msg m = gen_msg(t, k, i);
            const uint8_t *ct = answer(t, k, i);
            const char *why = key_setup(m.key, m.key_len) ? "the key setup" : seal_is(&m, ct, ct + m.len, ip);
            if (!why) why = open_is(m, ct, ct + m.len, ip);
            ok(why == NULL, "additional data/message", m.aad_len, m.len, why ? why : "");
        }
        if (k == 0) {
            struct aead_msg m = gen_msg(t, 0, 0);
            m.len = LONG;
            m.aad_len = 12;
            const char *why = key_setup(m.key, m.key_len) ? "the key setup" : seal_is(&m, t->longest, t->longest + LONG, ip);
            if (!why) why = open_is(m, t->longest, t->longest + LONG, ip);
            ok(why == NULL, "additional data/message", m.aad_len, m.len, why ? why : "");
        }
    }
    report();
}

/* how many vectors lengths() has for the library, and streamed() */
static unsigned long count(const struct tables *t, unsigned long per_key, unsigned long once)
{
    unsigned long n = takes(t->keys[0], t->nonce_len, 16) ? once : 0;
    for (uint32_t k = 0; k < t->nkeys; k++)
        n += takes(t->keys[k], t->nonce_len, 16) ? per_key : 0;
    return n;
}

static void streamed(const struct tables *t)
{
    begin(ad->start && ad->flags & AEAD_STREAM_SEALS ? "streamed, sealed" : "streamed");
    if (ad->start == NULL) {
        not_taken(S.name, count(t, L * NPIECES, 0), "the library has no streamed form");
        return;
    }
    for (uint32_t k = 0; k < t->nkeys; k++)
        for (uint32_t n = 0; n < L && takes(t->keys[k], t->nonce_len, 16); n++)
            for (uint32_t j = 0; j < NPIECES; j++) {
                struct aead_msg m = gen_msg(t, k, L + n);           /* 12 bytes of additional data */
                const uint8_t *ct = answer(t, k, L + n);
                uint8_t tag[KAT_AEAD_TAGBUF];
                const char *why = NULL;
                memset(ctx, 0xA5, AEAD_CTX_MAX);
                if (kat_aead_streamed(ad, ctx, &m, 0, PIECES[j], room(&X, m.len), tag)) why = "seal: an error, or past an output";
                else if (m.len && memcmp(X, ct, m.len)) why = "seal: the ciphertext";
                else if (memcmp(tag, ct + m.len, 16)) why = "seal: the tag";
                memset(ctx, 0xA5, AEAD_CTX_MAX);
                m.in = ct;
                memcpy(tag, ct + m.len, 16);
                if (ad->flags & AEAD_STREAM_SEALS) {
                    ok(why == NULL, "message/piece", n, PIECES[j], why ? why : "");
                    continue;
                }
                if (!why && kat_aead_streamed(ad, ctx, &m, 1, PIECES[j], room(&Y, m.len), tag)) why = "open: refused, or an error";
                if (!why && m.len && memcmp(Y, gmsg, m.len)) why = "open: the plaintext";
                ok(why == NULL, "message/piece", n, PIECES[j], why ? why : "");
            }
    report();
    if (ad->flags & AEAD_STREAM_SEALS)
        not_taken("streamed, opened", S.n, "the library opens in one call only");
}

static void refusals(const struct tables *t)
{
    begin("refusals");
    for (uint32_t k = 0; k < t->nkeys; k++) {
        if (!takes(t->keys[k], t->nonce_len, 16))
            continue;
        const uint32_t i = 3 * L + 12;                              /* 12 bytes of additional data, 64 of message */
        struct aead_msg m = gen_msg(t, k, i);
        const uint8_t *right = answer(t, k, i);
        uint8_t ct[64], tag[16];
        const char *why;
#define TRY(what, a, b, plain) FORMS(ip) { why = key_setup(m.key, m.key_len) ? "the key setup" : refused_is(&m, tag, plain, ip); \
                                           ok(why == NULL, what, a, b, why ? why : ""); }
        memcpy(ct, right, 64);
        memcpy(tag, right + 64, 16);
        m.in = ct;
        for (uint32_t b = 0; b < 128; b++) {
            tag[b / 8] ^= (uint8_t)(1u << (b % 8));
            TRY("tag bit", b, 0, gmsg)
            if (ad->start && !(ad->flags & AEAD_STREAM_SEALS)) {
                uint8_t c[KAT_AEAD_TAGBUF];
                memcpy(c, tag, 16);
                memset(ctx, 0xA5, AEAD_CTX_MAX);
                ok(kat_aead_streamed(ad, ctx, &m, 1, 16, room(&Y, 64), c) == AEAD_REFUSED, "tag bit, streamed", b, 0, "not refused");
            }
            tag[b / 8] ^= (uint8_t)(1u << (b % 8));
        }
        for (uint32_t b = 0; b < 64; b++) { ct[b] ^= (uint8_t)(1u << (b % 8)); TRY("ciphertext byte", b, 0, NULL) ct[b] ^= (uint8_t)(1u << (b % 8)); }
        for (uint32_t b = 0; b < 12; b++) { gaad[b] ^= (uint8_t)(1u << (b % 8)); TRY("additional data byte", b, 0, gmsg) gaad[b] ^= (uint8_t)(1u << (b % 8)); }
        for (uint32_t b = 0; b < m.nonce_len; b++) { gnonce[b] ^= (uint8_t)(1u << (b % 8)); TRY("nonce byte", b, 0, NULL) gnonce[b] ^= (uint8_t)(1u << (b % 8)); }
        for (uint32_t b = 0; b < m.key_len; b++) { gkey[b] ^= (uint8_t)(1u << (b % 8)); TRY("key byte", b, 0, NULL) gkey[b] ^= (uint8_t)(1u << (b % 8)); }
        for (m.len = 0; m.len < 64; m.len++) { TRY("ciphertext cut to", m.len, 0, gmsg) }
        m.len = 64;
        for (m.aad_len = 0; m.aad_len < 12; m.aad_len++) { TRY("additional data cut to", m.aad_len, 0, gmsg) }
#undef TRY
    }
    report();
}

static void shorter_tags(const struct tables *t)
{
    begin("shorter tags");
    for (uint32_t k = 0; k < t->nkeys && ad->primitive != AEAD_AES_CCM; k++)   /* a shorter CCM tag is another tag */
        for (uint32_t tl = 1; tl < 16; tl++) {
            if (!takes(t->keys[k], t->nonce_len, tl))
                continue;
            for (uint32_t j = 0; j < 2; j++) {
                uint32_t i = j ? 3 * L + 12 : 2 * L + 12;           /* 12 bytes of additional data; 64 or 0 of message */
                struct aead_msg m = gen_msg(t, k, i);
                const uint8_t *ct = answer(t, k, i);
                uint8_t tag[16];
                int ip = ad->buffers == AEAD_IN_PLACE;
                m.tag_len = tl;
                const char *why = key_setup(m.key, m.key_len) ? "the key setup" : seal_is(&m, ct, ct + m.len, ip);
                if (!why) why = open_is(m, ct, ct + m.len, ip);
                ok(why == NULL, "tag length/message", tl, m.len, why ? why : "");
                m.in = ct;
                memcpy(tag, ct + m.len, 16);
                for (uint32_t b = 0; b < 8 * tl; b++) {
                    tag[b / 8] ^= (uint8_t)(1u << (b % 8));
                    why = refused_is(&m, tag, gmsg, ip);
                    ok(why == NULL, "tag length/bit", tl, b, why ? why : "");
                    tag[b / 8] ^= (uint8_t)(1u << (b % 8));
                }
            }
        }
    report();
}

static void joined(const struct tables *t)
{
    begin("input shorter than the tag");
    if (ad->open_joined == NULL)
        return;
    struct aead_msg m = gen_msg(t, 0, 3 * L + 12);
    const uint8_t *right = answer(t, 0, 3 * L + 12);
    for (uint32_t n = 0; n < 16; n++) {
        uint8_t *in = copy_of(right + 64, n), *key = copy_of(m.key, m.key_len), *nonce = copy_of(m.nonce, m.nonce_len);
        uint8_t *aad = copy_of(m.aad, m.aad_len), *out = room(&Y, 64);
        ok(ad->open_joined(key, nonce, aad, m.aad_len, in, n, out) == AEAD_REFUSED, "input of", n, 0, "not refused");
        free(in); free(key); free(nonce); free(aad);
    }
    report();
}

/* A streamed operation of 40 bytes of additional data and 48 of message left at one of five points, then a new message on the
 * context as it was left: its start (or the library's key setup and the one call) is all that comes between */
static unsigned long left_operations(const struct tables *t)      /* part of the set under way; how many cases it added */
{
    const unsigned long before = S.n;
    unsigned long nots = 0;
    static const uint32_t NEXT[5][2] = { { 0, 0 }, { 0, 64 }, { 12, 0 }, { 12, 64 }, { 12, 17 } };   /* additional data, message */
    if (ad->start == NULL)                      /* "streamed" says so */
        return 0;
    for (uint32_t k = 0; k < t->nkeys; k++)
        for (uint32_t j = 0; j < 5 * 5 * 4 && takes(t->keys[k], t->nonce_len, 16); j++) {
            const uint32_t left = j % 5, a = NEXT[j / 5 % 5][0], n = NEXT[j / 5 % 5][1], how = j / 25;
            const uint32_t opens = how & 1, one = how >> 1;                 /* the operation left; the new message's form */
            const uint32_t i = n == 0 ? 2 * L + a : a ? L + n : n;          /* the generated case with these lengths */
            const char *why = NULL;
            if ((left == 1 && !(ad->flags & AEAD_AAD_PIECES)) || (opens && ad->flags & AEAD_STREAM_SEALS))
                continue;                       /* no such point */
            if (ad->flags & AEAD_END_FIRST) {
                nots++;
                continue;
            }
            struct aead_msg m = gen_msg(t, k, 7);                           /* another nonce than the new message's */
            uint8_t sink[128], tag[KAT_AEAD_TAGBUF];
            memset(ctx, 0xA5, AEAD_CTX_MAX);
            if (ad->start(ctx, (int)opens, m.key, m.key_len, m.nonce, m.nonce_len, 40, 48, 16)) why = "the first start";
            if (!why && left >= 1 && ad->aad(ctx, (int)opens, m.aad, left == 1 ? 17 : 40)) why = "the first additional data";
            memcpy(sink, m.in, 48);
            if (!why && left >= 3 && ad->update(ctx, (int)opens, ad->buffers == AEAD_IN_PLACE ? sink : m.in, left == 3 ? 16 : 17, sink) == AEAD_FAILED)
                why = "the first message";
            m = gen_msg(t, k, i);
            const uint8_t *ct = answer(t, k, i);
            if (one) {
                const int ip = ad->buffers == AEAD_IN_PLACE;
                if (!why && kat_aead_setup(ad, ctx, m.key, m.key_len)) why = "the key setup";
                if (!why) why = seal_is(&m, ct, ct + m.len, ip);
                if (!why) why = open_is(m, ct, ct + m.len, ip);
            } else {
                if (!why && kat_aead_streamed(ad, ctx, &m, 0, 16, room(&X, m.len), tag)) why = "seal: an error, or past an output";
                if (!why && ((m.len && memcmp(X, ct, m.len)) || memcmp(tag, ct + m.len, 16))) why = "seal: the answer";
                if (!why && !(ad->flags & AEAD_STREAM_SEALS)) {             /* and left again before the new message is opened */
                    m = gen_msg(t, k, 7);
                    if (ad->start(ctx, (int)opens, m.key, m.key_len, m.nonce, m.nonce_len, 40, 48, 16)
                        || (left >= 2 && ad->aad(ctx, (int)opens, m.aad, 40))) why = "the first start";
                    m = gen_msg(t, k, i);
                    m.in = ct;
                    memcpy(tag, ct + m.len, 16);
                    if (!why && kat_aead_streamed(ad, ctx, &m, 1, 16, room(&Y, m.len), tag)) why = "open: refused, or an error";
                    if (!why && m.len && memcmp(Y, gmsg, m.len)) why = "open: the plaintext";
                }
            }
            ok(why == NULL, "left at/new message", left, j / 5 % 5, why ? why : "");
        }
    memset(ctx, 0xA5, AEAD_CTX_MAX);            /* nothing of the last one for the sets that follow */
    not_taken(S.name, nots, "the library documents that an operation must be ended first");
    return S.n - before;
}

static void edges(const struct tables *t)
{
    static const uint32_t LEN[] = { 0, 1, 15, 16, 17, 32, 63, 64, 65, 128, 200 };
    begin("pointer offsets and repeated calls");
    for (uint32_t k = 0; k < t->nkeys; k++) {
        if (!takes(t->keys[k], t->nonce_len, 16))
            continue;
        const char *why;
        /* every pointer at offsets 1..3: key, nonce, additional data, input, output, tag */
        for (uint32_t which = 0; which < 6; which++)
            for (uint32_t off = 1; off <= 3; off++)
                for (uint32_t j = 0; j < sizeof LEN / sizeof LEN[0]; j++) {
                    static _Alignas(16) uint8_t u[LONG], o[LONG], tg[64];
                    struct aead_msg m = gen_msg(t, k, L + LEN[j]);
                    const uint8_t *ct = answer(t, k, L + LEN[j]);
                    const uint8_t **p[4] = { &m.key, &m.nonce, &m.aad, &m.in };
                    uint32_t len[4] = { m.key_len, m.nonce_len, m.aad_len, m.len }, oo = which == 4 ? off : 0, to = which == 5 ? off : 0;
                    if (which < 4) { memcpy(u + off, *p[which], len[which]); *p[which] = u + off; }
                    int ip = ad->buffers == AEAD_IN_PLACE;
                    why = key_setup(m.key, m.key_len) ? "the key setup" : NULL;
                    if (!why && kat_aead_seal(ad, ctx, &m, o + oo, tg + to, ip)) why = "seal: an error, or past an output";
                    if (!why && ((m.len && memcmp(o + oo, ct, m.len)) || memcmp(tg + to, ct + m.len, 16))) why = "seal: the answer";
                    if (!why) {
                        static _Alignas(16) uint8_t v[LONG], w[LONG];
                        uint32_t io = which == 3 ? off : 0;
                        memcpy(v + io, ct, m.len);
                        m.in = v + io;
                        if (kat_aead_open(ad, ctx, &m, tg + to, w + oo, ip)) why = "open: refused, or an error";
                        else if (m.len && memcmp(w + oo, gmsg, m.len)) why = "open: the plaintext";
                    }
                    ok(why == NULL, "pointer/offset", which, off, why ? why : "");
                }
        /* more messages on one key setup, a refused one between them: every one as if alone */
        struct aead_msg m = gen_msg(t, k, 0);
        why = key_setup(m.key, m.key_len) ? "the key setup" : NULL;
        for (uint32_t j = 0; j < 3 * (sizeof LEN / sizeof LEN[0]); j++) {
            uint32_t i = L + LEN[j / 3];
            const uint8_t *ct = answer(t, k, i);
            m = gen_msg(t, k, i);
            int ip = ad->buffers == AEAD_IN_PLACE;
            const char *w = why;
            if (!w && j % 3 != 1) w = seal_is(&m, ct, ct + m.len, ip);
            if (!w && j % 3 != 1) w = open_is(m, ct, ct + m.len, ip);
            if (!w && j % 3 == 1) {
                uint8_t bad[16];
                memcpy(bad, ct + m.len, 16);
                bad[j % 16] ^= 0x40;
                struct aead_msg c = m;
                c.in = ct;
                w = refused_is(&c, bad, gmsg, ip);
            }
            ok(w == NULL, "message on one key setup", j, m.len, w ? w : "");
        }
        /* NULL with length 0, only where documented */
        for (uint32_t which = AEAD_NULL_AAD; which <= AEAD_NULL_MSG; which++) {
            if (!(ad->null_len0_ok & which))
                continue;
            uint32_t i = which == AEAD_NULL_AAD ? 64 : 2 * L + 12;
            const uint8_t *ct = answer(t, k, i);
            uint8_t tg[KAT_AEAD_TAGBUF], *out = which == AEAD_NULL_MSG ? NULL : room(&X, 64);
            m = gen_msg(t, k, i);
            if (which == AEAD_NULL_AAD) m.aad = NULL; else m.in = NULL;
            int ip = ad->buffers == AEAD_IN_PLACE;                  /* then the output holds the input before the call */
            if (ip && m.len) memcpy(out, m.in, m.len);
            why = key_setup(m.key, m.key_len) ? "the key setup" : NULL;
            if (!why && kat_aead_call(ad, ctx, 0, &m, out, tg, ip)) why = "seal: an error";
            if (!why && ((m.len && memcmp(X, ct, m.len)) || memcmp(tg, ct + m.len, 16))) why = "seal: the answer";
            if (which == AEAD_NULL_AAD) { m.in = ct; out = room(&Y, 64); if (ip) memcpy(out, ct, m.len); }
            memcpy(tg, ct + m.len, 16);
            if (!why && kat_aead_call(ad, ctx, 1, &m, out, tg, ip)) why = "open: refused, or an error";
            if (!why && m.len && memcmp(Y, gmsg, m.len)) why = "open: the plaintext";
            ok(why == NULL, "NULL with length 0", which, 0, why ? why : "");
        }
    }
    const unsigned long later = left_operations(t);
    report();
    if (later)
        printf("LATER\t%s\t%s\t%lu\n", ad->name, S.name, later);
}

static void block_counter(const struct aead_vec *v, unsigned long n, const uint8_t *blob)
{
    unsigned long no = 0, last = 0;
    begin("block counter");
    if (ad->keystream == NULL) {
        not_taken(S.name, n, "the library has no ChaCha20 call with a start counter");
        return;
    }
    for (unsigned long i = 0; i < n; i++) {
        const uint8_t *ct, *tag;
        struct aead_msg m = of(&v[i], blob, &ct, &tag);
        if (!v[i].valid && !(ad->flags & AEAD_COUNTER_REFUSES)) {
            no++;
            continue;
        }
        if (v[i].valid && (ad->flags & AEAD_COUNTER_NOT_LAST) && m.len > 64u * (0xFFFFFFFFu - v[i].counter)) {
            last++;
            continue;
        }
        uint8_t *o = room(&X, m.len), *key = copy_of(m.key, m.key_len), *nonce = copy_of(m.nonce, m.nonce_len), *in = copy_of(m.in, m.len);
        uint32_t s = ad->keystream(key, nonce, v[i].counter, in, m.len, o);
        free(key); free(nonce); free(in);
        ok(v[i].valid ? s == AEAD_OK && (!m.len || !memcmp(o, ct, m.len)) : s != AEAD_OK, "counter/length", v[i].counter, m.len,
           v[i].valid ? "the answer" : "not refused");
    }
    report();
    not_taken(S.name, no, "a counter that would wrap, where the library documents no refusal");
    not_taken(S.name, last, "the key stream's last block, which the library documents it does not give");
}

static void board_sets(const struct tables *t)
{
    static uint8_t a[KAT_AEAD_BUF], b[KAT_AEAD_BUF];
    struct kat_aead_result r;
    static const char *const NAMES[KAT_AEAD_NSETS] = { "stored cases", "generated lengths", "in place", "streamed", "refused tags" };
    begin("board sets");
    kat_aead_run(ad, ctx, a, b, AEAD_BLOCK, &r);
    ok(r.found && memcmp(r.vectors_sha256, t->part, 32) == 0, "the vector block", 0, 0, "not found, or its SHA-256");
    seen |= r.refused_output;
    /* what the board owes: of the stored cases those of the library's lengths, of the others its key lengths' sets */
    uint32_t counts[KAT_AEAD_NSETS] = { 0 }, mask = 0;
    uint8_t folds[KAT_AEAD_NSETS][32] = { { 0 } };
    ref_sha256_ctx h;
    ref_sha256_init(&h);
    for (unsigned long i = 0; i < t->nedge; i++) {
        const uint8_t *ct, *tag, zero = 0;
        struct aead_msg m = of(&t->edge[i], t->edge_blob, &ct, &tag);
        if (!takes(m.key_len, m.nonce_len, m.tag_len))
            continue;
        ref_sha256_update(&h, &zero, 1);
        ref_sha256_update(&h, ct, m.len + m.tag_len);
        ref_sha256_update(&h, &zero, 1);
        ref_sha256_update(&h, m.in, m.len);
        counts[0]++;
    }
    ref_sha256_final(&h, folds[0]);
    for (uint32_t k = 0; k < t->nkeys; k++)
        mask |= ad->key_lens & AEAD_KEY(t->keys[k]);
    for (unsigned long i = 0; i < t->nsets; i++)
        if (t->sets[i].key_lens == mask) {
            memcpy(counts + 1, t->sets[i].counts, sizeof t->sets[i].counts);
            memcpy(folds[1], t->sets[i].folds, sizeof t->sets[i].folds);
        }
    if (counts[1] == 0)   /* a fault of the generator's or the adapter's, and no case: counted only when it is one */
        ok(0, "the library's key lengths", mask, 0, "no expected answers for them");
    for (unsigned k = 0; k < KAT_AEAD_NSETS; k++) {
        int none = (k == 2 && ad->buffers != AEAD_BOTH) || (k == 3 && ad->start == NULL);
        if (none && r.set[k].cases == 0)
            continue;
        int good = r.set[k].cases == counts[k] && memcmp(r.set[k].fold, folds[k], 32) == 0;
        S.n += counts[k];
        if (good)
            S.passed += counts[k];
        else if (S.shown++ < 5)
            printf("FAIL %s: board set %s: %u cases, or the fold differs\n", ad->name, NAMES[k], r.set[k].cases);
    }
    report();
}

/* NIST's cases (bench/gen-aead.py, kat_aead_nist.bin) */
static void nist(const char *path)
{
    static const char *const NAMES[2] = { "NIST CAVP, encrypt", "NIST CAVP, decrypt" };
    FILE *f = path ? fopen(path, "rb") : NULL;
    if (f == NULL || fseek(f, 0, SEEK_END)) {
        printf("FAIL %s: NIST's cases cannot be read (%s)\n", ad->name, path ? path : "no file named");
        exit(2);
    }
    long size = ftell(f);
    uint8_t *all = malloc((size_t)size);
    rewind(f);
    if (all == NULL || fread(all, 1, (size_t)size, f) != (size_t)size)
        exit(2);
    fclose(f);
    for (int opened = 0; opened < 2; opened++) {
        unsigned long nots = 0;
        begin(NAMES[opened]);
        for (const uint8_t *p = all; p < all + size; ) {
            struct aead_msg m = { .key = p + 8, .key_len = p[1], .nonce_len = p[2], .tag_len = p[3],
                                  .aad_len = p[4] | (uint32_t)p[5] << 8, .len = p[6] | (uint32_t)p[7] << 8 };
            const int what = p[0];
            const char *why = NULL;
            m.nonce = m.key + m.key_len;
            m.aad = m.nonce + m.nonce_len;
            m.in = m.aad + m.aad_len;
            const uint8_t *ct = m.in + m.len, *tag = ct + m.len;
            p = tag + m.tag_len;
            if ((what != 0) != opened)
                continue;
            if (!takes(m.key_len, m.nonce_len, m.tag_len)) {
                nots++;
                continue;
            }
            if (key_setup(m.key, m.key_len)) why = "the key setup";
            FORMS(ip) {
                struct aead_msg c = m;
                c.in = ct;
                if (!why && what == 0) why = seal_is(&m, ct, tag, ip);
                if (!why && what == 1) why = open_is(m, ct, tag, ip);
                if (!why && what == 2) why = refused_is(&c, tag, NULL, ip);
            }
            ok(why == NULL, "nonce/message", m.nonce_len, m.len, why ? why : "");
        }
        report();
        not_taken(NAMES[opened], nots, "a key, nonce or tag length the library does not take");
    }
    free(all);
}

/* the answers compared by their SHA-256, the opened message with the pattern */
static void far_messages(const struct tables *t, const uint8_t *sha256)
{
    begin("long messages");
    for (uint32_t k = 0; k < t->nkeys; k++) {
        struct aead_msg m = gen_msg(t, k, L);                       /* the nonce of case 0, 12 bytes of additional data */
        if (!takes(m.key_len, m.nonce_len, 16))
            continue;
        uint8_t *msg = malloc(GCM_FAR), *ct = malloc(GCM_FAR), tag[KAT_AEAD_TAGBUF], d[32];
        if (msg == NULL || ct == NULL)
            exit(2);
        fill(gnonce, m.nonce_len, 2000);
        fill(msg, GCM_FAR, 7000);
        m.in = msg;
        m.len = GCM_FAR;
        m.aad_len = 12;
        FORMS(ip) {
            const char *why = key_setup(m.key, m.key_len) ? "the key setup" : NULL;
            const int sip = ip && ad->buffers != AEAD_OPEN_IN_PLACE;
            ref_sha256_ctx h;
            if (!why && kat_aead_seal(ad, ctx, &m, room(&X, m.len), tag, sip)) why = "seal: an error, or past an output";
            memcpy(ct, X, m.len);
            ref_sha256_init(&h);
            ref_sha256_update(&h, ct, m.len);
            ref_sha256_update(&h, tag, 16);
            ref_sha256_final(&h, d);
            if (!why && memcmp(d, sha256 + 32 * k, 32)) why = "seal: the answer";
            if (!why) why = open_is(m, ct, tag, ip);
            ok(why == NULL, "key/message", m.key_len, m.len, why ? why : "");
        }
        free(msg);
        free(ct);
    }
    report();
}

/* AES-CCM's lengths: every nonce length with every tag length, the answers in CCM_LENS (bench/gen-aead.py ccm_tables) */
static void ccm_lengths(const struct tables *t)
{
    const uint8_t *ct = CCM_LENS;
    unsigned long nots = 0;
    begin("nonce and tag lengths");
    for (uint32_t k = 0; k < t->nkeys; k++)
        for (uint32_t nl = 7; nl <= 13; nl++)
            for (uint32_t tl = 4; tl <= 16; tl += 2)
                for (uint32_t len = 0; len <= 64; ct += len + tl, len += 64) {
                    struct aead_msg m = gen_msg(t, k, 0);
                    uint8_t tag[16];
                    const char *why = NULL;
                    if (!takes(m.key_len, nl, tl)) {
                        nots += 1 + 8 * tl;
                        continue;
                    }
                    fill(gnonce, nl, 2000);
                    m.nonce_len = nl;
                    m.tag_len = tl;
                    m.aad_len = 12;
                    m.len = len;
                    if (key_setup(m.key, m.key_len)) why = "the key setup";
                    FORMS(ip) {
                        if (!why) why = seal_is(&m, ct, ct + len, ip);
                        if (!why) why = open_is(m, ct, ct + len, ip);
                    }
                    ok(why == NULL, "nonce/tag length", nl, tl, why ? why : "");
                    m.in = ct;
                    memcpy(tag, ct + len, tl);
                    for (uint32_t b = 0; b < 8 * tl; b++) {
                        tag[b / 8] ^= (uint8_t)(1u << (b % 8));
                        why = refused_is(&m, tag, gmsg, ad->buffers == AEAD_IN_PLACE);
                        ok(why == NULL, "nonce/tag length, a tag bit", nl, tl, why ? why : "");
                        tag[b / 8] ^= (uint8_t)(1u << (b % 8));
                    }
                }
    report();
    not_taken("nonce and tag lengths", nots, "a key, nonce or tag length the library does not take");
}

/* sealed, the ciphertext and tag compared by their SHA-256, and opened again */
static const char *ccm_far(struct aead_msg *m, const uint8_t *sha256, int opened)
{
    const char *why = key_setup(m->key, m->key_len) ? "the key setup" : NULL;
    uint8_t *ct = malloc(m->len + 1), tag[KAT_AEAD_TAGBUF], d[32];
    if (ct == NULL)
        exit(2);
    FORMS(ip) {
        ref_sha256_ctx h;
        if (!why && kat_aead_seal(ad, ctx, m, room(&X, m->len), tag, ip && ad->buffers != AEAD_OPEN_IN_PLACE)) why = "seal: an error, or past an output";
        if (why)
            break;
        memcpy(ct, X, m->len);
        ref_sha256_init(&h);
        ref_sha256_update(&h, ct, m->len);
        ref_sha256_update(&h, tag, 16);
        ref_sha256_final(&h, d);
        why = memcmp(d, sha256, 32) ? "seal: the answer" : opened ? open_is(*m, ct, tag, ip) : NULL;
    }
    free(ct);
    return why;
}

#define CCM_MOST 65537u
static void ccm_long(const struct tables *t)
{
    static uint8_t big[CCM_MOST];
    const uint32_t nm = sizeof CCM_LONG_OF / sizeof CCM_LONG_OF[0], na = sizeof CCM_AAD_OF / sizeof CCM_AAD_OF[0];
    static const char *const LEN = "a key, nonce or tag length the library does not take", *const FAR = "longer than the library takes in one call";
    unsigned long lens = 0, far = 0, sealed = 0;
    begin("long messages");
    for (uint32_t k = 0; k < t->nkeys; k++)
        for (uint32_t j = 0; j < nm; j++) {
            struct aead_msg m = gen_msg(t, k, 0);
            m.nonce_len = CCM_LONG_OF[j][0];
            m.len = CCM_LONG_OF[j][1];
            m.aad_len = 12;
            if (!takes(m.key_len, m.nonce_len, 16)) { lens++; continue; }
            if (ad->max_call && m.len > ad->max_call) { far++; continue; }
            fill(gnonce, m.nonce_len, 2000);
            fill(big, m.len, 7000);
            m.in = big;
            const int opened = !ad->open_max || m.len <= ad->open_max;
            sealed += !opened;
            const char *why = ccm_far(&m, CCM_LONG_SHA256 + 32 * (k * nm + j), opened);
            ok(why == NULL, "nonce/message", m.nonce_len, m.len, why ? why : "");
        }
    report();
    not_taken("long messages", lens, LEN);
    not_taken("long messages", far, FAR);
    not_taken("long messages, opened", sealed, "longer than the library opens in one call");
    lens = far = 0;
    begin("long additional data");
    for (uint32_t k = 0; k < t->nkeys; k++)
        for (uint32_t j = 0; j < na; j++) {
            struct aead_msg m = gen_msg(t, k, 0);
            const uint64_t most = ad->aad_max ? ad->aad_max : ad->max_call;
            m.aad_len = CCM_AAD_OF[j];
            m.len = 64;
            if (!takes(m.key_len, m.nonce_len, 16)) { lens++; continue; }
            if (most && m.aad_len > most) { far++; continue; }
            fill(big, m.aad_len, 5000);
            m.aad = big;
            const char *why = ccm_far(&m, CCM_AAD_SHA256 + 32 * (k * na + j), 1);
            ok(why == NULL, "additional data", m.aad_len, 0, why ? why : "");
        }
    report();
    not_taken("long additional data", lens, LEN);
    not_taken("long additional data", far, FAR);
    /* a message the 2 bytes that a 13-byte nonce leaves cannot count: an error, and the next right message is right */
    begin("too long for the nonce");
    lens = far = 0;
    for (uint32_t k = 0; k < t->nkeys; k++)
        for (uint32_t j = 0; j < 4; j++) {
            const uint32_t opens = j & 1, n = 65536 + (j >> 1);
            const int ip = ad->buffers == AEAD_IN_PLACE;
            struct aead_msg m = gen_msg(t, k, 0);
            uint8_t tag[KAT_AEAD_TAGBUF] = { 0 };
            if (!takes(m.key_len, 13, 16)) { lens++; continue; }
            if (!(ad->flags & AEAD_LENGTH_REFUSES)) { far++; continue; }
            fill(big, n, 7000);
            m.in = big;
            m.len = n;
            m.aad_len = 12;
            const char *why = key_setup(m.key, m.key_len) ? "the key setup" : NULL;
            uint32_t s = why ? AEAD_ERROR : opens ? kat_aead_open(ad, ctx, &m, tag, room(&X, n), ip) : kat_aead_seal(ad, ctx, &m, room(&X, n), tag, ip);
            if (s != AEAD_ERROR && !(opens && s == AEAD_REFUSED)) why = opens ? "open: no error, or past the output" : "seal: no error, or past an output";
            m = gen_msg(t, k, 3 * L + 12);
            const uint8_t *ct = answer(t, k, 3 * L + 12);
            if (!why && key_setup(m.key, m.key_len)) why = "the key setup after it";
            if (!why) why = seal_is(&m, ct, ct + m.len, ip);
            if (!why) why = open_is(m, ct, ct + m.len, ip);
            ok(why == NULL, opens ? "opened, message" : "sealed, message", n, 0, why ? why : "");
        }
    report();
    not_taken("too long for the nonce", lens, LEN);
    not_taken("too long for the nonce", far, "a message longer than its nonce allows, where the library documents no refusal");
}

int main(int argc, char **argv)
{
    if (ad->ctx_size() > AEAD_CTX_MAX || ad->stream_size() > AEAD_CTX_MAX) {
        printf("FAIL %s: a context of %u or %u bytes, more than the harness's %u\n", ad->name, ad->ctx_size(), ad->stream_size(), AEAD_CTX_MAX);
        return 1;
    }
    if (ad->init)
        ad->init();
#define N(v) (sizeof (v) / sizeof (v)[0])
#define TABLES(T) { T##_GEN, T##_LONG, T##_PART_SHA256, T##_EDGE, N(T##_EDGE), T##_EDGE_BLOB, T##_SETS, N(T##_SETS)
#define PUBLISHED(name, T) published(name, T, N(T), T##_BLOB, 0)
    static const struct tables CHACHA = TABLES(CHACHA), 1, { 32, 0 }, 12 }, GCM = TABLES(GCM), 2, { 16, 32 }, 12 },
                               CCM = TABLES(CCM), 2, { 16, 32 }, 13 };
    const int gcm = ad->primitive == AEAD_AES_GCM, ccm = ad->primitive == AEAD_AES_CCM;
    if (!gcm && !ccm && ad->primitive != AEAD_CHACHA20_POLY1305) {
        printf("FAIL %s: no tables for its primitive\n", ad->name);
        return 1;
    }
    const struct tables t = gcm ? GCM : ccm ? CCM : CHACHA;
    if (ccm) {
        PUBLISHED("Wycheproof, valid", CCM_VALID);
        PUBLISHED("Wycheproof, changed tags", CCM_CHANGED);
        not_taken("Wycheproof, other lengths", CCM_OTHER_NONCE, "a nonce or tag length AES-CCM does not have");
        nist(argc > 1 ? argv[1] : NULL);
        ccm_lengths(&t);
        ccm_long(&t);
    } else if (gcm) {
        PUBLISHED("Wycheproof, valid", GCM_VALID);
        PUBLISHED("Wycheproof, changed tags", GCM_CHANGED);
        not_taken("Wycheproof, empty nonces", GCM_OTHER_NONCE, "a nonce without a byte, which AES-GCM does not have");
        nist(argc > 1 ? argv[1] : NULL);
        PUBLISHED("counter wrap, ours", GCM_MORE);
        far_messages(&t, GCM_FAR_SHA256);
    } else {
        PUBLISHED("Wycheproof, valid", CHACHA_VALID);
        PUBLISHED("Wycheproof, changed tags", CHACHA_CHANGED);
        not_taken("Wycheproof, other nonce lengths", CHACHA_OTHER_NONCE, "a nonce length ChaCha20-Poly1305 does not have");
        PUBLISHED("RFC 8439 examples", CHACHA_MORE);
    }
    lengths(&t, "generated lengths", ad->buffers == AEAD_IN_PLACE);
    if (ad->buffers == AEAD_BOTH)
        lengths(&t, "in place", 1);
    else                                        /* the boards' words (bench/cryptorecords.py) */
        not_taken("in place", count(&t, 4 * L, 1), ad->buffers == AEAD_IN_PLACE ? "the library takes one form of buffers only"
                                                   : "the library's own words do not say that it seals in place");
    if (ad->buffers == AEAD_OPEN_IN_PLACE)
        lengths(&t, "in place, opened", 1);
    if (ad->flags & AEAD_HOST_IN_PLACE)
        lengths(&t, "in place, host only", 1);
    streamed(&t);
    refusals(&t);
    shorter_tags(&t);
    joined(&t);
    edges(&t);
    if (!gcm && !ccm)
        block_counter(CHACHA_COUNTER, N(CHACHA_COUNTER), CHACHA_COUNTER_BLOB);
    board_sets(&t);
    begin("the output after a refused tag");
    if (seen)                                   /* one class in a configuration; two are a finding */
        ok((seen & (seen - 1)) == 0, "classes", seen, 0, "more than one");
    if (S.passed != S.n)
        all_failed++;
    printf("REFUSED\t%s\t%s%s%s%s\n", ad->name, seen & AEAD_SEEN_UNTOUCHED ? " untouched" : "", seen & AEAD_SEEN_ZEROED ? " zeroed" : "",
           seen & AEAD_SEEN_PLAINTEXT ? " plaintext" : "", seen & AEAD_SEEN_OTHER ? " other" : "");
    free(X);
    free(Y);
    printf("aead test: %s, %lu vectors, %lu failed\n", ad->name, all_vectors, all_failed);
    return all_failed != 0;
}
