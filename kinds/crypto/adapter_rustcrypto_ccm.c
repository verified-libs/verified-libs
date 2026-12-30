/* RustCrypto ccm's adapter of the cryptographic-primitives kind: the C side over the library's glue crate
 * (rust/rustcrypto_ccm/src/lib.rs, the crates ccm 0.6.1 and aes 0.9.4). It only calls the glue. Compiled once per configuration with
 * -DVL_ADAPTER=<adapter> and -DVL_NAME="<its name>"; the glue is built per configuration (build.txt). What the crate
 * documents, by its own words at the pin:
 *   setup: Ccm::new; the type's parameters are the block cipher, the "size of MAC tag in bytes" and the "size of nonce", here a
 *     tag of 16 and a nonce of 13 bytes, for a 128- and a 256-bit key (the others are not in this glue); AeadInOut's
 *     encrypt_inout_detached and decrypt_inout_detached (the crate aead 0.6.1, src/lib.rs) on an InOutBuf ("in-place and
 *     buffer-to-buffer modes of operation", the crate inout): both. "returning an error in the event the provided
 *     authentication tag is invalid"; of the output then nothing: not stated. Nothing of a message too long for its nonce.
 *     No streamed form. */
#include "aead_kind.h"

uint32_t vl_rustcrypto_ccm_ctx_size(void);
uint32_t vl_rustcrypto_ccm_setup(void *ctx, const uint8_t *key, size_t key_len);
uint32_t vl_rustcrypto_ccm_seal(const void *ctx, const uint8_t *nonce, const uint8_t *aad, size_t aad_len, const uint8_t *in, size_t len, uint8_t *out, uint8_t *tag);
uint32_t vl_rustcrypto_ccm_open(const void *ctx, const uint8_t *nonce, const uint8_t *aad, size_t aad_len, const uint8_t *in, size_t len, const uint8_t *tag, uint8_t *out);

/* thin calls of our own, so that the adapter's code lies before the gap and the crate's behind it, as every image of
 * the kind has it (bench/onecrypto.py check()) */
static uint32_t zero(void) { return 0; }
static uint32_t ctx_size(void) { return vl_rustcrypto_ccm_ctx_size(); }
static uint32_t setup(void *c, const uint8_t *key, size_t n) { return vl_rustcrypto_ccm_setup(c, key, n); }

static uint32_t seal(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                     const uint8_t *in, size_t len, uint8_t *out, uint8_t *tag, size_t tl)
{
    (void)key; (void)kl; (void)nl; (void)tl;
    return vl_rustcrypto_ccm_seal(c, nonce, aad, al, in, len, out, tag);
}
static uint32_t open_(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                      const uint8_t *in, size_t len, const uint8_t *tag, size_t tl, uint8_t *out)
{
    (void)key; (void)kl; (void)nl; (void)tl;
    return vl_rustcrypto_ccm_open(c, nonce, aad, al, in, len, tag, out);
}

const aead_adapter VL_ADAPTER = {
    .name = VL_NAME, .primitive = AEAD_AES_CCM, .key_lens = AEAD_KEY(16) | AEAD_KEY(32), .nonce_lens = AEAD_LEN(13),
    .tag_lens = AEAD_LEN(16), .tag_check = AEAD_TAG_LIBRARY, .buffers = AEAD_BOTH, .after_refusal = AEAD_NOT_STATED,
    .null_len0_ok = 0, .flags = 0, .max_call = 0, .ctx_size = ctx_size, .stream_size = zero, .setup = setup, .seal = seal,
    .open = open_ };
