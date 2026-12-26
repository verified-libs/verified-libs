/* tiny-crypto-c's AES-GCM adapter of the cryptographic-primitives kind (https://github.com/mistial-dev/tiny-crypto-c.git, pinned
 * in libs.lock at 16dfdd60efc18847cb3e9dec5d9ab288fdbbb02c). Compiled once per configuration with -DVL_ADAPTER=<adapter>,
 * -DVL_NAME="<its name>" and its defines (build.txt): TC_AES_ENABLE_GCM, which the default build has off, and the
 * configuration's options. The library's own calls only (src/tiny_crypto/aes.h at the pin):
 *   seal: TC_AES_GCM_encrypt, open: TC_AES_GCM_decrypt, TC_MISMATCH "for a tag that fails to verify"; for tags of 4 and 8
 *     bytes their _short_tag forms. The key in each call: no key setup. "Text input and output are exact aliases or fully
 *     disjoint": both. "every failure wipes input.length bytes of the text output": zeroed. "The default forms take 12..16-byte
 *     tags and the _short_tag forms 4 or 8 bytes"; a nonce of any length but 0.
 *     "An empty span may use NULL with length zero" (docs/api.md): null_len0_ok both.
 *   streamed, sealing only ("Decryption is one-shot"): TC_AES_GCM_init, _aad_update, _encrypt_update, which "encrypts buf in
 *     place" (so each piece is copied to the output first), _encrypt_finish: AEAD_STREAM_SEALS. */
#include <string.h>
#include "aead_kind.h"
#include <tiny_crypto/aes.h>

static uint32_t result(TC_status r) { return r == TC_OK ? AEAD_OK : r == TC_MISMATCH ? AEAD_REFUSED : AEAD_ERROR; }
static uint32_t zero(void) { return 0; }
static uint32_t stream_size(void) { return sizeof(struct TC_AES_GCM_ctx); }
static uint32_t seal(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                     const uint8_t *in, size_t len, uint8_t *out, uint8_t *tag, size_t tl)
{
    (void)c;
    const TC_bytes k = { key, kl }, n = { nonce, nl }, a = { aad, al }, m = { in, len };
    const TC_buffer o = { out, len }, t = { tag, tl };
    return result(tl < 12 ? TC_AES_GCM_encrypt_short_tag(k, n, a, m, o, t) : TC_AES_GCM_encrypt(k, n, a, m, o, t));
}
static uint32_t open_(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                      const uint8_t *in, size_t len, const uint8_t *tag, size_t tl, uint8_t *out)
{
    (void)c;
    const TC_bytes k = { key, kl }, n = { nonce, nl }, a = { aad, al }, m = { in, len }, t = { tag, tl };
    const TC_buffer o = { out, len };
    return result(tl < 12 ? TC_AES_GCM_decrypt_short_tag(k, n, a, m, t, o) : TC_AES_GCM_decrypt(k, n, a, m, t, o));
}
static uint32_t start(void *c, int open, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, size_t al, size_t len, size_t tl)
{
    (void)al; (void)len;
    const TC_bytes k = { key, kl }, n = { nonce, nl };
    return open ? AEAD_ERROR : result(TC_AES_GCM_init(c, k, n, tl));
}
static uint32_t aad_(void *c, int open, const uint8_t *aad, size_t al)
{
    const TC_bytes a = { aad, al };
    (void)open;
    return result(TC_AES_GCM_aad_update(c, a));
}
static size_t update(void *c, int open, const uint8_t *in, size_t len, uint8_t *out)
{
    const TC_buffer o = { out, len };
    (void)open;
    if (len && in != out)
        memcpy(out, in, len);
    return TC_AES_GCM_encrypt_update(c, o) == TC_OK ? len : AEAD_FAILED;
}
static uint32_t finish(void *c, int open, uint8_t *out, size_t *n, uint8_t *tag, size_t tl)
{
    const TC_buffer t = { tag, tl };
    (void)open; (void)out;
    *n = 0;
    return result(TC_AES_GCM_encrypt_finish(c, t));
}

const aead_adapter VL_ADAPTER = {
    .name = VL_NAME, .primitive = AEAD_AES_GCM, .key_lens = VL_KEY_LENS, .nonce_lens = 0xFFFFFFFEu | AEAD_LEN_OTHER,
    .tag_lens = 0x1F110u, .buffers = AEAD_BOTH, .tag_check = AEAD_TAG_LIBRARY, .after_refusal = AEAD_ZEROED,
    .null_len0_ok = AEAD_NULL_AAD | AEAD_NULL_MSG, .flags = AEAD_AAD_PIECES | AEAD_STREAM_SEALS, .max_call = 0,
    .ctx_size = zero, .stream_size = stream_size, .seal = seal, .open = open_, .start = start, .aad = aad_, .update = update,
    .finish = finish };
