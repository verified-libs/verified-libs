/* The control of the AEAD host test (bench/test_aead_control.py; host only, never in an image): OpenSSL's
 * ChaCha20-Poly1305, or with -DCONTROL_GCM its AES-GCM, or with -DCONTROL_CCM AES-CCM written out around its AES of one block
 * (its own takes a message in one piece only), behind the kind's adapter interface, right as it is (FAULT 0) or with one fault
 * put in (FAULT 1 and up, listed in test_aead_control.py). It is no configuration of the kind and no library under test; the toolchain image
 * has libcrypto without its headers, so the calls used are declared here (OpenSSL 3, EVP). */
#include <stdlib.h>
#include <string.h>
#include "aead_kind.h"

#ifndef FAULT
#define FAULT 0
#endif
typedef struct evp_cipher_ctx_st EVP_CIPHER_CTX;
typedef struct evp_cipher_st EVP_CIPHER;
typedef struct engine_st ENGINE;
EVP_CIPHER_CTX *EVP_CIPHER_CTX_new(void);
void EVP_CIPHER_CTX_free(EVP_CIPHER_CTX *);
const EVP_CIPHER *EVP_chacha20_poly1305(void);
const EVP_CIPHER *EVP_chacha20(void);
const EVP_CIPHER *EVP_aes_128_gcm(void);
const EVP_CIPHER *EVP_aes_192_gcm(void);
const EVP_CIPHER *EVP_aes_256_gcm(void);
const EVP_CIPHER *EVP_aes_128_ecb(void);
const EVP_CIPHER *EVP_aes_192_ecb(void);
const EVP_CIPHER *EVP_aes_256_ecb(void);
int EVP_CipherInit_ex(EVP_CIPHER_CTX *, const EVP_CIPHER *, ENGINE *, const unsigned char *, const unsigned char *, int);
int EVP_CipherUpdate(EVP_CIPHER_CTX *, unsigned char *, int *, const unsigned char *, int);
int EVP_CipherFinal_ex(EVP_CIPHER_CTX *, unsigned char *, int *);
int EVP_CIPHER_CTX_ctrl(EVP_CIPHER_CTX *, int, int, void *);

struct keyed { uint8_t key[32]; uint32_t used, len; };
/* AES-CCM's state: x the CBC-MAC's block and n the bytes in it, a the counter block, k the key stream's, at the bytes of
 * message so far */
struct ccm { EVP_CIPHER_CTX *c; uint8_t x[16], a[16], k[16], first[16]; uint32_t n; uint64_t at; };
struct st { EVP_CIPHER_CTX *c; uint32_t used; uint8_t none[64]; uint32_t mark, left; struct ccm m; };
#define MARK 0x600D1DEAu                    /* FAULT 25, 26: an operation is under way on this context */
static uint32_t ctx_size(void) { return sizeof(struct keyed); }

#ifndef CONTROL_CCM
/* a context with the cipher, the nonce's length, the key and the nonce */
static int begin(EVP_CIPHER_CTX *c, int open, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl)
{
#ifdef CONTROL_GCM
    const EVP_CIPHER *e = kl == 16 ? EVP_aes_128_gcm() : kl == 24 ? EVP_aes_192_gcm() : EVP_aes_256_gcm();
#else
    const EVP_CIPHER *e = EVP_chacha20_poly1305();
    (void)kl;
#endif
#if FAULT == 22
    uint8_t other[1024];
    memcpy(other, nonce, nl);
    if (nl != 12) other[nl - 1] ^= 1;                    /* a nonce of another length than 12 */
    nonce = other;
#endif
    return EVP_CipherInit_ex(c, e, NULL, NULL, NULL, !open) == 1 && EVP_CIPHER_CTX_ctrl(c, 9, (int)nl, NULL) == 1
           && EVP_CipherInit_ex(c, NULL, NULL, key, nonce, !open) == 1;
}
#endif
static uint32_t stream_size(void) { return sizeof(struct st); }

