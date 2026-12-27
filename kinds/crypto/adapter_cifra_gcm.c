/* Cifra's AES-GCM adapter of the cryptographic-primitives kind (https://github.com/ctz/cifra.git, pinned
 * in libs.lock at 90f763141b7930609f1888e118064df4e836ecc8). Compiled once per configuration with -DVL_ADAPTER=<adapter>, -DVL_NAME="<its name>" and its
 * defines (build.txt). The library's own calls only (src/aes.h and src/modes.h at the pin):
 *   setup: cf_aes_init; seal: cf_gcm_encrypt, open: cf_gcm_decrypt, both with cf_aes, "0 on success, non-zero on error.
 *     Nothing is written to plain on error": untouched. "This is a one-shot interface": no streamed form here.
 *   "The nonce can be any length"; the tag "must be non-zero and no greater than prp->blocksz", of which its code takes 2
 *     to 16 (src/gcm.c:169, 231: assert(ntag > 1 && ntag <= 16)): those are given.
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
    cf_gcm_encrypt(&cf_aes, c, in, len, aad, al, nonce, nl, out, tag, tl);
    return AEAD_OK;
}
static uint32_t open_(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                      const uint8_t *in, size_t len, const uint8_t *tag, size_t tl, uint8_t *out)
{
    (void)key; (void)kl;
    return cf_gcm_decrypt(&cf_aes, c, in, len, aad, al, nonce, nl, tag, tl, out) ? AEAD_REFUSED : AEAD_OK;
}

const aead_adapter VL_ADAPTER = {
    .name = VL_NAME, .primitive = AEAD_AES_GCM, .key_lens = AEAD_KEY(16) | AEAD_KEY(24) | AEAD_KEY(32),
    .nonce_lens = 0xFFFFFFFEu | AEAD_LEN_OTHER, .tag_lens = 0x1FFFCu, .buffers = AEAD_SEPARATE, .tag_check = AEAD_TAG_LIBRARY,
    .after_refusal = AEAD_UNTOUCHED, .null_len0_ok = 0, .flags = 0, .max_call = 0, .ctx_size = ctx_size, .stream_size = zero,
    .setup = setup, .seal = seal, .open = open_ };
