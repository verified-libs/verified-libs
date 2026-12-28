/* RustCrypto chacha20poly1305's adapter of the cryptographic-primitives kind: the C side over the library's glue crate
 * (rust/rustcrypto_chacha20poly1305/src/lib.rs, the crate chacha20poly1305 0.11.0). It only calls the glue. Compiled once per configuration with
 * -DVL_ADAPTER=<adapter> and -DVL_NAME="<its name>"; the glue is built per configuration (build.txt). What the crate
 * documents, by its own words at the pin:
 *   setup: ChaCha20Poly1305::new, which keeps the key; AeadInOut's encrypt_inout_detached and decrypt_inout_detached (the
 *     crate aead 0.6.1, src/lib.rs) on an InOutBuf ("in-place and buffer-to-buffer modes of operation", the crate
 *     inout): both. "returning an error in the event the provided authentication tag is invalid"; of the output then
 *     nothing: not stated. No streamed form of this construction (the crate's STREAM is another).
 *   keystream (host): the crate chacha20 0.10.2, try_seek and try_apply_keystream_b2b: an error "if the end of the
 *     keystream is reached"; "implemented by forbidding the generation of the last keystream block" (cipher 0.5.3,
 *     src/stream.rs): AEAD_COUNTER_NOT_LAST.
 */
#include "aead_kind.h"

uint32_t vl_rustcrypto_chacha20poly1305_ctx_size(void);
uint32_t vl_rustcrypto_chacha20poly1305_setup(void *ctx, const uint8_t *key);
uint32_t vl_rustcrypto_chacha20poly1305_seal(const void *ctx, const uint8_t *nonce, const uint8_t *aad, size_t aad_len, const uint8_t *in, size_t len, uint8_t *out, uint8_t *tag);
uint32_t vl_rustcrypto_chacha20poly1305_open(const void *ctx, const uint8_t *nonce, const uint8_t *aad, size_t aad_len, const uint8_t *in, size_t len, const uint8_t *tag, uint8_t *out);
#if !defined(__arm__)
uint32_t vl_rustcrypto_chacha20poly1305_keystream(const uint8_t *key, const uint8_t *nonce, uint32_t counter, const uint8_t *in, size_t len, uint8_t *out);
#endif

/* thin calls of our own, so that the adapter's code lies before the gap and the crate's behind it, as every image of
 * the kind has it (bench/onecrypto.py check()) */
static uint32_t zero(void) { return 0; }
static uint32_t ctx_size(void) { return vl_rustcrypto_chacha20poly1305_ctx_size(); }
static uint32_t setup(void *c, const uint8_t *key, size_t n) { (void)n; return vl_rustcrypto_chacha20poly1305_setup(c, key); }

static uint32_t seal(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                     const uint8_t *in, size_t len, uint8_t *out, uint8_t *tag, size_t tl)
{
    (void)key; (void)kl; (void)nl; (void)tl;
    return vl_rustcrypto_chacha20poly1305_seal(c, nonce, aad, al, in, len, out, tag);
}
static uint32_t open_(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                      const uint8_t *in, size_t len, const uint8_t *tag, size_t tl, uint8_t *out)
{
    (void)key; (void)kl; (void)nl; (void)tl;
    return vl_rustcrypto_chacha20poly1305_open(c, nonce, aad, al, in, len, tag, out);
}

const aead_adapter VL_ADAPTER = {
    .name = VL_NAME, .primitive = AEAD_CHACHA20_POLY1305, .key_lens = AEAD_KEY(32), .nonce_lens = AEAD_LEN(12),
    .tag_lens = AEAD_LEN(16), .tag_check = AEAD_TAG_LIBRARY, .buffers = AEAD_BOTH, .after_refusal = AEAD_NOT_STATED,
    .null_len0_ok = 0, .flags = AEAD_COUNTER_REFUSES | AEAD_COUNTER_NOT_LAST, .max_call = 0,
    .ctx_size = ctx_size, .stream_size = zero, .setup = setup, .seal = seal, .open = open_, .keystream = AEAD_HOST(vl_rustcrypto_chacha20poly1305_keystream) };