static uint32_t setup(void *ctx, const uint8_t *key, size_t n)
{
    struct keyed *k = ctx;
    memcpy(k->key, key, n);
    k->used = 0;
    k->len = (uint32_t)n;
#if FAULT == 26
    if (((struct st *)ctx)->mark == MARK) k->key[5] ^= 1;             /* the one call after an operation left before its end */
    ((struct st *)ctx)->mark = 0;
#endif
    return AEAD_OK;
}

#if defined(CONTROL_GCM) || defined(CONTROL_CCM)
static void block(EVP_CIPHER_CTX *c, const uint8_t in[16], uint8_t out[16])
{
    int n;
    uint8_t o[32];
    EVP_CipherUpdate(c, o, &n, in, 16);
    memcpy(out, o, 16);
}
#endif
#ifdef CONTROL_GCM
/* OpenSSL takes no nonce longer than 128 bytes, and three of Wycheproof's have 257: for those GCM written out (SP 800-38D),
 * plain and slow, around OpenSSL's AES of one block */
static void ghash(uint8_t y[16], const uint8_t h[16], const uint8_t *p, size_t len)      /* p, padded with zeros */
{
    for (size_t at = 0; at < len; at += 16) {
        uint8_t z[16] = { 0 }, v[16];
        for (size_t i = 0; i < 16 && at + i < len; i++) y[i] ^= p[at + i];
        memcpy(v, h, 16);
        for (int b = 0; b < 128; b++) {
            int low = v[15] & 1;
            if (y[b / 8] >> (7 - b % 8) & 1)
                for (int i = 0; i < 16; i++) z[i] ^= v[i];
            for (int i = 15; i > 0; i--) v[i] = (uint8_t)(v[i] >> 1 | v[i - 1] << 7);
            v[0] = (uint8_t)(v[0] >> 1 ^ (low ? 0xE1 : 0));
        }
        memcpy(y, z, 16);
    }
}
static void lengths_block(uint8_t l[16], uint64_t a, uint64_t b)
{
    for (int i = 0; i < 8; i++) { l[7 - i] = (uint8_t)(8 * a >> 8 * i); l[15 - i] = (uint8_t)(8 * b >> 8 * i); }
}
static uint32_t written_out(int open, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                            const uint8_t *in, size_t len, uint8_t *out, uint8_t *tag, size_t tl)
{
    uint8_t h[16] = { 0 }, j[16] = { 0 }, y[16] = { 0 }, l[16], k[16], first[16];
    EVP_CIPHER_CTX *c = EVP_CIPHER_CTX_new();
    EVP_CipherInit_ex(c, kl == 16 ? EVP_aes_128_ecb() : kl == 24 ? EVP_aes_192_ecb() : EVP_aes_256_ecb(), NULL, key, NULL, 1);
    block(c, h, h);
    ghash(j, h, nonce, nl);
    lengths_block(l, 0, nl);
    ghash(j, h, l, 16);
    block(c, j, first);
    ghash(y, h, aad, al);
    if (open) ghash(y, h, in, len);
    for (size_t i = 0; i < len; i++) {
        if (i % 16 == 0) {
            for (int b = 15; b > 11 && ++j[b] == 0; b--) { }
            block(c, j, k);
        }
        out[i] = in[i] ^ k[i % 16];
    }
    if (!open) ghash(y, h, out, len);
    lengths_block(l, al, len);
    ghash(y, h, l, 16);
    EVP_CIPHER_CTX_free(c);
    for (int i = 0; i < 16; i++) y[i] ^= first[i];
    if (open) return aead_tag_differs(y, tag, tl);
    memcpy(tag, y, tl);
    return AEAD_OK;
}
#endif

