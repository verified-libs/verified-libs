/* BearSSL's AES-CCM adapter of the cryptographic-primitives kind (https://www.bearssl.org/git/BearSSL, pinned
 * in libs.lock at 7bea48e5e850ab4cafbe68d3765cdaba13a86d6f). Compiled once per configuration with -DVL_ADAPTER=<adapter>,
 * -DVL_NAME="<its name>" and -DVL_AES=<ct or small> (build.txt). The library's own calls only (inc/bearssl_aead.h and
 * bearssl_block.h at the pin):
 *   setup: br_aes_<..>_ctrcbc_init and br_ccm_init, both contexts in the harness's buffer; a message: br_ccm_reset with every
 *     length, _aad_inject, _flip, _run, then _get_tag, or opened _check_tag, which gives "1 on success (exact match of tag
 *     value), 0 otherwise": tag_check library-call. "it is encrypted in place", "it is decrypted in place": in-place. So the
 *     text is decrypted before the tag is known; of the data then the header says nothing: not stated.
 *   nonces "in the 7..13 range (inclusive)", tags "in the 4..16 range, and be an even integer"; a message that is too long for
 *     its nonce: "An error is reported if ... the plaintext/ciphertext length cannot be encoded with the specified nonce
 *     length". Nothing of a NULL pointer: null_len0_ok 0. size_t lengths: max_call 0.
 *   streamed: the same calls, "Additional data can be injected in several chunks of arbitrary length", "Data may be
 *     provided in several chunks of arbitrary length"; br_ccm_reset "can be called at any time; it cancels any ongoing CCM
 *     computation".
 *   BR_LE_UNALIGNED=0 on the host (build.txt; src/config.h): src/inner.h turns it on for x86 alone; so the host runs the
 *     code the boards run. */
#include "aead_kind.h"
#include "bearssl_aead.h"

#define J2(a, b, c) a##b##c
#define J(a, b, c) J2(a, b, c)
struct keyed { br_ccm_context ccm; J(br_aes_, VL_AES, _ctrcbc_keys) aes; };

static uint32_t ctx_size(void) { return sizeof(struct keyed); }
static uint32_t setup(void *c, const uint8_t *key, size_t n)
{
    struct keyed *k = c;
    J(br_aes_, VL_AES, _ctrcbc_init)(&k->aes, key, n);
    br_ccm_init(&k->ccm, &k->aes.vtable);
    return AEAD_OK;
}
static uint32_t seal(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                     const uint8_t *in, size_t len, uint8_t *out, uint8_t *tag, size_t tl)
{
    br_ccm_context *m = &((struct keyed *)c)->ccm;
    (void)key; (void)kl; (void)in;
    if (!br_ccm_reset(m, nonce, nl, al, len, tl))
        return AEAD_ERROR;
    br_ccm_aad_inject(m, aad, al);
    br_ccm_flip(m);
    br_ccm_run(m, 1, out, len);
    (void)br_ccm_get_tag(m, tag);
    return AEAD_OK;
}
static uint32_t open_(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                      const uint8_t *in, size_t len, const uint8_t *tag, size_t tl, uint8_t *out)
{
    br_ccm_context *m = &((struct keyed *)c)->ccm;
    (void)key; (void)kl; (void)in;
    if (!br_ccm_reset(m, nonce, nl, al, len, tl))
        return AEAD_ERROR;
    br_ccm_aad_inject(m, aad, al);
    br_ccm_flip(m);
    br_ccm_run(m, 0, out, len);
    return br_ccm_check_tag(m, tag) ? AEAD_OK : AEAD_REFUSED;
}
/* streamed: br_ccm_flip before the first piece of the message; the count of additional data still to come tells when */
struct streamed { struct keyed k; size_t aad_left; };
static uint32_t stream_size(void) { return sizeof(struct streamed); }
static uint32_t start(void *c, int open, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, size_t al, size_t len, size_t tl)
{
    struct streamed *s = c;
    (void)open;
    (void)setup(&s->k, key, kl);
    if (!br_ccm_reset(&s->k.ccm, nonce, nl, al, len, tl))
        return AEAD_ERROR;
    s->aad_left = al;
    if (al == 0)
        br_ccm_flip(&s->k.ccm);
    return AEAD_OK;
}
static uint32_t aad_(void *c, int open, const uint8_t *aad, size_t al)
{
    struct streamed *s = c;
    (void)open;
    if (al == 0)
        return AEAD_OK;
    br_ccm_aad_inject(&s->k.ccm, aad, al);
    s->aad_left -= al;
    if (s->aad_left == 0)
        br_ccm_flip(&s->k.ccm);
    return AEAD_OK;
}
static size_t update(void *c, int open, const uint8_t *in, size_t len, uint8_t *out)
{
    (void)in;
    br_ccm_run(&((struct streamed *)c)->k.ccm, !open, out, len);
    return len;
}
static uint32_t finish(void *c, int open, uint8_t *out, size_t *n, uint8_t *tag, size_t tl)
{
    br_ccm_context *m = &((struct streamed *)c)->k.ccm;
    (void)out; (void)tl;
    *n = 0;
    if (open)
        return br_ccm_check_tag(m, tag) ? AEAD_OK : AEAD_REFUSED;
    (void)br_ccm_get_tag(m, tag);
    return AEAD_OK;
}

const aead_adapter VL_ADAPTER = {
    .name = VL_NAME, .primitive = AEAD_AES_CCM, .key_lens = AEAD_KEY(16) | AEAD_KEY(24) | AEAD_KEY(32),
    .nonce_lens = 0x3F80u, .tag_lens = 0x15550u, .buffers = AEAD_IN_PLACE, .tag_check = AEAD_TAG_LIBRARY_CALL,
    .after_refusal = AEAD_NOT_STATED, .null_len0_ok = 0, .flags = AEAD_AAD_PIECES | AEAD_LENGTH_REFUSES, .max_call = 0,
    .ctx_size = ctx_size, .stream_size = stream_size, .setup = setup, .seal = seal, .open = open_, .start = start,
    .aad = aad_, .update = update, .finish = finish };
