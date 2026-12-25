/* wolfCrypt's AES-GCM adapter of the cryptographic-primitives kind (https://github.com/wolfSSL/wolfssl.git,
 * pinned in libs.lock at e45c9bb894c69176b7c1b8c45aa04fbe258a3370, v5.9.6-stable). Compiled once per configuration with
 * -DVL_ADAPTER=<adapter>, -DVL_NAME="<its name>" and its defines: WOLFSSL_USER_SETTINGS with wolfssl-settings-aes/user_settings.h
 * and the configuration's options (build.txt). The library's own calls only (doc/dox_comments/header_files/aes.h at the pin):
 *   setup: wc_AesInit and wc_AesGcmSetKey; seal: wc_AesGcmEncrypt; open: wc_AesGcmDecrypt, "AES_GCM_AUTH_E If the
 *     authentication tag does not match". "If a nonzero error code is returned, the output data is undefined. However,
 *     callers must unconditionally zeroize the output buffer": not stated, and not done here, so that the record says what
 *     stood there. Nothing is said of input and output being one buffer (separate) or of NULL (null_len0_ok 0).
 *   "size must be a multiple of AES_BLOCK_LENGTH, padded if necessary" (485, 550): every length is given all the same.
 *   nonces of 8 to 16 bytes (wolfssl/wolfcrypt/aes.h:339-341), tags of WOLFSSL_MIN_AUTH_TAG_SZ, 12, to 16
 *     (wolfssl/wolfcrypt/settings.h:4246-4248). Lengths are word32: max_call 0xFFFFFFFF.
 *   A streamed form is an option of the library (WOLFSSL_AESGCM_STREAM), off unless asked for, and not in these builds. */
#include "aead_kind.h"
#include <wolfssl/wolfcrypt/settings.h>
#include <wolfssl/wolfcrypt/aes.h>
#include <wolfssl/wolfcrypt/error-crypt.h>

static uint32_t result(int r) { return r == 0 ? AEAD_OK : r == AES_GCM_AUTH_E ? AEAD_REFUSED : AEAD_ERROR; }
static uint32_t ctx_size(void) { return sizeof(Aes); }
static uint32_t zero(void) { return 0; }
static uint32_t setup(void *c, const uint8_t *key, size_t n)
{
    int r = wc_AesInit(c, NULL, INVALID_DEVID);
    return result(r ? r : wc_AesGcmSetKey(c, key, (word32)n));
}
static uint32_t seal(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                     const uint8_t *in, size_t len, uint8_t *out, uint8_t *tag, size_t tl)
{
    (void)key; (void)kl;
    return result(wc_AesGcmEncrypt(c, out, in, (word32)len, nonce, (word32)nl, tag, (word32)tl, aad, (word32)al));
}
static uint32_t open_(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                      const uint8_t *in, size_t len, const uint8_t *tag, size_t tl, uint8_t *out)
{
    (void)key; (void)kl;
    return result(wc_AesGcmDecrypt(c, out, in, (word32)len, nonce, (word32)nl, tag, (word32)tl, aad, (word32)al));
}

const aead_adapter VL_ADAPTER = {
    .name = VL_NAME, .primitive = AEAD_AES_GCM, .key_lens = AEAD_KEY(16) | AEAD_KEY(24) | AEAD_KEY(32), .nonce_lens = 0x1FF00u,
    .tag_lens = 0x1F000u, .buffers = AEAD_SEPARATE, .tag_check = AEAD_TAG_LIBRARY, .after_refusal = AEAD_NOT_STATED,
    .null_len0_ok = 0, .flags = 0, .max_call = 0xFFFFFFFFu, .ctx_size = ctx_size, .stream_size = zero,
    .setup = setup, .seal = seal, .open = open_ };
