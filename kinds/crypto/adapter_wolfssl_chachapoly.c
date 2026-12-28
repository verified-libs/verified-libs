/* wolfCrypt's ChaCha20-Poly1305 adapter of the cryptographic-primitives kind (https://github.com/wolfSSL/wolfssl.git,
 * pinned in libs.lock at e45c9bb894c69176b7c1b8c45aa04fbe258a3370, v5.9.6-stable). Compiled once per configuration with
 * -DVL_ADAPTER=<adapter>, -DVL_NAME="<its name>" and its defines: WOLFSSL_USER_SETTINGS with the library's user settings
 * (wolfssl-settings/user_settings.h, SHA-256's) and HAVE_CHACHA, HAVE_POLY1305, NO_SHA256. The library's own calls only
 * (doc/dox_comments/header_files/chacha20_poly1305.h and chacha.h at the pin):
 *   setup: wc_Chacha_SetKey on a context of the caller's; seal: wc_ChaCha20Poly1305_Encrypt_ex; open: _Decrypt_ex. "This
 *     lets the ChaCha20 key be set once and reused across many records". Opened, "On tag mismatch it returns
 *     MAC_CMP_FAILED_E and zeroizes the output buffer": zeroed; "out may alias in (in-place decryption is supported)",
 *     of sealing in place nothing is said: AEAD_OPEN_IN_PLACE. in, out and aad are given as valid pointers also at
 *     length 0; the documentation does not say they may be NULL: null_len0_ok 0.
 *   streamed: wc_ChaCha20Poly1305_Init, _UpdateAad (once: a second call is not documented), _UpdateData ("Can be called
 *     multiple times"), _Final; opened, the caller compares with wc_ChaCha20Poly1305_CheckTag.
 *   Lengths are word32: max_call 0xFFFFFFFF. keystream (host): wc_Chacha_SetIV with a counter and wc_Chacha_Process,
 *     "CHACHA_POLY_OVERFLOW returned, with no output written, if msglen needs keystream past block counter 0xFFFFFFFF". */
#include "aead_kind.h"
#include <wolfssl/wolfcrypt/settings.h>
#include <wolfssl/wolfcrypt/chacha20_poly1305.h>
#include <wolfssl/wolfcrypt/error-crypt.h>

struct keyed { ChaCha chacha; Poly1305 poly; };

static uint32_t result(int r) { return r == 0 ? AEAD_OK : r == MAC_CMP_FAILED_E ? AEAD_REFUSED : AEAD_ERROR; }
static uint32_t ctx_size(void) { return sizeof(struct keyed); }
static uint32_t stream_size(void) { return sizeof(ChaChaPoly_Aead); }
static uint32_t setup(void *c, const uint8_t *key, size_t n) { return result(wc_Chacha_SetKey(&((struct keyed *)c)->chacha, key, (word32)n)); }
static uint32_t seal(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                     const uint8_t *in, size_t len, uint8_t *out, uint8_t *tag, size_t tl)
{
    struct keyed *k = c;
    (void)key; (void)kl; (void)nl; (void)tl;
    return result(wc_ChaCha20Poly1305_Encrypt_ex(&k->chacha, &k->poly, out, in, (word32)len, nonce, tag, aad, (word32)al));
}
static uint32_t open_(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                      const uint8_t *in, size_t len, const uint8_t *tag, size_t tl, uint8_t *out)
{
    struct keyed *k = c;
    (void)key; (void)kl; (void)nl; (void)tl;
    return result(wc_ChaCha20Poly1305_Decrypt_ex(&k->chacha, &k->poly, out, in, (word32)len, nonce, tag, aad, (word32)al));
}
static uint32_t start(void *c, int open, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, size_t al, size_t len, size_t tl)
{
    (void)kl; (void)nl; (void)al; (void)len; (void)tl;
    return result(wc_ChaCha20Poly1305_Init(c, key, nonce, open ? CHACHA20_POLY1305_AEAD_DECRYPT : CHACHA20_POLY1305_AEAD_ENCRYPT));
}
static uint32_t aad_(void *c, int open, const uint8_t *aad, size_t al) { (void)open; return result(wc_ChaCha20Poly1305_UpdateAad(c, aad, (word32)al)); }
static size_t update(void *c, int open, const uint8_t *in, size_t len, uint8_t *out)
{
    (void)open;
    return wc_ChaCha20Poly1305_UpdateData(c, in, out, (word32)len) ? AEAD_FAILED : len;
}
static uint32_t finish(void *c, int open, uint8_t *out, size_t *n, uint8_t *tag, size_t tl)
{
    byte mine[CHACHA20_POLY1305_AEAD_AUTHTAG_SIZE];
    (void)out; (void)tl;
    *n = 0;
    uint32_t r = result(wc_ChaCha20Poly1305_Final(c, open ? mine : tag));
    return r || !open ? r : result(wc_ChaCha20Poly1305_CheckTag(mine, tag));
}
#if !defined(__arm__)
static uint32_t keystream(const uint8_t *key, const uint8_t *nonce, uint32_t counter, const uint8_t *in, size_t len, uint8_t *out)
{
    ChaCha c;
    int r = wc_Chacha_SetKey(&c, key, 32);
    if (!r) r = wc_Chacha_SetIV(&c, nonce, counter);
    if (!r) r = wc_Chacha_Process(&c, out, in, (word32)len);
    return r ? AEAD_ERROR : AEAD_OK;
}
#endif

const aead_adapter VL_ADAPTER = {
    .name = VL_NAME, .primitive = AEAD_CHACHA20_POLY1305, .key_lens = AEAD_KEY(32), .nonce_lens = AEAD_LEN(12),
    .tag_lens = AEAD_LEN(16), .buffers = AEAD_OPEN_IN_PLACE, .tag_check = AEAD_TAG_LIBRARY, .after_refusal = AEAD_ZEROED,
    .null_len0_ok = 0, .flags = AEAD_COUNTER_REFUSES, .max_call = 0xFFFFFFFFu,
    .ctx_size = ctx_size, .stream_size = stream_size, .setup = setup, .seal = seal, .open = open_, .start = start, .aad = aad_,
    .update = update, .finish = finish, .keystream = AEAD_HOST(keystream) };
