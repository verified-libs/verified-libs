/* Cifra's AES-CCM adapter of the cryptographic-primitives kind (https://github.com/ctz/cifra.git, pinned
 * in libs.lock at 90f763141b7930609f1888e118064df4e836ecc8). Compiled once per configuration with -DVL_ADAPTER=<adapter>, -DVL_NAME="<its name>" and its
 * defines (build.txt). The library's own calls only (src/aes.h and src/modes.h at the pin):
 *   setup: cf_aes_init; seal: cf_ccm_encrypt, open: cf_ccm_decrypt, both with cf_aes, "0 on success, non-zero on error.
 *     Plain is cleared on error": zeroed. "This is a one-shot interface": no streamed form.
 *   L, the length of the message's length, "must be in the interval [2,8]", the nonce "exactly 15 - L bytes"; the tag "must be
 *     4, 6, 8, 10, 12, 14 or 16". A message too long for its L is an assertion of the library's (src/ccm.c:33), which would stop the
 *     program: the harness gives none (no AEAD_LENGTH_REFUSES).
 *     Nothing is said of input and output being one buffer (separate) or of NULL (null_len0_ok 0). size_t lengths: max_call 0.
 *   Its sources use typeof: -std=gnu11 (build.txt).
 *   "Cifra requires memcpy, memset, and abort" (README.md:220): on the boards, which have no operating system, abort is
 *     the one below (the C library's own needs a heap and signals); its asserts call it, and no call here should reach it. */
#include "aead_kind.h"
#include "aes.h"
#include "modes.h"

#if defined(__arm__)
#include <stdlib.h>
void abort(void) { for (;;) { } }
#endif

static uint32_t ctx_size(void) { return sizeof(cf_aes_context); }
static uint32_t zero(void) { return 0; }
static uint32_t setup(void *c, const uint8_t *key, size_t n) { cf_aes_init(c, key, n); return AEAD_OK; }
static uint32_t seal(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                     const uint8_t *in, size_t len, uint8_t *out, uint8_t *tag, size_t tl)
{
    (void)key; (void)kl;
    cf_ccm_encrypt(&cf_aes, c, in, len, 15 - nl, aad, al, nonce, nl, out, tag, tl);
    return AEAD_OK;
}
static uint32_t open_(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                      const uint8_t *in, size_t len, const uint8_t *tag, size_t tl, uint8_t *out)
{
    (void)key; (void)kl;
    return cf_ccm_decrypt(&cf_aes, c, in, len, 15 - nl, aad, al, nonce, nl, tag, tl, out) ? AEAD_REFUSED : AEAD_OK;
}

const aead_adapter VL_ADAPTER = {
    .name = VL_NAME, .primitive = AEAD_AES_CCM, .key_lens = AEAD_KEY(16) | AEAD_KEY(24) | AEAD_KEY(32),
    .nonce_lens = 0x3F80u, .tag_lens = 0x15550u, .buffers = AEAD_SEPARATE, .tag_check = AEAD_TAG_LIBRARY,
    .after_refusal = AEAD_ZEROED, .null_len0_ok = 0, .flags = 0, .max_call = 0, .ctx_size = ctx_size, .stream_size = zero,
    .setup = setup, .seal = seal, .open = open_ };
