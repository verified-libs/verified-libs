/* tiny-crypto-c's AES-CCM adapter of the cryptographic-primitives kind (https://github.com/mistial-dev/tiny-crypto-c.git, pinned
 * in libs.lock at dd91d63e0fc30b8af0b11e2cd43d033eb53741a1, 3.0.1). Compiled once per configuration with -DVL_ADAPTER=<adapter>,
 * -DVL_NAME="<its name>" and its defines (build.txt): TC_AES_ENABLE_CCM, which the default build has off. The library's own calls
 * only (src/tiny_crypto/aes.h at the pin):
 *   seal: TC_AES_CCM_encrypt, open: TC_AES_CCM_decrypt, "Use plaintext only on TC_OK", TC_MISMATCH for "a tag that fails to
 *     verify" (docs/api.md); for tags of 4 and 6 bytes their _short_tag forms. The key in each call: no key setup, no streamed
 *     form. "Text input and output are the same buffer or fully disjoint": both. "After the argument checks, every failure
 *     wipes the text output, separate or in place": zeroed. "nonce is 7..13 bytes"; "CCM tags have an even length of 4..16 bytes".
 *     TC_ERROR for "a nonce, tag or text length outside the mode's range", so for a message too long for its nonce.
 *     "An empty span may use NULL with length zero" (docs/api.md): null_len0_ok both. */
#include "aead_kind.h"
#include <tiny_crypto/aes.h>

static uint32_t result(TC_status r) { return r == TC_OK ? AEAD_OK : r == TC_MISMATCH ? AEAD_REFUSED : AEAD_ERROR; }
static uint32_t zero(void) { return 0; }
static uint32_t seal(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                     const uint8_t *in, size_t len, uint8_t *out, uint8_t *tag, size_t tl)
{
    (void)c;
    const TC_bytes k = { key, kl }, n = { nonce, nl }, a = { aad, al }, m = { in, len };
    const TC_buffer o = { out, len }, t = { tag, tl };
    return result(tl < 8 ? TC_AES_CCM_encrypt_short_tag(k, n, a, m, o, t) : TC_AES_CCM_encrypt(k, n, a, m, o, t));
}
static uint32_t open_(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                      const uint8_t *in, size_t len, const uint8_t *tag, size_t tl, uint8_t *out)
{
    (void)c;
    const TC_bytes k = { key, kl }, n = { nonce, nl }, a = { aad, al }, m = { in, len }, t = { tag, tl };
    const TC_buffer o = { out, len };
    return result(tl < 8 ? TC_AES_CCM_decrypt_short_tag(k, n, a, m, t, o) : TC_AES_CCM_decrypt(k, n, a, m, t, o));
}

const aead_adapter VL_ADAPTER = {
    .name = VL_NAME, .primitive = AEAD_AES_CCM, .key_lens = VL_KEY_LENS, .nonce_lens = 0x3F80u, .tag_lens = 0x15550u,
    .buffers = AEAD_BOTH, .tag_check = AEAD_TAG_LIBRARY, .after_refusal = AEAD_ZEROED,
    .null_len0_ok = AEAD_NULL_AAD | AEAD_NULL_MSG, .flags = AEAD_LENGTH_REFUSES, .max_call = 0, .ctx_size = zero, .stream_size = zero,
    .seal = seal, .open = open_ };
