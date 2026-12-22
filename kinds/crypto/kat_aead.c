/* The board's known-answer sets of an AEAD configuration (kat_aead.h): exactly the cases of bench/gen-aead.py, in its
 * order. The numbers of the sets (AB_...) are the generator's, in kat_aead_cases.h. */
#include <string.h>
#include "kat_aead.h"
#include "ref_sha256.h"
#include "kat_aead_cases.h"

static void fill(uint8_t *p, uint32_t n, uint32_t start)
{
    for (uint32_t i = 0; i < n; i++)
        p[i] = aead_pat(start + i);
}

static uint32_t past(const uint8_t *p, uint32_t n)
{
    for (uint32_t i = 0; i < n; i++)
        if (p[i] != 0x5A)
            return AEAD_WROTE_PAST;
    return 0;
}

uint32_t kat_aead_seal(const aead_adapter *ad, void *ctx, const struct aead_msg *m, uint8_t *out, uint8_t *tag, int in_place)
{
    memset(tag, 0x5A, KAT_AEAD_TAGBUF);
    memset(out, 0x5A, m->len + KAT_AEAD_GUARD);
    if (in_place && m->len)
        memcpy(out, m->in, m->len);
    uint32_t s = ad->seal(ctx, m->key, m->key_len, m->nonce, m->nonce_len, m->aad, m->aad_len, in_place ? out : m->in,
                          m->len, out, tag, m->tag_len);
    return s | past(out + m->len, KAT_AEAD_GUARD) | past(tag + m->tag_len, KAT_AEAD_TAGBUF - m->tag_len);
}

uint32_t kat_aead_open(const aead_adapter *ad, void *ctx, const struct aead_msg *m, const uint8_t *tag, uint8_t *out, int in_place)
{
    memset(out, 0x5A, m->len + KAT_AEAD_GUARD);
    if (in_place && m->len)
        memcpy(out, m->in, m->len);
    uint32_t s = ad->open(ctx, m->key, m->key_len, m->nonce, m->nonce_len, m->aad, m->aad_len, in_place ? out : m->in,
                          m->len, tag, m->tag_len, out);
    return s | past(out + m->len, KAT_AEAD_GUARD);
}

uint32_t kat_aead_streamed(const aead_adapter *ad, void *ctx, const struct aead_msg *m, int open, uint32_t piece,
                           uint8_t *out, uint8_t *tag)
{
    const uint8_t *in = m->in;
    if (!open)
        memset(tag, 0x5A, KAT_AEAD_TAGBUF);
    memset(out, 0x5A, m->len + KAT_AEAD_GUARD);
    if (ad->buffers == AEAD_IN_PLACE) {
        if (m->len)
            memcpy(out, m->in, m->len);
        in = out;
    }
    if (piece == 0)
        piece = 0xFFFFFFFFu;
    if (ad->start(ctx, open, m->key, m->key_len, m->nonce, m->nonce_len, m->aad_len, m->len, m->tag_len))
        return AEAD_ERROR;
    uint32_t ap = ad->flags & AEAD_AAD_PIECES ? piece : 0xFFFFFFFFu, i = 0;
    do {
        uint32_t n = m->aad_len - i < ap ? m->aad_len - i : ap;
        if (ad->aad(ctx, open, m->aad + i, n))
            return AEAD_ERROR;
        i += n;
    } while (i < m->aad_len);
    size_t w = 0, last = 0;
    i = 0;
    do {
        uint32_t n = m->len - i < piece ? m->len - i : piece;
        size_t got = ad->update(ctx, open, in + i, n, out + w);
        if (got == AEAD_FAILED || got > m->len - w)
            return AEAD_ERROR;
        w += got;
        i += n;
    } while (i < m->len);
    uint32_t s = ad->finish(ctx, open, out + w, &last, tag, m->tag_len);
    if (s == AEAD_OK && w + last != m->len)
        s = AEAD_ERROR;
    return s | past(out + m->len, KAT_AEAD_GUARD) | (open ? 0 : past(tag + m->tag_len, KAT_AEAD_TAGBUF - m->tag_len));
}

uint32_t kat_aead_class(const struct aead_msg *m, const uint8_t *out, const uint8_t *plain, int in_place)
{
    uint32_t same = 1, zero = 1, pt = plain != NULL;
    for (uint32_t i = 0; i < m->len; i++) {
        if (out[i] != (in_place ? m->in[i] : 0x5A)) same = 0;
        if (out[i] != 0) zero = 0;
        if (pt && out[i] != plain[i]) pt = 0;
    }
    return same ? AEAD_SEEN_UNTOUCHED : zero ? AEAD_SEEN_ZEROED : pt ? AEAD_SEEN_PLAINTEXT : AEAD_SEEN_OTHER;
}

