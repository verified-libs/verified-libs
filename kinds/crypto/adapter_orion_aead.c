/* orion's ChaCha20-Poly1305 adapter of the cryptographic-primitives kind: the C side over the library's glue crate
 * (rust/orion_aead/src/lib.rs, the crate orion 0.18.2). It only calls the glue. Compiled once per configuration with
 * -DVL_ADAPTER=<adapter> and -DVL_NAME="<its name>"; the glue is built per configuration (build.txt). What the crate
 * documents, by its own words at the pin:
 *   ChaCha20Poly1305::seal_inplace and open_inplace (src/hazardous/aead/chacha20poly1305.rs): in place, the tag apart. Its
 *     seal and open work into a second buffer with the tag behind the ciphertext, which this interface does not have
 *     without a copy of ours; open is given on the host for inputs shorter than the tag ("An error will be returned if
 *     the length of ciphertext_with_tag is not at least POLY1305_OUTSIZE"). Key and nonce types are made in each call:
 *     no key setup. No streamed form of this construction.
 *   "Verify authenticity of tag and decrypt bytes in-place if successful": untouched. ad "can be None": NULL is None.
 *   keystream (host): ChaCha20::set_position and xor_keystream_into (src/hazardous/stream/chacha20.rs), an error "if a
 *     keystream block has been generated with position u32::MAX and xor_keystream_into is called subsequently".
 */
#include "aead_kind.h"

uint32_t vl_orion_aead_seal(const uint8_t *key, const uint8_t *nonce, const uint8_t *aad, size_t aad_len, size_t len, uint8_t *out, uint8_t *tag);
uint32_t vl_orion_aead_open(const uint8_t *key, const uint8_t *nonce, const uint8_t *aad, size_t aad_len, size_t len, const uint8_t *tag, uint8_t *out);
#if !defined(__arm__)
uint32_t vl_orion_aead_keystream(const uint8_t *key, const uint8_t *nonce, uint32_t counter, const uint8_t *in, size_t len, uint8_t *out);
#endif
#if !defined(__arm__)
uint32_t vl_orion_aead_open_joined(const uint8_t *key, const uint8_t *nonce, const uint8_t *aad, size_t aad_len, const uint8_t *in, size_t in_len, uint8_t *out);
#endif

/* thin calls of our own, so that the adapter's code lies before the gap and the crate's behind it, as every image of
 * the kind has it (bench/onecrypto.py check()) */
static uint32_t none(void) { return 0; }
static uint32_t seal(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                     const uint8_t *in, size_t len, uint8_t *out, uint8_t *tag, size_t tl)
{
    (void)c; (void)kl; (void)nl; (void)tl; (void)in;
    return vl_orion_aead_seal(key, nonce, aad, al, len, out, tag);
}
static uint32_t open_(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                      const uint8_t *in, size_t len, const uint8_t *tag, size_t tl, uint8_t *out)
{
    (void)c; (void)kl; (void)nl; (void)tl; (void)in;
    return vl_orion_aead_open(key, nonce, aad, al, len, tag, out);
}

const aead_adapter VL_ADAPTER = {
    .name = VL_NAME, .primitive = AEAD_CHACHA20_POLY1305, .key_lens = AEAD_KEY(32), .nonce_lens = AEAD_LEN(12),
    .tag_lens = AEAD_LEN(16), .tag_check = AEAD_TAG_LIBRARY, .buffers = AEAD_IN_PLACE, .after_refusal = AEAD_UNTOUCHED,
    .null_len0_ok = AEAD_NULL_AAD, .flags = AEAD_COUNTER_REFUSES, .max_call = 274877906880u,
    .ctx_size = none, .stream_size = none, .seal = seal, .open = open_, .keystream = AEAD_HOST(vl_orion_aead_keystream), .open_joined = AEAD_HOST(vl_orion_aead_open_joined) };
