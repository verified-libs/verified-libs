/* microcrypt's AES-GCM adapter of the cryptographic-primitives kind (https://github.com/Vanderhell/microcrypt.git, pinned in
 * libs.lock at a492e7ea36d77bb7ab89ee9b4c1dfc8c4d017124, v3.0.1). Compiled once per configuration with -DVL_ADAPTER=<adapter>
 * and -DVL_NAME="<its name>" (build.txt). The library's own calls only (include/mcrypt.h at the pin):
 *   setup: mcrypt_aes128_init; seal: mcrypt_aes128_gcm_encrypt; open: mcrypt_aes128_gcm_decrypt, MCRYPT_ERR_AUTH_FAILED for a
 *     tag that does not match. "Only 96-bit (12-byte) nonces and 128-bit (16-byte) tags are supported." (SECURITY.md:29);
 *     128-bit keys only.
 *   "Exact payload in-place operation is supported." (docs/COOKBOOK.md:102): the boards' images give it separate buffers,
 *     the host test the generated lengths in place too (AEAD_HOST_IN_PLACE).
 *   "Output buffers are cleared on failure when the output size is known and the pointer is non-null." (docs/API.md:49):
 *     zeroed. No streamed form. Of NULL with length 0 nothing is said for AES: null_len0_ok 0. */
#include "aead_kind.h"
#include "mcrypt.h"

static uint32_t result(mcrypt_status_t r) { return r == MCRYPT_OK ? AEAD_OK : r == MCRYPT_ERR_AUTH_FAILED ? AEAD_REFUSED : AEAD_ERROR; }
static uint32_t ctx_size(void) { return sizeof(mcrypt_aes128_t); }
static uint32_t zero(void) { return 0; }
static uint32_t setup(void *c, const uint8_t *key, size_t n) { (void)n; return result(mcrypt_aes128_init(c, key)); }
static uint32_t seal(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                     const uint8_t *in, size_t len, uint8_t *out, uint8_t *tag, size_t tl)
{
    (void)key; (void)kl; (void)nl; (void)tl;
    return result(mcrypt_aes128_gcm_encrypt(c, nonce, aad, al, in, len, out, tag));
}
static uint32_t open_(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                      const uint8_t *in, size_t len, const uint8_t *tag, size_t tl, uint8_t *out)
{
    (void)key; (void)kl; (void)nl; (void)tl;
    return result(mcrypt_aes128_gcm_decrypt(c, nonce, aad, al, in, len, tag, out));
}

const aead_adapter VL_ADAPTER = {
    .name = VL_NAME, .primitive = AEAD_AES_GCM, .key_lens = AEAD_KEY(16), .nonce_lens = AEAD_LEN(12), .tag_lens = AEAD_LEN(16),
    .buffers = AEAD_SEPARATE, .tag_check = AEAD_TAG_LIBRARY, .after_refusal = AEAD_ZEROED, .null_len0_ok = 0, .flags = AEAD_HOST_IN_PLACE,
    .max_call = 0, .ctx_size = ctx_size, .stream_size = zero, .setup = setup, .seal = seal, .open = open_ };
