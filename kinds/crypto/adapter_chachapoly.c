/* chachapoly's ChaCha20-Poly1305 adapter of the cryptographic-primitives kind (https://github.com/grigorig/chachapoly.git, pinned
 * in libs.lock at ec7d8e03c6f715995b2015e9662a39277b994a74). Compiled once per configuration with -DVL_ADAPTER=<adapter>, -DVL_NAME="<its name>" and its
 * defines (build.txt). The library's own calls only (chachapoly.h at the pin):
 *   setup: chachapoly_init(ctx, key, 256): "For RFC 7539 conformant AEAD, 256 bit keys must be used"; its 128-bit keys
 *     are no ChaCha20-Poly1305 and are not given. seal, open: chachapoly_crypt with encrypt 1 or 0, which compares the
 *     tag itself. "tag length in bytes (0-16); if 0, authentification is skipped": tag_lens 1 to 16, never 0.
 *     Nothing is said of input and output being one buffer (separate), of the output after a refused tag (not stated) or
 *     of NULL (null_len0_ok 0). Lengths are int: max_call 0x7FFFFFFF. No streamed form.
 *   Its sources use u_int, which C11 alone does not have: -std=gnu11 (build.txt).
 *   chacha.h and poly1305.h set USE_MEMCPY 1 and USE_UNALIGNED 0 themselves; they are used as shipped.
 *   keystream (host): chacha_ivsetup with a counter and chacha_encrypt_bytes (chacha.h); no refusal is documented.
 */
#include <string.h>
#include "aead_kind.h"
#include "chachapoly.h"

static uint32_t ctx_size(void) { return sizeof(struct chachapoly_ctx); }
static uint32_t none(void) { return 0; }
static uint32_t result(int r) { return r == CHACHAPOLY_OK ? AEAD_OK : r == CHACHAPOLY_INVALID_MAC ? AEAD_REFUSED : AEAD_ERROR; }
static uint32_t setup(void *c, const uint8_t *key, size_t n) { return result(chachapoly_init(c, key, (int)(8 * n))); }
static uint32_t seal(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                     const uint8_t *in, size_t len, uint8_t *out, uint8_t *tag, size_t tl)
{
    (void)key; (void)kl; (void)nl;
    return result(chachapoly_crypt(c, nonce, aad, (int)al, (void *)(uintptr_t)in, (int)len, out, tag, (int)tl, 1));
}
static uint32_t open_(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                      const uint8_t *in, size_t len, const uint8_t *tag, size_t tl, uint8_t *out)
{
    (void)key; (void)kl; (void)nl;
    return result(chachapoly_crypt(c, nonce, aad, (int)al, (void *)(uintptr_t)in, (int)len, out, (void *)(uintptr_t)tag, (int)tl, 0));
}
#if !defined(__arm__)
static uint32_t keystream(const uint8_t *key, const uint8_t *nonce, uint32_t counter, const uint8_t *in, size_t len, uint8_t *out)
{
    struct chacha_ctx c;
    uint8_t ctr[4] = { (uint8_t)counter, (uint8_t)(counter >> 8), (uint8_t)(counter >> 16), (uint8_t)(counter >> 24) };
    memset(&c, 0, sizeof c);
    chacha_keysetup(&c, key, 256);
    chacha_ivsetup(&c, nonce, ctr);
    chacha_encrypt_bytes(&c, in, out, (uint32_t)len);
    return AEAD_OK;
}
#endif

const aead_adapter VL_ADAPTER = {
    .name = VL_NAME, .primitive = AEAD_CHACHA20_POLY1305, .key_lens = AEAD_KEY(32), .nonce_lens = AEAD_LEN(12),
    .tag_lens = 0x1FFFEu, .buffers = AEAD_SEPARATE, .tag_check = AEAD_TAG_LIBRARY, .after_refusal = AEAD_NOT_STATED,
    .null_len0_ok = 0, .flags = 0, .max_call = 0x7FFFFFFFu, .ctx_size = ctx_size, .stream_size = none, .setup = setup,
    .seal = seal, .open = open_, .keystream = AEAD_HOST(keystream) };
