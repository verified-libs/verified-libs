/* wolfCrypt's AES-CCM adapter of the cryptographic-primitives kind (https://github.com/wolfSSL/wolfssl.git,
 * pinned in libs.lock at e45c9bb894c69176b7c1b8c45aa04fbe258a3370, v5.9.6-stable). Compiled once per configuration with
 * -DVL_ADAPTER=<adapter>, -DVL_NAME="<its name>" and its defines: WOLFSSL_USER_SETTINGS with wolfssl-settings-ccm/user_settings.h
 * (build.txt). The library's own calls only (doc/dox_comments/header_files/aes.h at the pin):
 *   setup: wc_AesInit and wc_AesCcmSetKey; seal: wc_AesCcmEncrypt; open: wc_AesCcmDecrypt, "AES_CCM_AUTH_E If the
 *     authentication tag does not match". "If a nonzero error code is returned, the output data is undefined. However,
 *     callers must unconditionally zeroize the output buffer": not stated, and not done here, so that the record says what
 *     stood there. Nothing is said of input and output being one buffer (separate) or of NULL (null_len0_ok 0), or of a
 *     message too long for its nonce.
 *   nonces of 7 to 13 bytes (wolfssl/wolfcrypt/aes.h:342-343), tags of "4, 6, 8, 10, 12, 14 or 16 bytes". A key keeps the length
 *     of the first tag made with it (399-436); the harness sets the key again where the length changes. Lengths are word32:
 *     max_call 0xFFFFFFFF. No streamed form. */
#include "aead_kind.h"
#include <wolfssl/wolfcrypt/settings.h>
#include <wolfssl/wolfcrypt/aes.h>
#include <wolfssl/wolfcrypt/error-crypt.h>

static uint32_t result(int r) { return r == 0 ? AEAD_OK : r == AES_CCM_AUTH_E ? AEAD_REFUSED : AEAD_ERROR; }
static uint32_t ctx_size(void) { return sizeof(Aes); }
static uint32_t zero(void) { return 0; }
static uint32_t setup(void *c, const uint8_t *key, size_t n)
{
    int r = wc_AesInit(c, NULL, INVALID_DEVID);
    return result(r ? r : wc_AesCcmSetKey(c, key, (word32)n));
}
static uint32_t seal(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                     const uint8_t *in, size_t len, uint8_t *out, uint8_t *tag, size_t tl)
{
    (void)key; (void)kl;
    return result(wc_AesCcmEncrypt(c, out, in, (word32)len, nonce, (word32)nl, tag, (word32)tl, aad, (word32)al));
}
static uint32_t open_(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                      const uint8_t *in, size_t len, const uint8_t *tag, size_t tl, uint8_t *out)
{
    (void)key; (void)kl;
    return result(wc_AesCcmDecrypt(c, out, in, (word32)len, nonce, (word32)nl, tag, (word32)tl, aad, (word32)al));
}

const aead_adapter VL_ADAPTER = {
    .name = VL_NAME, .primitive = AEAD_AES_CCM, .key_lens = AEAD_KEY(16) | AEAD_KEY(24) | AEAD_KEY(32), .nonce_lens = 0x3F80u,
    .tag_lens = 0x15550u, .buffers = AEAD_SEPARATE, .tag_check = AEAD_TAG_LIBRARY, .after_refusal = AEAD_NOT_STATED,
    .null_len0_ok = 0, .flags = 0, .max_call = 0xFFFFFFFFu, .ctx_size = ctx_size, .stream_size = zero,
    .setup = setup, .seal = seal, .open = open_ };
