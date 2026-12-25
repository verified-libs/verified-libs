/* aes_dust's AES-GCM adapter of the cryptographic-primitives kind (https://github.com/odzhan/aes_dust.git, pinned in libs.lock
 * at 5f7922307829beedb408291046b9a433434d56cc). Compiled once per configuration with -DVL_ADAPTER=<adapter> and
 * -DVL_NAME="<its name>" (build.txt). The library's own calls only (include/aes128_gcm.h at the pin):
 *   seal: aes128_gcm_encrypt; open: aes128_gcm_decrypt, "Returns 0 on success, -1 on failure"; the lengths given are ones
 *     it takes, so -1 is a refused tag. "One-shot AEAD": the key in each call, no key setup, no streamed form.
 *     "Decryption authenticates first and leaves output unchanged on tag failure": untouched. "Message input/output may be
 *     identical or disjoint": both. "zero-length message/AAD buffers may be NULL": null_len0_ok both. "The IV must contain
 *     at least one byte"; "a 16-byte tag"; 128-bit keys. Lengths are uint32_t: max_call 0xFFFFFFFF. */
#include "aead_kind.h"
#include "aes128_gcm.h"

static uint32_t zero(void) { return 0; }
static uint32_t seal(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                     const uint8_t *in, size_t len, uint8_t *out, uint8_t *tag, size_t tl)
{
    (void)c; (void)tl;
    return aes128_gcm_encrypt(key, (uint32_t)kl, nonce, (uint32_t)nl, in, (uint32_t)len, aad, (uint32_t)al, out, tag) ? AEAD_ERROR : AEAD_OK;
}
static uint32_t open_(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                      const uint8_t *in, size_t len, const uint8_t *tag, size_t tl, uint8_t *out)
{
    (void)c; (void)tl;
    return aes128_gcm_decrypt(key, (uint32_t)kl, nonce, (uint32_t)nl, in, (uint32_t)len, aad, (uint32_t)al, tag, out) ? AEAD_REFUSED : AEAD_OK;
}

const aead_adapter VL_ADAPTER = {
    .name = VL_NAME, .primitive = AEAD_AES_GCM, .key_lens = AEAD_KEY(16), .nonce_lens = 0xFFFFFFFEu | AEAD_LEN_OTHER,
    .tag_lens = AEAD_LEN(16), .buffers = AEAD_BOTH, .tag_check = AEAD_TAG_LIBRARY, .after_refusal = AEAD_UNTOUCHED,
    .null_len0_ok = AEAD_NULL_AAD | AEAD_NULL_MSG, .flags = 0, .max_call = 0xFFFFFFFFu, .ctx_size = zero, .stream_size = zero,
    .seal = seal, .open = open_ };
