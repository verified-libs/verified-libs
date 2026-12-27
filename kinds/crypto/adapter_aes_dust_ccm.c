/* aes_dust's AES-CCM adapter of the cryptographic-primitives kind (https://github.com/odzhan/aes_dust.git, pinned in libs.lock
 * at 5f7922307829beedb408291046b9a433434d56cc). Compiled once per configuration with -DVL_ADAPTER=<adapter> and
 * -DVL_NAME="<its name>" (build.txt). The library's own calls only (include/aes128_ccm.h at the pin; its words are in README.md):
 *   seal: aes128_ccm_encrypt; open: aes128_ccm_decrypt; the lengths given are ones it takes, so an error of the opening call is a
 *     refused tag, but for a message too long for its nonce: "oversized messages are rejected before processing". The key in
 *     each call: no key setup, no streamed form.
 *     "EAX, CCM, and GCM-SIV zero the output" on authentication failure: zeroed. "All four AEAD modes also exercise in-place
 *     encryption and decryption": both. NULL is named for AES-GCM alone: null_len0_ok 0. "tests every supported CCM
 *     nonce/tag-length combination": nonces of 7 to 13 bytes, even tags of 4 to 16; 128-bit keys. Lengths are uint32_t:
 *     max_call 0xFFFFFFFF. */
#include "aead_kind.h"
#include "aes128_ccm.h"

static uint32_t zero(void) { return 0; }
static uint32_t seal(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                     const uint8_t *in, size_t len, uint8_t *out, uint8_t *tag, size_t tl)
{
    (void)c;
    return aes128_ccm_encrypt(key, (uint32_t)kl, nonce, (uint32_t)nl, aad, (uint32_t)al, in, (uint32_t)len, out, tag, (uint32_t)tl) ? AEAD_ERROR : AEAD_OK;
}
static uint32_t open_(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                      const uint8_t *in, size_t len, const uint8_t *tag, size_t tl, uint8_t *out)
{
    (void)c;
    return aes128_ccm_decrypt(key, (uint32_t)kl, nonce, (uint32_t)nl, aad, (uint32_t)al, in, (uint32_t)len, tag, (uint32_t)tl, out) ? AEAD_REFUSED : AEAD_OK;
}

const aead_adapter VL_ADAPTER = {
    .name = VL_NAME, .primitive = AEAD_AES_CCM, .key_lens = AEAD_KEY(16), .nonce_lens = 0x3F80u, .tag_lens = 0x15550u,
    .buffers = AEAD_BOTH, .tag_check = AEAD_TAG_LIBRARY, .after_refusal = AEAD_ZEROED, .null_len0_ok = 0,
    .flags = AEAD_LENGTH_REFUSES, .max_call = 0xFFFFFFFFu, .ctx_size = zero, .stream_size = zero, .seal = seal, .open = open_ };
