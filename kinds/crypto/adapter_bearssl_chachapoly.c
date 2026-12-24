/* BearSSL's ChaCha20-Poly1305 adapter of the cryptographic-primitives kind (https://www.bearssl.org/git/BearSSL, pinned
 * in libs.lock at 7bea48e5e850ab4cafbe68d3765cdaba13a86d6f). Compiled once per configuration with -DVL_ADAPTER=<adapter>,
 * -DVL_NAME="<its name>" and -DVL_POLY=<the Poly1305 function the caller picks> (build.txt), always with
 * br_chacha20_ct_run. The library's own calls only (inc/bearssl_block.h at the pin):
 *   br_poly1305_run (2494-2515): one call that works on data in place and computes the tag; the key in each call, no key
 *     setup, no streamed form. "After decryption, the caller is responsible for checking that the computed tag matches the
 *     expected value": tag_check adapter, aead_tag_differs(). So the text is decrypted before the tag is known; of the
 *     data then the header says nothing: not stated. Nothing of a NULL pointer: null_len0_ok 0. size_t lengths: max_call 0.
 *   BR_LE_UNALIGNED=0 (build.txt; src/config.h:232-236): src/inner.h:420-423 turns it on for x86 alone, where 32-bit words
 *     are then read at any address. The boards never have it; so the host runs the code the boards run.
 *   keystream (host): br_chacha20_ct_run (2456), which returns the next counter and documents no refusal. */
#include <string.h>
#include "aead_kind.h"
#include "bearssl_block.h"

static uint32_t none(void) { return 0; }
static uint32_t seal(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                     const uint8_t *in, size_t len, uint8_t *out, uint8_t *tag, size_t tl)
{
    (void)c; (void)kl; (void)nl; (void)in; (void)tl;
    VL_POLY(key, nonce, out, len, aad, al, tag, br_chacha20_ct_run, 1);
    return AEAD_OK;
}
static uint32_t open_(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                      const uint8_t *in, size_t len, const uint8_t *tag, size_t tl, uint8_t *out)
{
    uint8_t mine[16];
    (void)c; (void)kl; (void)nl; (void)in;
    VL_POLY(key, nonce, out, len, aad, al, mine, br_chacha20_ct_run, 0);
    return aead_tag_differs(mine, tag, tl);
}
#if !defined(__arm__)
static uint32_t keystream(const uint8_t *key, const uint8_t *nonce, uint32_t counter, const uint8_t *in, size_t len, uint8_t *out)
{
    memcpy(out, in, len);
    (void)br_chacha20_ct_run(key, nonce, counter, out, len);
    return AEAD_OK;
}
#endif

const aead_adapter VL_ADAPTER = {
    .name = VL_NAME, .primitive = AEAD_CHACHA20_POLY1305, .key_lens = AEAD_KEY(32), .nonce_lens = AEAD_LEN(12),
    .tag_lens = AEAD_LEN(16), .buffers = AEAD_IN_PLACE, .tag_check = AEAD_TAG_ADAPTER, .after_refusal = AEAD_NOT_STATED,
    .null_len0_ok = 0, .flags = 0, .max_call = 0, .ctx_size = none, .stream_size = none, .seal = seal, .open = open_,
    .keystream = AEAD_HOST(keystream) };