uint32_t kat_aead_takes(const aead_adapter *ad, uint32_t key_len, uint32_t nonce_len, uint32_t tag_len)
{
    uint32_t n = nonce_len == 0 ? 0 : nonce_len < 32 ? ad->nonce_lens & AEAD_LEN(nonce_len) : ad->nonce_lens & AEAD_LEN_OTHER;
    return n && (ad->key_lens & AEAD_KEY(key_len)) && tag_len <= 16 && (ad->tag_lens & AEAD_LEN(tag_len));
}

struct fold { ref_sha256_ctx c; uint32_t n; };
static void begin(struct fold *f) { ref_sha256_init(&f->c); f->n = 0; }
static void done(struct fold *f, struct kat_aead_set *o) { o->cases = f->n; ref_sha256_final(&f->c, o->fold); }
static void put(struct fold *f, uint32_t status, const uint8_t *p, uint32_t n)
{
    uint8_t s = (uint8_t)status;
    ref_sha256_update(&f->c, &s, 1);
    ref_sha256_update(&f->c, p, n);
}

/* a case: sealed (or sealed in pieces), then what seal gave is opened; the key set up before */
static void both_ways(const aead_adapter *ad, void *ctx, struct aead_msg m, uint8_t *b, uint8_t *c, int in_place,
                      uint32_t piece, struct fold *f)
{
    uint8_t tag[KAT_AEAD_TAGBUF];
    uint32_t s = piece ? kat_aead_streamed(ad, ctx, &m, 0, piece, b, tag) : kat_aead_seal(ad, ctx, &m, b, tag, in_place);
    put(f, s, b, m.len);
    ref_sha256_update(&f->c, tag, m.tag_len);
    if (!piece) {
        m.in = b;
        s = kat_aead_open(ad, ctx, &m, tag, c, in_place);
        put(f, s, c, m.len);
    }
    f->n++;
}

static uint32_t le32(const uint8_t *p) { return (uint32_t)p[0] | (uint32_t)p[1] << 8 | (uint32_t)p[2] << 16 | (uint32_t)p[3] << 24; }

/* this primitive's part of the block: its cases' first byte, or NULL */
static const uint8_t *part_of(const uint8_t *block, uint32_t primitive, uint32_t *len, uint32_t *cases)
{
    if (le32(block) != AB_MAGIC || le32(block + 4) != AB_VERSION || le32(block + 8) > AB_PARTS)
        return NULL;
    for (uint32_t i = 0; i < le32(block + 8); i++) {
        const uint8_t *d = block + 16 + 16 * i;
        if (le32(d) == primitive && le32(d + 4) >= 16 + 16 * AB_PARTS && le32(d + 4) + le32(d + 8) <= AB_ROOM) {
            *len = le32(d + 8);
            *cases = le32(d + 12);
            return block + le32(d + 4);
        }
    }
    return NULL;
}

