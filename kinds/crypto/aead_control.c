/* The control of the AEAD host test (bench/test_aead_control.py; host only, never in an image): OpenSSL's
 * ChaCha20-Poly1305 behind the kind's adapter interface, right as it is (FAULT 0) or with one fault put in (FAULT 1 and
 * up, listed in test_aead_control.py). It is no configuration of the kind and no library under test; the toolchain image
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
int EVP_CipherInit_ex(EVP_CIPHER_CTX *, const EVP_CIPHER *, ENGINE *, const unsigned char *, const unsigned char *, int);
int EVP_CipherUpdate(EVP_CIPHER_CTX *, unsigned char *, int *, const unsigned char *, int);
int EVP_CipherFinal_ex(EVP_CIPHER_CTX *, unsigned char *, int *);
int EVP_CIPHER_CTX_ctrl(EVP_CIPHER_CTX *, int, int, void *);

struct st { EVP_CIPHER_CTX *c; uint32_t used, plain; };
static uint32_t ctx_size(void) { return sizeof(struct { uint8_t key[32]; uint32_t used; }); }
static uint32_t stream_size(void) { return sizeof(struct st); }

static uint32_t setup(void *ctx, const uint8_t *key, size_t n)
{
    memcpy(ctx, key, n);
    memset((uint8_t *)ctx + 32, 0, 4);
    return AEAD_OK;
}

static uint32_t run(int open, const uint8_t *key, const uint8_t *nonce, const uint8_t *aad, size_t al, const uint8_t *in,
                    size_t len, uint8_t *out, uint8_t *tag)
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
    EVP_CIPHER_CTX *c = EVP_CIPHER_CTX_new();
    uint8_t none[16];
    int n = 0, good = EVP_CipherInit_ex(c, EVP_chacha20_poly1305(), NULL, key, nonce, !open) == 1;
    if (al) good = good && EVP_CipherUpdate(c, NULL, &n, aad, (int)al) == 1;
    if (len) good = good && EVP_CipherUpdate(c, out, &n, in, (int)len) == 1;
    if (open) good = good && EVP_CIPHER_CTX_ctrl(c, 0x11, 16, tag) == 1;
    uint32_t s = !good ? AEAD_ERROR : EVP_CipherFinal_ex(c, none, &n) == 1 ? AEAD_OK : AEAD_REFUSED;
    if (!open && s == AEAD_OK && EVP_CIPHER_CTX_ctrl(c, 0x10, 16, tag) != 1) s = AEAD_ERROR;
    EVP_CIPHER_CTX_free(c);
    return s;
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
    (void)kl; (void)nl; (void)key;
    const uint8_t *k = ctx;
#if FAULT == 7
    uint8_t other[32];
    memcpy(other, k, 32);
    if (((uint8_t *)ctx)[32]++) other[31] ^= 1;          /* the second message on a context */
    k = other;
#endif
#if FAULT == 9
    int same = in == out;
#endif
    uint8_t whole[16];
    uint32_t s = run(0, k, nonce, aad, al, in, len, out, whole);
    memcpy(tag, whole, tl);
    if (wrong_here(al, len)) tag[3] ^= 0x10;
#if FAULT == 1
    tag[5] ^= 1;
#elif FAULT == 8
    if (out) out[len] = 0;                               /* one byte past the output */
#elif FAULT == 9
    if (same && len > 64) out[64] ^= 1;
#elif FAULT == 11
    if ((uintptr_t)in % 4 == 3 && len) out[0] ^= 1;
#endif
    return s;
}