#ifdef CONTROL_CCM
#define TAG(tl) (tl)                        /* a shorter tag of AES-CCM is another tag, not the first bytes of the whole one */
/* AES-CCM written out, in pieces (SP 800-38C, its appendix A's formatting) */
static void mac(struct ccm *s, const uint8_t *p, size_t len)
{
    for (size_t i = 0; i < len; i++) {
        s->x[s->n++] ^= p[i];
        if (s->n == 16) { block(s->c, s->x, s->x); s->n = 0; }
    }
}
static void pad(struct ccm *s) { if (s->n) { block(s->c, s->x, s->x); s->n = 0; } }
static uint32_t ccm_start(struct ccm *s, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, uint64_t al, uint64_t len, size_t tl)
{
    uint8_t b[16] = { 0 };
    const size_t q = 15 - nl;
#if FAULT != 29
    if (q < 8 && len >> (8 * q)) return AEAD_ERROR;       /* the length does not fit beside the nonce */
#endif
#if FAULT == 27
    len &= 0xFFFF;
#elif FAULT == 30
    tl = 16;
#endif
    memset(s, 0, sizeof *s);
    s->c = EVP_CIPHER_CTX_new();
    EVP_CipherInit_ex(s->c, kl == 16 ? EVP_aes_128_ecb() : kl == 24 ? EVP_aes_192_ecb() : EVP_aes_256_ecb(), NULL, key, NULL, 1);
    b[0] = (uint8_t)((al ? 64 : 0) | (tl - 2) / 2 << 3 | (q - 1));
    memcpy(b + 1, nonce, nl);
#if FAULT == 22
    if (nl != 13) b[nl] ^= 1;                            /* a nonce of another length than 13 */
#endif
    s->a[0] = (uint8_t)(q - 1);
    memcpy(s->a + 1, b + 1, nl);
    for (size_t i = 0; i < q && i < 8; i++) b[15 - i] = (uint8_t)(len >> 8 * i);
    mac(s, b, 16);
    block(s->c, s->a, s->first);
    if (al) {
        const uint8_t l[6] = { 0xFF, 0xFE, (uint8_t)(al >> 24), (uint8_t)(al >> 16), (uint8_t)(al >> 8), (uint8_t)al };
        const int two = al < (FAULT == 28 ? 0x10000u : 0xFF00u);
        mac(s, two ? l + 4 : l, two ? 2 : 6);
    }
    return AEAD_OK;
}
static void ccm_text(struct ccm *s, int open, const uint8_t *in, size_t len, uint8_t *out)
{
    for (size_t i = 0; i < len; i++) {
        if (s->at++ % 16 == 0) {
            for (int b = 15; b > 7 && ++s->a[b] == 0; b--) { }
            block(s->c, s->a, s->k);
        }
        uint8_t p = in[i], o = p ^ s->k[(s->at - 1) % 16];
        mac(s, open ? &o : &p, 1);
        out[i] = o;
    }
}
static void ccm_tag(struct ccm *s, uint8_t tag[16])
{
    pad(s);
    for (int i = 0; i < 16; i++) tag[i] = s->x[i] ^ s->first[i];
    EVP_CIPHER_CTX_free(s->c);
}
#else
#define TAG(tl) 16
#endif

static uint32_t run(int open, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                    const uint8_t *in, size_t len, uint8_t *out, uint8_t *tag, size_t tl)
{
#if FAULT == 17
    volatile uint8_t past = len ? in[len] : 0; (void)past;          /* one byte read past the message */
#elif FAULT == 18
    volatile uint8_t past = al ? aad[al] : 0; (void)past;           /* and past the additional data */
#endif
#if FAULT == 20 || FAULT == 21
    volatile uint8_t byte = (uint8_t)(key[3] | 0x80);
    volatile int by = FAULT == 20 ? 24 : 32, word = byte << by;     /* into the sign bit; and by the whole width */
    (void)word;
#endif
#ifdef CONTROL_CCM
    struct ccm m;
    uint8_t whole[16];
    if (ccm_start(&m, key, kl, nonce, nl, al, len, tl)) return AEAD_ERROR;
    mac(&m, aad, al);
    pad(&m);
    ccm_text(&m, open, in, len, out);
    ccm_tag(&m, whole);
    if (open) return aead_tag_differs(whole, tag, tl);
    memcpy(tag, whole, tl);
    return AEAD_OK;
#else
#ifdef CONTROL_GCM
    if (nl > 128) return written_out(open, key, kl, nonce, nl, aad, al, in, len, out, tag, tl);
#endif
    EVP_CIPHER_CTX *c = EVP_CIPHER_CTX_new();
    uint8_t none[16];
    int n = 0, good = begin(c, open, key, kl, nonce, nl);
    if (al) good = good && EVP_CipherUpdate(c, NULL, &n, aad, (int)al) == 1;
    if (len) good = good && EVP_CipherUpdate(c, out, &n, in, (int)len) == 1;
    if (open) good = good && EVP_CIPHER_CTX_ctrl(c, 0x11, (int)tl, tag) == 1;
    uint32_t s = !good ? AEAD_ERROR : EVP_CipherFinal_ex(c, none, &n) == 1 ? AEAD_OK : AEAD_REFUSED;
    if (!open && s == AEAD_OK && EVP_CIPHER_CTX_ctrl(c, 0x10, 16, tag) != 1) s = AEAD_ERROR;
    EVP_CIPHER_CTX_free(c);
    return s;
#endif
}

