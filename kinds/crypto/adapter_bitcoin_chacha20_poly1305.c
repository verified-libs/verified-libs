/* rust-bitcoin chacha20-poly1305's adapter of the cryptographic-primitives kind: the C side over the library's glue crate
 * (rust/bitcoin_chacha20_poly1305/src/lib.rs, the crate chacha20-poly1305 0.3.0). It only calls the glue. Compiled once per configuration with
 * -DVL_ADAPTER=<adapter> and -DVL_NAME="<its name>"; the glue is built per configuration (build.txt). What the crate
 * documents, by its own words at the pin:
 *   ChaCha20Poly1305::new(key, nonce), encrypt and decrypt (src/lib.rs): in place, the tag apart; the key in each call: no
 *     key setup. No streamed form. "Decrypt the ciphertext in place if authentication tag is correct": untouched. aad is
 *     "optional metadata", an Option: NULL is None.
 *   keystream (host): chacha20::ChaCha20::new_from_block and apply_keystream; no refusal is documented.
 */
#include "aead_kind.h"

uint32_t vl_bitcoin_chacha20_poly1305_seal(const uint8_t *key, const uint8_t *nonce, const uint8_t *aad, size_t aad_len, size_t len, uint8_t *out, uint8_t *tag);
uint32_t vl_bitcoin_chacha20_poly1305_open(const uint8_t *key, const uint8_t *nonce, const uint8_t *aad, size_t aad_len, size_t len, const uint8_t *tag, uint8_t *out);
#if !defined(__arm__)
uint32_t vl_bitcoin_chacha20_poly1305_keystream(const uint8_t *key, const uint8_t *nonce, uint32_t counter, const uint8_t *in, size_t len, uint8_t *out);
#endif

/* thin calls of our own, so that the adapter's code lies before the gap and the crate's behind it, as every image of
 * the kind has it (bench/onecrypto.py check()) */
static uint32_t none(void) { return 0; }
static uint32_t seal(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                     const uint8_t *in, size_t len, uint8_t *out, uint8_t *tag, size_t tl)
{
    (void)c; (void)kl; (void)nl; (void)tl; (void)in;
    return vl_bitcoin_chacha20_poly1305_seal(key, nonce, aad, al, len, out, tag);
}
static uint32_t open_(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                      const uint8_t *in, size_t len, const uint8_t *tag, size_t tl, uint8_t *out)
{
    (void)c; (void)kl; (void)nl; (void)tl; (void)in;
    return vl_bitcoin_chacha20_poly1305_open(key, nonce, aad, al, len, tag, out);
}

const aead_adapter VL_ADAPTER = {
    .name = VL_NAME, .primitive = AEAD_CHACHA20_POLY1305, .key_lens = AEAD_KEY(32), .nonce_lens = AEAD_LEN(12),
    .tag_lens = AEAD_LEN(16), .tag_check = AEAD_TAG_LIBRARY, .buffers = AEAD_IN_PLACE, .after_refusal = AEAD_UNTOUCHED,
    .null_len0_ok = AEAD_NULL_AAD, .flags = 0, .max_call = 0,
    .ctx_size = none, .stream_size = none, .seal = seal, .open = open_, .keystream = AEAD_HOST(vl_bitcoin_chacha20_poly1305_keystream) };