static uint32_t open_(void *ctx, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                      const uint8_t *in, size_t len, const uint8_t *tag, size_t tl, uint8_t *out)
{
    (void)kl; (void)nl; (void)key;
    uint8_t t[16];
    memcpy(t, tag, tl);
#if FAULT == 19
    if (tl < 16) {                                       /* a shorter tag: its last byte not compared */
        uint8_t m[4096], c[4096], now[16];
        memset(t, 0, 16);
        run(1, ctx, nonce, aad, al, in, len, m, t);
        run(0, ctx, nonce, aad, al, m, len, c, now);
        if (memcmp(now, tag, tl - 1) == 0) memcpy(t, now, 16);
    }
#endif
    if (wrong_here(al, len)) t[3] ^= 0x10;
#if FAULT == 3 || FAULT == 13
    /* the tag computed over what was received, then compared by hand: 3 leaves byte 11 out, 13 takes a short message */
    uint8_t c[4096 + 16], *m = c, now[16];
    run(1, ctx, nonce, aad, al, in, len, m, t);
    run(0, ctx, nonce, aad, al, m, len, c, now);
    if (FAULT == 3 && memcmp(now, tag, 11) == 0 && memcmp(now + 12, tag + 12, 4) == 0) memcpy(t, now, 16);
    if (FAULT == 13 && len < 16) memcpy(t, now, 16);
#endif
    uint32_t s = run(1, ctx, nonce, aad, al, in, len, out, t);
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
    (void)kl; (void)nl; (void)al; (void)len; (void)tl;
    struct st *s = ctx;
    s->c = EVP_CIPHER_CTX_new();
    s->used = 0;
    return EVP_CipherInit_ex(s->c, EVP_chacha20_poly1305(), NULL, key, nonce, !open) == 1 ? AEAD_OK : AEAD_ERROR;
}
static uint32_t aad_(void *ctx, int open, const uint8_t *aad, size_t al)
{
    int n;
    (void)open;
    return !al || EVP_CipherUpdate(((struct st *)ctx)->c, NULL, &n, aad, (int)al) == 1 ? AEAD_OK : AEAD_ERROR;
}
static size_t update(void *ctx, int open, const uint8_t *in, size_t len, uint8_t *out)
{
    struct st *s = ctx;
    int n;
    (void)open;
    if (len && EVP_CipherUpdate(s->c, out, &n, in, (int)len) != 1) return AEAD_FAILED;
#if FAULT == 10
    if (s->used % 64 && s->used % 64 + len > 64) out[len - 1] ^= 1;    /* a piece across a block of the key stream */
#endif
    s->used += (uint32_t)len;
    return len;
}
static uint32_t finish(void *ctx, int open, uint8_t *out, size_t *n, uint8_t *tag, size_t tl)
{
    struct st *s = ctx;
    int k;
    uint8_t none[16];
    (void)out;
    *n = 0;
    if (open) EVP_CIPHER_CTX_ctrl(s->c, 0x11, (int)tl, tag);
    uint32_t r = EVP_CipherFinal_ex(s->c, none, &k) == 1 ? AEAD_OK : open ? AEAD_REFUSED : AEAD_ERROR;
    if (!open && r == AEAD_OK) EVP_CIPHER_CTX_ctrl(s->c, 0x10, (int)tl, tag);
    EVP_CIPHER_CTX_free(s->c);
    return r;
}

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
    return run(1, key, nonce, aad, al, in, n - 16, out, t);
}

const aead_adapter adapter_control = {
    .name = "control (OpenSSL)", .primitive = AEAD_CHACHA20_POLY1305, .key_lens = AEAD_KEY(32), .nonce_lens = AEAD_LEN(12),
    .tag_lens = FAULT == 19 ? 0x1FFFEu : AEAD_LEN(16), .buffers = AEAD_BOTH, .tag_check = AEAD_TAG_LIBRARY,
    .after_refusal = FAULT == 14 || FAULT == 16 ? AEAD_NOT_STATED : AEAD_ZEROED, .null_len0_ok = AEAD_NULL_AAD | AEAD_NULL_MSG,
    .flags = AEAD_AAD_PIECES | AEAD_COUNTER_REFUSES, .max_call = 0x7FFFFFFF, .ctx_size = ctx_size, .stream_size = stream_size,
    .setup = setup, .seal = seal, .open = open_, .start = start, .aad = aad_, .update = update, .finish = finish,
    .keystream = keystream, .open_joined = open_joined };