/* the tag as a fault of the construction would make it: wrong for some lengths, the same when sealed and when opened */
static int wrong_here(size_t al, size_t len)
{
    (void)al; (void)len;
#if FAULT == 5
    return (al % 16 == 0 && al) || (len % 16 == 0 && len);
#elif FAULT == 6
    return al && !len;
#else
    return 0;
#endif
}

static uint32_t seal(void *ctx, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                     const uint8_t *in, size_t len, uint8_t *out, uint8_t *tag, size_t tl)
{
    (void)kl; (void)key;
    struct keyed *kd = ctx;
    const uint8_t *k = kd->key;
#if FAULT == 7
    uint8_t other[32];
    memcpy(other, k, 32);
    if (kd->used++) other[kd->len - 1] ^= 1;          /* the second message on a context */
    k = other;
#endif
#if FAULT == 9
    int same = in == out;
#endif
    uint8_t whole[16];
    uint32_t s = run(0, k, kd->len, nonce, nl, aad, al, in, len, out, whole, TAG(tl));
    memcpy(tag, whole, tl);
    if (wrong_here(al, len)) tag[tl > 3 ? 3 : 0] ^= 0x10;
#if FAULT == 1
    tag[tl > 5 ? 5 : 0] ^= 1;
#elif FAULT == 8
    if (out) out[len] = 0;                               /* one byte past the output */
#elif FAULT == 9
    if (same && len > 64) out[64] ^= 1;
#elif FAULT == 11
    if ((uintptr_t)in % 4 == 3 && len) out[0] ^= 1;
#elif FAULT == 12 && (defined(CONTROL_GCM) || defined(CONTROL_CCM))
    if (len > 4100) out[4100] ^= 1;
#endif
    return s;
}

static uint32_t open_(void *ctx, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                      const uint8_t *in, size_t len, const uint8_t *tag, size_t tl, uint8_t *out)
{
    (void)kl; (void)key;
    const struct keyed *kd = ctx;
    uint8_t t[16];
    memcpy(t, tag, tl);
#if FAULT == 19
    if (tl < 16) {                                       /* a shorter tag: its last byte not compared */
        uint8_t m[4096], c[4096], now[16];
        memset(t, 0, 16);
        run(1, kd->key, kd->len, nonce, nl, aad, al, in, len, m, t, TAG(tl));
        run(0, kd->key, kd->len, nonce, nl, aad, al, m, len, c, now, TAG(tl));
        if (memcmp(now, tag, tl - 1) == 0) memcpy(t, now, TAG(tl));
    }
#endif
    if (wrong_here(al, len)) t[tl > 3 ? 3 : 0] ^= 0x10;
#if FAULT == 3 || FAULT == 13
    /* the tag computed over what was received, then compared by hand: 3 leaves byte 11 out, 13 takes a short message */
    static uint8_t c[2u << 20];
    uint8_t *m = c, now[16];
    run(1, kd->key, kd->len, nonce, nl, aad, al, in, len, m, t, tl);
    run(0, kd->key, kd->len, nonce, nl, aad, al, m, len, c, now, TAG(tl));
    if (FAULT == 3 && tl == 16 && memcmp(now, tag, 11) == 0 && memcmp(now + 12, tag + 12, 4) == 0) memcpy(t, now, 16);
    if (FAULT == 13 && len < 16) memcpy(t, now, 16);
#endif
    uint32_t s = run(1, kd->key, kd->len, nonce, nl, aad, al, in, len, out, t, tl);
#if FAULT == 2
    if (s == AEAD_REFUSED) return AEAD_OK;
#elif FAULT == 14
    if (s == AEAD_REFUSED && tag[0] & 1) return s;       /* zeroed for some refusals, plaintext for others */
#endif
#if FAULT != 4 && FAULT != 16
    if (s != AEAD_OK) memset(out, 0, len);
#endif
    return s;
}