void kat_aead_run(const aead_adapter *ad, void *ctx, uint8_t *a, uint8_t *b, const uint8_t *block, struct kat_aead_result *r)
{
    static const uint8_t KEY_LENS[4][2] = AB_KEY_LENS, NONCE_LEN[4] = AB_NONCE_LEN;
    static const uint8_t PIECES[] = AB_PIECES;
    const int ip = ad->buffers == AEAD_IN_PLACE;
    uint8_t key[32], nonce[16], aad[AB_MAX];
    uint32_t len = 0, cases = 0;
    struct fold f;
    uint8_t *msg = a, *c = b;                    /* the message; the output of seal, AB_HALF further on that of open */

    memset(r, 0, sizeof *r);
    const uint8_t *p = part_of(block, ad->primitive, &len, &cases);
    if (p == NULL)
        return;
    r->found = 1;
    ref_sha256(p, len, r->vectors_sha256);

    /* 0: the stored cases. Per case: the lengths of key and tag (a byte each), of nonce, additional data and message (16
     * bits each), then key, nonce, additional data, message. A case outside the library's lengths is left out. */
    begin(&f);
    for (uint32_t i = 0; i < cases; i++) {
        struct aead_msg m = { .key_len = p[0], .tag_len = p[1], .nonce_len = p[2] | (uint32_t)p[3] << 8,
                              .aad_len = p[4] | (uint32_t)p[5] << 8, .len = p[6] | (uint32_t)p[7] << 8 };
        m.key = p + 8;
        m.nonce = m.key + m.key_len;
        m.aad = m.nonce + m.nonce_len;
        m.in = m.aad + m.aad_len;
        p = m.in + m.len;
        if (!kat_aead_takes(ad, m.key_len, m.nonce_len, m.tag_len))
            continue;
        if (ad->setup && ad->setup(ctx, m.key, m.key_len) != AEAD_OK)
            continue;
        /* the message is read from flash; opened into the other buffer */
        both_ways(ad, ctx, m, c, a, ip, 0, &f);
    }
    done(&f, &r->set[0]);

    struct aead_msg m = { .key = key, .nonce = nonce, .aad = aad, .in = msg, .tag_len = 16 };
    const uint32_t P = ad->primitive;
    m.nonce_len = NONCE_LEN[P];
    fill(aad, AB_MAX, AB_AAD_AT);
    fill(msg, AB_MAX, AB_MSG_AT);
    uint8_t *o = msg + AB_HALF;                  /* the output of open, behind the message in its buffer */
    struct fold g;                               /* 2: in place, beside 1, the same cases */
    begin(&f);
    begin(&g);
    for (uint32_t k = 0; k < 2 && KEY_LENS[P][k]; k++) {
        m.key_len = KEY_LENS[P][k];
        if (!kat_aead_takes(ad, m.key_len, m.nonce_len, m.tag_len))
            continue;
        fill(key, m.key_len, AB_KEY_AT);
        if (ad->setup && ad->setup(ctx, key, m.key_len) != AEAD_OK)
            continue;
        for (uint32_t i = 0; i < 4 * (AB_LENGTHS + 1); i++) {
            /* message 0..AB_LENGTHS with 0 and 12 bytes of additional data, then the same of the additional data with
             * 0 and 64 bytes of message */
            uint32_t n = i % (AB_LENGTHS + 1), q = i / (AB_LENGTHS + 1);
            m.len = q < 2 ? n : q == 2 ? 0 : 64;
            m.aad_len = q == 0 ? 0 : q == 1 ? 12 : n;
            fill(nonce, m.nonce_len, AB_NONCE_AT + i);
            both_ways(ad, ctx, m, c, o, ip, 0, &f);
            if (ad->buffers == AEAD_BOTH)
                both_ways(ad, ctx, m, c, o, 1, 0, &g);
        }
    }
    done(&f, &r->set[1]);
    done(&g, &r->set[2]);

    /* 3: streamed, sealed in equal pieces */
    begin(&f);
    m.aad_len = 12;
    for (uint32_t k = 0; ad->start && k < 2 && KEY_LENS[P][k]; k++) {
        m.key_len = KEY_LENS[P][k];
        if (!kat_aead_takes(ad, m.key_len, m.nonce_len, m.tag_len))
            continue;
        fill(key, m.key_len, AB_KEY_AT);
        for (m.len = 0; m.len <= AB_LENGTHS; m.len++)
            for (uint32_t j = 0; j < sizeof PIECES; j++) {
                fill(nonce, m.nonce_len, AB_NONCE_AT + m.len);
                both_ways(ad, ctx, m, c, o, 0, PIECES[j], &f);
            }
    }
    done(&f, &r->set[3]);

    /* 4: a tag with each one of its 128 bits changed is refused, and the right one is still accepted after that */
    begin(&f);
    m.len = 64;
    for (uint32_t k = 0; k < 2 && KEY_LENS[P][k]; k++) {
        uint8_t tag[KAT_AEAD_TAGBUF];
        m.key_len = KEY_LENS[P][k];
        if (!kat_aead_takes(ad, m.key_len, m.nonce_len, m.tag_len))
            continue;
        fill(key, m.key_len, AB_KEY_AT);
        fill(nonce, m.nonce_len, AB_NONCE_AT);
        if (ad->setup && ad->setup(ctx, key, m.key_len) != AEAD_OK)
            continue;
        m.in = msg;
        (void)kat_aead_seal(ad, ctx, &m, c, tag, ip);
        m.in = c;
        for (uint32_t i = 0; i < 128; i++) {
            tag[i / 8] ^= (uint8_t)(1u << (i % 8));
            uint32_t s = kat_aead_open(ad, ctx, &m, tag, o, ip);
            tag[i / 8] ^= (uint8_t)(1u << (i % 8));
            r->refused_output |= kat_aead_class(&m, o, msg, ip);
            put(&f, s, o, 0);
            f.n++;
        }
        uint32_t s = kat_aead_open(ad, ctx, &m, tag, o, ip);
        put(&f, s, o, m.len);
        f.n++;
    }
    done(&f, &r->set[4]);
}
