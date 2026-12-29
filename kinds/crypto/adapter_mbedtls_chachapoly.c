/* Mbed TLS's ChaCha20-Poly1305 adapter of the cryptographic-primitives kind (https://github.com/Mbed-TLS/mbedtls.git,
 * pinned in libs.lock at 82e69999f91126589a28b70dd75b69fbcabe2711, v3.6.8). Compiled once per configuration with
 * -DVL_ADAPTER=<adapter>, -DVL_NAME="<its name>" and its defines (build.txt). The library's own calls only
 * (include/mbedtls/chachapoly.h at the pin):
 *   setup: mbedtls_chachapoly_init and _setkey; seal: mbedtls_chachapoly_encrypt_and_tag; open: _auth_decrypt, which
 *     compares the tag itself ("#MBEDTLS_ERR_CHACHAPOLY_AUTH_FAILED if the data was not authentic");
 *   streamed: _starts, _update_aad and _update ("You may call this function multiple times"), _finish. To open so is
 *     "discouraged", and the caller compares the tag: aead_tag_differs() here.
 *   Each of aad, input and output "can be NULL" with length 0: null_len0_ok both. Of the output after a refused tag the
 *     header says nothing: not stated. Nor of input and output being one buffer: separate. "The length has no
 *     restrictions" (aad); a message whose blocks would make the 32-bit counter wrap is refused: max_call 0.
 *   keystream (host): mbedtls_chacha20_crypt (chacha20.h), "#MBEDTLS_ERR_CHACHA20_BAD_INPUT_DATA if processing size
 *     bytes would make the 32-bit block counter wrap": counter_refuses. */
#include "aead_kind.h"
#include "mbedtls/chachapoly.h"

static uint32_t result(int r)
{
    return r == 0 ? AEAD_OK : r == MBEDTLS_ERR_CHACHAPOLY_AUTH_FAILED ? AEAD_REFUSED : AEAD_ERROR;
}
static uint32_t ctx_size(void) { return sizeof(mbedtls_chachapoly_context); }
static uint32_t setup(void *c, const uint8_t *key, size_t n)
{
    (void)n;
    mbedtls_chachapoly_init(c);
    return result(mbedtls_chachapoly_setkey(c, key));
}
static uint32_t seal(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                     const uint8_t *in, size_t len, uint8_t *out, uint8_t *tag, size_t tl)
{
    (void)key; (void)kl; (void)nl; (void)tl;
    return result(mbedtls_chachapoly_encrypt_and_tag(c, len, nonce, aad, al, in, out, tag));
}
static uint32_t open_(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                      const uint8_t *in, size_t len, const uint8_t *tag, size_t tl, uint8_t *out)
{
    (void)key; (void)kl; (void)nl; (void)tl;
    return result(mbedtls_chachapoly_auth_decrypt(c, len, nonce, aad, al, tag, in, out));
}
static uint32_t start(void *c, int open, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, size_t al, size_t len, size_t tl)
{
    (void)nl; (void)al; (void)len; (void)tl;
    uint32_t r = setup(c, key, kl);
    return r ? r : result(mbedtls_chachapoly_starts(c, nonce, open ? MBEDTLS_CHACHAPOLY_DECRYPT : MBEDTLS_CHACHAPOLY_ENCRYPT));
}
static uint32_t aad_(void *c, int open, const uint8_t *aad, size_t al) { (void)open; return result(mbedtls_chachapoly_update_aad(c, aad, al)); }
static size_t update(void *c, int open, const uint8_t *in, size_t len, uint8_t *out)
{
    (void)open;
    return mbedtls_chachapoly_update(c, len, in, out) ? AEAD_FAILED : len;
}
static uint32_t finish(void *c, int open, uint8_t *out, size_t *n, uint8_t *tag, size_t tl)
{
    uint8_t mine[16];
    (void)out;
    *n = 0;
    uint32_t r = result(mbedtls_chachapoly_finish(c, open ? mine : tag));
    return r || !open ? r : aead_tag_differs(mine, tag, tl);
}
#if !defined(__arm__)
static uint32_t keystream(const uint8_t *key, const uint8_t *nonce, uint32_t counter, const uint8_t *in, size_t len, uint8_t *out)
{
    return mbedtls_chacha20_crypt(key, nonce, counter, len, in, out) ? AEAD_ERROR : AEAD_OK;
}
#endif

const aead_adapter VL_ADAPTER = {
    .name = VL_NAME, .primitive = AEAD_CHACHA20_POLY1305, .key_lens = AEAD_KEY(32), .nonce_lens = AEAD_LEN(12),
    .tag_lens = AEAD_LEN(16), .buffers = AEAD_SEPARATE, .tag_check = AEAD_TAG_LIBRARY, .after_refusal = AEAD_NOT_STATED,
    .null_len0_ok = AEAD_NULL_AAD | AEAD_NULL_MSG, .flags = AEAD_AAD_PIECES | AEAD_COUNTER_REFUSES, .max_call = 0,
    .ctx_size = ctx_size, .stream_size = ctx_size, .setup = setup, .seal = seal, .open = open_, .start = start, .aad = aad_,
    .update = update, .finish = finish, .keystream = AEAD_HOST(keystream) };