static uint32_t start(void *ctx, int open, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, size_t al, size_t len, size_t tl)
{
    (void)al; (void)len; (void)tl;
    struct st *s = ctx;
    s->used = 0;
#if FAULT == 25 || FAULT == 26
    s->left = FAULT == 25 && s->mark == MARK;            /* an operation left on this context before its end */
    s->mark = MARK;
#endif
#ifdef CONTROL_CCM
    (void)open;
    return ccm_start(&s->m, key, kl, nonce, nl, al, len, tl);
#else
    s->c = EVP_CIPHER_CTX_new();
    return begin(s->c, open, key, kl, nonce, nl) ? AEAD_OK : AEAD_ERROR;
#endif
}
static uint32_t aad_(void *ctx, int open, const uint8_t *aad, size_t al)
{
    (void)open;
#ifdef CONTROL_CCM
    mac(&((struct st *)ctx)->m, aad, al);
    return AEAD_OK;
#else
    int n;
    return !al || EVP_CipherUpdate(((struct st *)ctx)->c, NULL, &n, aad, (int)al) == 1 ? AEAD_OK : AEAD_ERROR;
#endif
}
static size_t update(void *ctx, int open, const uint8_t *in, size_t len, uint8_t *out)
{
    struct st *s = ctx;
    (void)open;
#ifdef CONTROL_CCM
    if (s->m.at == 0) pad(&s->m);                        /* the additional data's last block */
    ccm_text(&s->m, open, in, len, out);
#else
    int n;
    if (len && EVP_CipherUpdate(s->c, out, &n, in, (int)len) != 1) return AEAD_FAILED;
#endif
#if FAULT == 10
    if (s->used % 64 && s->used % 64 + len > 64) out[len - 1] ^= 1;    /* a piece across a block of the key stream */
#endif
    s->used += (uint32_t)len;
    return len;
}
static uint32_t finish(void *ctx, int open, uint8_t *out, size_t *n, uint8_t *tag, size_t tl)
{
    struct st *s = ctx;
    (void)out;
    *n = 0;
#ifdef CONTROL_CCM
    uint8_t whole[16];
    ccm_tag(&s->m, whole);
    uint32_t r = open ? aead_tag_differs(whole, tag, tl) : AEAD_OK;
    if (!open) memcpy(tag, whole, tl);
#else
    int k;
    uint8_t none[16];
    if (open) EVP_CIPHER_CTX_ctrl(s->c, 0x11, (int)tl, tag);
    uint32_t r = EVP_CipherFinal_ex(s->c, none, &k) == 1 ? AEAD_OK : open ? AEAD_REFUSED : AEAD_ERROR;
    if (!open && r == AEAD_OK) EVP_CIPHER_CTX_ctrl(s->c, 0x10, (int)tl, tag);
    EVP_CIPHER_CTX_free(s->c);
#endif
#if FAULT == 25 || FAULT == 26
    s->mark = 0;
    if (s->left && open) return AEAD_REFUSED;
    if (s->left) tag[2] ^= 1;
#endif
    return r;
}

#if !defined(CONTROL_GCM) && !defined(CONTROL_CCM)
static uint32_t keystream(const uint8_t *key, const uint8_t *nonce, uint32_t counter, const uint8_t *in, size_t len, uint8_t *out)
{
#if FAULT != 12
    if (((uint64_t)counter * 64 + len) > ((uint64_t)1 << 38)) return AEAD_ERROR;     /* the counter would wrap */
#endif
    uint8_t iv[16] = { (uint8_t)counter, (uint8_t)(counter >> 8), (uint8_t)(counter >> 16), (uint8_t)(counter >> 24) };
    memcpy(iv + 4, nonce, 12);
    int n, good;
    EVP_CIPHER_CTX *c = EVP_CIPHER_CTX_new();
    good = EVP_CipherInit_ex(c, EVP_chacha20(), NULL, key, iv, 1) == 1 && (!len || EVP_CipherUpdate(c, out, &n, in, (int)len) == 1);
    EVP_CIPHER_CTX_free(c);
    return good ? AEAD_OK : AEAD_ERROR;
}
#endif

