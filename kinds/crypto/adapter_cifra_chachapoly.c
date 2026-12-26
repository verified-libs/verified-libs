/* Cifra's ChaCha20-Poly1305 adapter of the cryptographic-primitives kind (https://github.com/ctz/cifra.git, pinned
 * in libs.lock at 90f763141b7930609f1888e118064df4e836ecc8). Compiled once per configuration with -DVL_ADAPTER=<adapter>, -DVL_NAME="<its name>" and its
 * defines (build.txt). The library's own calls only (src/chacha20poly1305.h at the pin):
 *   seal: cf_chacha20poly1305_encrypt; open: cf_chacha20poly1305_decrypt, "0 on success, non-zero on error. Plaintext is
 *     zeroed on error": zeroed. "This is a one-shot interface": the key in each call, no key setup, no streamed form.
 *     Nothing is said of input and output being one buffer (separate) or of NULL (null_len0_ok 0). size_t lengths: max_call 0.
 *   Its sources use typeof: -std=gnu11 (build.txt).
 *   keystream (host): cf_chacha20_init_custom with a 4-byte counter "at the front of the nonce" and cf_chacha20_cipher
 *     (src/salsa20.h); no refusal is documented.
 *   "Cifra requires memcpy, memset, and abort" (README.md:220): on the boards, which have no operating system, abort is
 *     the one below (the C library's own needs a heap and signals); its asserts call it, and no call here should reach it.
 */
#include <string.h>
#include "aead_kind.h"
#include "chacha20poly1305.h"
#include "salsa20.h"

#if defined(__arm__)
#include <stdlib.h>
void abort(void) { for (;;) { } }
#endif

static uint32_t none(void) { return 0; }
static uint32_t seal(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                     const uint8_t *in, size_t len, uint8_t *out, uint8_t *tag, size_t tl)
{
    (void)c; (void)kl; (void)nl; (void)tl;
    cf_chacha20poly1305_encrypt(key, nonce, aad, al, in, len, out, tag);
    return AEAD_OK;
}
static uint32_t open_(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                      const uint8_t *in, size_t len, const uint8_t *tag, size_t tl, uint8_t *out)
{
    (void)c; (void)kl; (void)nl; (void)tl;
    return cf_chacha20poly1305_decrypt(key, nonce, aad, al, in, len, tag, out) ? AEAD_REFUSED : AEAD_OK;
}
#if !defined(__arm__)
static uint32_t keystream(const uint8_t *key, const uint8_t *nonce, uint32_t counter, const uint8_t *in, size_t len, uint8_t *out)
{
    cf_chacha20_ctx c;
    uint8_t n[16] = { (uint8_t)counter, (uint8_t)(counter >> 8), (uint8_t)(counter >> 16), (uint8_t)(counter >> 24) };
    memcpy(n + 4, nonce, 12);
    cf_chacha20_init_custom(&c, key, 32, n, 4);
    cf_chacha20_cipher(&c, in, out, len);
    return AEAD_OK;
}
#endif

const aead_adapter VL_ADAPTER = {
    .name = VL_NAME, .primitive = AEAD_CHACHA20_POLY1305, .key_lens = AEAD_KEY(32), .nonce_lens = AEAD_LEN(12),
    .tag_lens = AEAD_LEN(16), .buffers = AEAD_SEPARATE, .tag_check = AEAD_TAG_LIBRARY, .after_refusal = AEAD_ZEROED,
    .null_len0_ok = 0, .flags = 0, .max_call = 0, .ctx_size = none, .stream_size = none, .seal = seal, .open = open_,
    .keystream = AEAD_HOST(keystream) };
