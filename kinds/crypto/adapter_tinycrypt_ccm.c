/* TinyCrypt's AES-CCM adapter of the cryptographic-primitives kind (https://github.com/zephyrproject-rtos/tinycrypt, Zephyr's
 * fork, pinned in libs.lock at 1012a3ebee18c15ede5efc8332ee2fc37817670f). Compiled once per configuration with
 * -DVL_ADAPTER=<adapter> and -DVL_NAME="<its name>" (build.txt). The library's own calls only (lib/include/tinycrypt/ccm_mode.h
 * and aes.h at the pin):
 *   setup: tc_aes128_set_encrypt_key; seal: tc_ccm_config and tc_ccm_generation_encryption; open: tc_ccm_config and
 *     tc_ccm_decryption_verification; the lengths given are ones it takes, so TC_CRYPTO_FAIL of the opening call is a refused tag,
 *     but for a message too long for its nonce ("returns TC_CRYPTO_FAIL (0) if ... plen >= TC_CCM_PAYLOAD_MAX_BYTES").
 *   "nonce is 13 bytes long"; the tag "any even integer between 4 and 16" (its overview; the list at tc_ccm_config leaves 14 out, and
 *     its code takes it); 128-bit keys. Nothing of the output after a refused tag (not stated), of one buffer for input and
 *     output (separate) or outright of NULL (null_len0_ok 0). No streamed form.
 *   "out buffer should be at least (plen + c->mlen) bytes long": the tag stands right behind the text in one buffer, sealing and
 *     opening. The kind's harness keeps them apart, so the adapter copies the text once, inside the call: into the rest of the
 *     harness's context buffer on a board (it is no memory of the library's and not counted as its context), on the host
 *     into memory of its own, exactly as long as the library is told. The lengths its lists of refusals name: messages below 0x10000
 *     bytes (max_call), of which the opening call counts the tag in, so 65,519 bytes with a tag of 16 (AEAD_OPEN_MAX), and additional data
 *     below 0xff00 (AEAD_AAD_MAX). */
#include <string.h>
#include "aead_kind.h"
#include <tinycrypt/constants.h>
#include <tinycrypt/ccm_mode.h>

struct keyed { struct tc_aes_key_sched_struct aes; };
#if defined(__arm__)
#define JOINED(c, n) ((n) <= AEAD_CTX_MAX - sizeof(struct keyed) ? (uint8_t *)(c) + sizeof(struct keyed) : NULL)
#define JOINED_FREE(p) ((void)(p))
#else
#include <stdlib.h>
#define JOINED(c, n) malloc(n)
#define JOINED_FREE(p) free(p)
#endif

static uint32_t ctx_size(void) { return sizeof(struct keyed); }
static uint32_t zero(void) { return 0; }
static uint32_t setup(void *c, const uint8_t *key, size_t n)
{
    (void)n;
    return tc_aes128_set_encrypt_key(&((struct keyed *)c)->aes, key) == TC_CRYPTO_SUCCESS ? AEAD_OK : AEAD_ERROR;
}
static uint32_t seal(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                     const uint8_t *in, size_t len, uint8_t *out, uint8_t *tag, size_t tl)
{
    struct tc_ccm_mode_struct m;
    uint8_t *j = JOINED(c, len + tl);
    uint32_t s = AEAD_ERROR;
    (void)key; (void)kl;
    if (j == NULL)
        return AEAD_ERROR;
    if (tc_ccm_config(&m, &((struct keyed *)c)->aes, (uint8_t *)(uintptr_t)nonce, nl, tl) == TC_CRYPTO_SUCCESS
        && tc_ccm_generation_encryption(j, len + tl, aad, al, in, len, &m) == TC_CRYPTO_SUCCESS) {
        memcpy(out, j, len);
        memcpy(tag, j + len, tl);
        s = AEAD_OK;
    }
    JOINED_FREE(j);
    return s;
}
static uint32_t open_(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                      const uint8_t *in, size_t len, const uint8_t *tag, size_t tl, uint8_t *out)
{
    struct tc_ccm_mode_struct m;
    uint8_t *j = JOINED(c, len + tl);
    uint32_t s = AEAD_ERROR;
    (void)key; (void)kl;
    if (j == NULL)
        return AEAD_ERROR;
    memcpy(j, in, len);
    memcpy(j + len, tag, tl);
    if (tc_ccm_config(&m, &((struct keyed *)c)->aes, (uint8_t *)(uintptr_t)nonce, nl, tl) == TC_CRYPTO_SUCCESS)
        s = tc_ccm_decryption_verification(out, len, aad, al, j, len + tl, &m) == TC_CRYPTO_SUCCESS ? AEAD_OK : AEAD_REFUSED;
    JOINED_FREE(j);
    return s;
}

const aead_adapter VL_ADAPTER = {
    .name = VL_NAME, .primitive = AEAD_AES_CCM, .key_lens = AEAD_KEY(16), .nonce_lens = AEAD_LEN(13), .tag_lens = 0x15550u,
    .buffers = AEAD_SEPARATE, .tag_check = AEAD_TAG_LIBRARY, .after_refusal = AEAD_NOT_STATED, .null_len0_ok = 0,
    .flags = AEAD_LENGTH_REFUSES, .max_call = 65535u, AEAD_AAD_MAX(65279u) AEAD_OPEN_MAX(65519u) .ctx_size = ctx_size, .stream_size = zero,
    .setup = setup, .seal = seal, .open = open_ };