static uint32_t open_joined(const uint8_t *key, const uint8_t *nonce, const uint8_t *aad, size_t al, const uint8_t *in, size_t n, uint8_t *out)
{
#if FAULT == 15
    if (n > 0xFFFFFFF0u) return AEAD_ERROR;
    volatile uint8_t x = in[n]; (void)x;                 /* reads behind an input shorter than the tag */
    if (n < 16) return AEAD_REFUSED;
#else
    if (n < 16) return AEAD_REFUSED;
#endif
    uint8_t t[16];
    memcpy(t, in + n - 16, 16);
#ifdef CONTROL_CCM
    return run(1, key, 16, nonce, 13, aad, al, in, n - 16, out, t, 16);
#elif defined(CONTROL_GCM)
    return run(1, key, 16, nonce, 12, aad, al, in, n - 16, out, t, 16);      /* the first key length of the host test */
#else
    return run(1, key, 32, nonce, 12, aad, al, in, n - 16, out, t, 16);
#endif
}

const aead_adapter adapter_control = {
/* 23, 24: no fault, a library that takes fewer lengths; 23 also says that an operation must be ended first and nothing of a
 * message too long, and opens at most 65,519 bytes; 24 that a call takes at most 65,519 bytes of message and 65,279 of additional data */
#ifdef CONTROL_CCM
    .name = "control (OpenSSL's AES)", .primitive = AEAD_AES_CCM,
    .key_lens = FAULT == 23 ? AEAD_KEY(16) : FAULT == 24 ? AEAD_KEY(32) : AEAD_KEY(16) | AEAD_KEY(24) | AEAD_KEY(32),
    .nonce_lens = FAULT == 23 ? AEAD_LEN(13) : FAULT == 24 ? AEAD_LEN(12) | AEAD_LEN(13) : 0x3F80u,
    .tag_lens = FAULT == 23 ? AEAD_LEN(16) : 0x15550u,
#elif defined(CONTROL_GCM)
    .name = "control (OpenSSL)", .primitive = AEAD_AES_GCM,
    .key_lens = FAULT == 23 ? AEAD_KEY(16) : FAULT == 24 ? AEAD_KEY(32) : AEAD_KEY(16) | AEAD_KEY(24) | AEAD_KEY(32),
    .nonce_lens = FAULT == 23 ? AEAD_LEN(12) : FAULT == 24 ? AEAD_LEN(12) | AEAD_LEN(16) : 0xFFFFFFFFu,
    .tag_lens = FAULT == 23 ? AEAD_LEN(16) : 0x1FFFEu,
#else
    .name = "control (OpenSSL)", .primitive = AEAD_CHACHA20_POLY1305, .key_lens = AEAD_KEY(32), .nonce_lens = AEAD_LEN(12),
    .tag_lens = FAULT == 19 ? 0x1FFFEu : AEAD_LEN(16), .keystream = keystream,
#endif
    .buffers = AEAD_BOTH, .tag_check = AEAD_TAG_LIBRARY,
    .after_refusal = FAULT == 14 || FAULT == 16 ? AEAD_NOT_STATED : AEAD_ZEROED, .null_len0_ok = AEAD_NULL_AAD | AEAD_NULL_MSG,
    .flags = AEAD_AAD_PIECES | AEAD_COUNTER_REFUSES | (FAULT == 23 ? AEAD_END_FIRST : AEAD_LENGTH_REFUSES),
    .max_call = FAULT == 24 ? 65519 : 0x7FFFFFFF, AEAD_AAD_MAX(FAULT == 24 ? 65279 : 0) AEAD_OPEN_MAX(FAULT == 23 ? 65519 : 0) .ctx_size = ctx_size, .stream_size = stream_size,
    .setup = setup, .seal = seal, .open = open_, .start = start, .aad = aad_, .update = update, .finish = finish,
    .open_joined = open_joined };
