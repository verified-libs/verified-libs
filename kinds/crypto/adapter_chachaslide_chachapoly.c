/* ChaChaSlide's ChaCha20-Poly1305 adapter of the cryptographic-primitives kind (https://github.com/FiercestT/ChaChaSlide.git, pinned
 * in libs.lock at 4c50f35ae5706d2ad70f944adec8a77fc222d152). Compiled once per configuration with -DVL_ADAPTER=<adapter>, -DVL_NAME="<its name>" and its
 * defines (build.txt). The library's own calls only (include/ccs_chacha_poly1305.h at the pin):
 *   seal: ccs_chacha20_poly1305_ietf_encrypt; open: ccs_chacha20_poly1305_ietf_decrypt, "CCS_VERIFICATION_FAILED if tag
 *     verification fails, or CCS_ERROR if the input will cause a counter overflow". The key in each call, no key setup,
 *     no streamed form. Of input and output being one buffer the AEAD's header says nothing (ccs_chacha.h does, of the
 *     bare cipher): separate. Nothing of the output after a refused tag (not stated) or of NULL here (null_len0_ok 0).
 *   The configurations are CCS_POLY's three (readme.md, "Select CCS_POLY in include/ccs_config.h"); vl_ccs_config.h is that
 *     file with CCS_POLY from build.txt, included first (-include), so that the library's own is passed over.
 *   keystream (host): ccs_chachaN_ietf (ccs_chacha.h), "CCS_ERROR if the input will cause a counter overflow".
 */
#include "aead_kind.h"
#include "ccs_chacha_poly1305.h"
#include "ccs_chacha.h"

static uint32_t none(void) { return 0; }
static uint32_t result(ccs_res_t r) { return r == CCS_OK ? AEAD_OK : r == CCS_VERIFICATION_FAILED ? AEAD_REFUSED : AEAD_ERROR; }
static uint32_t seal(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                     const uint8_t *in, size_t len, uint8_t *out, uint8_t *tag, size_t tl)
{
    (void)c; (void)kl; (void)nl; (void)tl;
    return result(ccs_chacha20_poly1305_ietf_encrypt(key, nonce, len, in, al, aad, out, tag));
}
static uint32_t open_(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                      const uint8_t *in, size_t len, const uint8_t *tag, size_t tl, uint8_t *out)
{
    (void)c; (void)kl; (void)nl; (void)tl;
    return result(ccs_chacha20_poly1305_ietf_decrypt(key, nonce, tag, len, in, al, aad, out));
}
#if !defined(__arm__)
static uint32_t keystream(const uint8_t *key, const uint8_t *nonce, uint32_t counter, const uint8_t *in, size_t len, uint8_t *out)
{
    return result(ccs_chachaN_ietf(20, counter, key, nonce, len, in, out));
}
#endif

const aead_adapter VL_ADAPTER = {
    .name = VL_NAME, .primitive = AEAD_CHACHA20_POLY1305, .key_lens = AEAD_KEY(32), .nonce_lens = AEAD_LEN(12),
    .tag_lens = AEAD_LEN(16), .buffers = AEAD_SEPARATE, .tag_check = AEAD_TAG_LIBRARY, .after_refusal = AEAD_NOT_STATED,
    .null_len0_ok = 0, .flags = AEAD_COUNTER_REFUSES, .max_call = 0, .ctx_size = none, .stream_size = none, .seal = seal,
    .open = open_, .keystream = AEAD_HOST(keystream) };
