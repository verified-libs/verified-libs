/* Monocypher's ChaCha20-Poly1305 adapter of the cryptographic-primitives kind (https://github.com/LoupVaillant/Monocypher.git, pinned
 * in libs.lock at ab2b16dd619ad5f6979a4fbe69cfa324a6fcc35f, 4.0.3). Compiled once per configuration with -DVL_ADAPTER=<adapter>, -DVL_NAME="<its name>" and its
 * defines (build.txt). The library's own calls only (doc/crypto_aead_lock.3monocypher, src/monocypher.h at the pin):
 *   seal: crypto_aead_init_ietf, one crypto_aead_write, crypto_wipe; open: the same with crypto_aead_read: RFC 8439's
 *     construction for one message ("It is provided strictly for compatibility with RFC 8439"); a second write changes
 *     the key and is another protocol, so there is no streamed form here. crypto_aead_lock itself takes a 24-byte nonce.
 *   "The cipher_text and plain_text arguments may point to the same buffer": both. crypto_aead_unlock on a corrupted
 *     message "does nothing and returns -1 immediately", _read "Just like" it: untouched. ad "May be NULL if ad_size is
 *     zero": AEAD_NULL_AAD. text_size "must never exceed 2^38 - 64" with _init_ietf: max_call.
 *   keystream (host): crypto_chacha20_ietf (doc/crypto_chacha20_djb.3monocypher); no refusal is documented.
 */
#include "aead_kind.h"
#include "monocypher.h"

static uint32_t none(void) { return 0; }
static uint32_t seal(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                     const uint8_t *in, size_t len, uint8_t *out, uint8_t *tag, size_t tl)
{
    crypto_aead_ctx a;
    (void)c; (void)kl; (void)nl; (void)tl;
    crypto_aead_init_ietf(&a, key, nonce);
    crypto_aead_write(&a, out, tag, aad, al, in, len);
    crypto_wipe(&a, sizeof a);
    return AEAD_OK;
}
static uint32_t open_(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                      const uint8_t *in, size_t len, const uint8_t *tag, size_t tl, uint8_t *out)
{
    crypto_aead_ctx a;
    (void)c; (void)kl; (void)nl; (void)tl;
    crypto_aead_init_ietf(&a, key, nonce);
    int r = crypto_aead_read(&a, out, tag, aad, al, in, len);
    crypto_wipe(&a, sizeof a);
    return r ? AEAD_REFUSED : AEAD_OK;
}
#if !defined(__arm__)
static uint32_t keystream(const uint8_t *key, const uint8_t *nonce, uint32_t counter, const uint8_t *in, size_t len, uint8_t *out)
{
    (void)crypto_chacha20_ietf(out, in, len, key, nonce, counter);
    return AEAD_OK;
}
#endif

const aead_adapter VL_ADAPTER = {
    .name = VL_NAME, .primitive = AEAD_CHACHA20_POLY1305, .key_lens = AEAD_KEY(32), .nonce_lens = AEAD_LEN(12),
    .tag_lens = AEAD_LEN(16), .buffers = AEAD_BOTH, .tag_check = AEAD_TAG_LIBRARY, .after_refusal = AEAD_UNTOUCHED,
    .null_len0_ok = AEAD_NULL_AAD, .flags = 0, .max_call = 274877906880u, .ctx_size = none, .stream_size = none,
    .seal = seal, .open = open_, .keystream = AEAD_HOST(keystream) };
