/* Mbed TLS's AES-GCM adapter of the cryptographic-primitives kind (https://github.com/Mbed-TLS/mbedtls.git,
 * pinned in libs.lock at 82e69999f91126589a28b70dd75b69fbcabe2711, v3.6.8). Compiled once per configuration with
 * -DVL_ADAPTER=<adapter>, -DVL_NAME="<its name>" and its defines (build.txt; the library's options: vl_mbedtls_gcm_config.h).
 * The library's own calls only (include/mbedtls/gcm.h at the pin):
 *   setup: mbedtls_gcm_init and _setkey; the first one also makes the AES tables in RAM, where the configuration has them
 *     there. seal: mbedtls_gcm_crypt_and_tag; open: _auth_decrypt, "#MBEDTLS_ERR_GCM_AUTH_FAILED if the tag does not match".
 *   "The output buffer \p output can be the same as the input buffer \p input": both. Of the output after a refused tag the
 *     header says nothing: not stated. The one-call functions do not say that a pointer may be NULL: null_len0_ok 0.
 *   "The tag can have a maximum length of 16 Bytes", "This must be at least four". A nonce of any length but 0.
 *   streamed: _starts, _update_ad and _update ("zero, one or more times"), _finish; opened, the caller compares the tag:
 *     aead_tag_differs() here. _update_ad is called once ("to pass the associated data"). */
#include "aead_kind.h"
#include "mbedtls/gcm.h"

static uint32_t result(int r) { return r == 0 ? AEAD_OK : r == MBEDTLS_ERR_GCM_AUTH_FAILED ? AEAD_REFUSED : AEAD_ERROR; }
static uint32_t ctx_size(void) { return sizeof(mbedtls_gcm_context); }
static uint32_t setup(void *c, const uint8_t *key, size_t n)
{
    mbedtls_gcm_init(c);
    return result(mbedtls_gcm_setkey(c, MBEDTLS_CIPHER_ID_AES, key, (unsigned int)(8 * n)));
}
static uint32_t seal(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                     const uint8_t *in, size_t len, uint8_t *out, uint8_t *tag, size_t tl)
{
    (void)key; (void)kl;
    return result(mbedtls_gcm_crypt_and_tag(c, MBEDTLS_GCM_ENCRYPT, len, nonce, nl, aad, al, in, out, tl, tag));
}
static uint32_t open_(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                      const uint8_t *in, size_t len, const uint8_t *tag, size_t tl, uint8_t *out)
{
    (void)key; (void)kl;
    return result(mbedtls_gcm_auth_decrypt(c, len, nonce, nl, aad, al, tag, tl, in, out));
}
static uint32_t start(void *c, int open, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, size_t al, size_t len, size_t tl)
{
    (void)al; (void)len; (void)tl;
    uint32_t r = setup(c, key, kl);
    return r ? r : result(mbedtls_gcm_starts(c, open ? MBEDTLS_GCM_DECRYPT : MBEDTLS_GCM_ENCRYPT, nonce, nl));
}
static uint32_t aad_(void *c, int open, const uint8_t *aad, size_t al) { (void)open; return result(mbedtls_gcm_update_ad(c, aad, al)); }
static size_t update(void *c, int open, const uint8_t *in, size_t len, uint8_t *out)
{
    size_t n = 0;
    (void)open;
    return mbedtls_gcm_update(c, in, len, out, len, &n) ? AEAD_FAILED : n;
}
static uint32_t finish(void *c, int open, uint8_t *out, size_t *n, uint8_t *tag, size_t tl)
{
    uint8_t mine[16];
    (void)out;
    uint32_t r = result(mbedtls_gcm_finish(c, NULL, 0, n, open ? mine : tag, tl));
    return r || !open ? r : aead_tag_differs(mine, tag, tl);
}

const aead_adapter VL_ADAPTER = {
    .name = VL_NAME, .primitive = AEAD_AES_GCM, .key_lens = AEAD_KEY(16) | AEAD_KEY(24) | AEAD_KEY(32),
    .nonce_lens = 0xFFFFFFFEu | AEAD_LEN_OTHER, .tag_lens = 0x1FFF0u, .buffers = AEAD_BOTH, .tag_check = AEAD_TAG_LIBRARY,
    .after_refusal = AEAD_NOT_STATED, .null_len0_ok = 0, .flags = 0, .max_call = 0, .ctx_size = ctx_size, .stream_size = ctx_size,
    .setup = setup, .seal = seal, .open = open_, .start = start, .aad = aad_, .update = update, .finish = finish };
