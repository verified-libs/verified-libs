/* BearSSL's AES-GCM adapter of the cryptographic-primitives kind (https://www.bearssl.org/git/BearSSL, pinned
 * in libs.lock at 7bea48e5e850ab4cafbe68d3765cdaba13a86d6f). Compiled once per configuration with -DVL_ADAPTER=<adapter>,
 * -DVL_NAME="<its name>", -DVL_AES=<ct or small> and -DVL_GHASH=<the GHASH the caller picks> (build.txt). The library's
 * own calls only (inc/bearssl_aead.h and bearssl_block.h at the pin):
 *   setup: br_aes_<..>_ctr_init and br_gcm_init, both contexts in the harness's buffer; a message: br_gcm_reset,
 *     _aad_inject, _flip, _run, then _get_tag_trunc, or opened _check_tag_trunc, which "1 on success (exact match of tag
 *     value), 0 otherwise": tag_check library-call. "it is encrypted in place", "it is decrypted in place": in-place. So the
 *     text is decrypted before the tag is known; of the data then the header says nothing: not stated.
 *   "IV can have arbitrary length"; the tag "MUST be no more than 16, but it may be smaller". Nothing of a NULL pointer:
 *     null_len0_ok 0. size_t lengths: max_call 0.
 *   streamed: the same calls, "Additional data can be injected in several chunks of arbitrary length", "Data may be
 *     provided in several chunks of arbitrary length".
 *   BR_LE_UNALIGNED=0 and BR_BE_UNALIGNED=0 on the host (build.txt; src/config.h): src/inner.h turns them on for x86
 *     alone; so the host runs the code the boards run. */
#include "aead_kind.h"
#include "bearssl_aead.h"

#define J2(a, b, c) a##b##c
#define J(a, b, c) J2(a, b, c)
struct keyed { br_gcm_context gcm; J(br_aes_, VL_AES, _ctr_keys) aes; };

static uint32_t ctx_size(void) { return sizeof(struct keyed); }
static uint32_t setup(void *c, const uint8_t *key, size_t n)
{
    struct keyed *k = c;
    J(br_aes_, VL_AES, _ctr_init)(&k->aes, key, n);
    br_gcm_init(&k->gcm, &k->aes.vtable, VL_GHASH);
    return AEAD_OK;
}
static void begin(br_gcm_context *g, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al)
{
    br_gcm_reset(g, nonce, nl);
    br_gcm_aad_inject(g, aad, al);
    br_gcm_flip(g);
}
static uint32_t seal(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                     const uint8_t *in, size_t len, uint8_t *out, uint8_t *tag, size_t tl)
{
    br_gcm_context *g = &((struct keyed *)c)->gcm;
    (void)key; (void)kl; (void)in;
    begin(g, nonce, nl, aad, al);
    br_gcm_run(g, 1, out, len);
    br_gcm_get_tag_trunc(g, tag, tl);
    return AEAD_OK;
}
static uint32_t open_(void *c, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, const uint8_t *aad, size_t al,
                      const uint8_t *in, size_t len, const uint8_t *tag, size_t tl, uint8_t *out)
{
    br_gcm_context *g = &((struct keyed *)c)->gcm;
    (void)key; (void)kl; (void)in;
    begin(g, nonce, nl, aad, al);
    br_gcm_run(g, 0, out, len);
    return br_gcm_check_tag_trunc(g, tag, tl) ? AEAD_OK : AEAD_REFUSED;
}
/* streamed: br_gcm_flip before the first piece of the message; the count of additional data still to come tells when */
struct streamed { struct keyed k; size_t aad_left; };
static uint32_t stream_size(void) { return sizeof(struct streamed); }
static uint32_t start(void *c, int open, const uint8_t *key, size_t kl, const uint8_t *nonce, size_t nl, size_t al, size_t len, size_t tl)
{
    struct streamed *s = c;
    (void)open; (void)len; (void)tl;
    (void)setup(&s->k, key, kl);
    br_gcm_reset(&s->k.gcm, nonce, nl);
    s->aad_left = al;
    if (al == 0)
        br_gcm_flip(&s->k.gcm);
    return AEAD_OK;
}
static uint32_t aad_(void *c, int open, const uint8_t *aad, size_t al)
{
    struct streamed *s = c;
    (void)open;
    if (al == 0)
        return AEAD_OK;
    br_gcm_aad_inject(&s->k.gcm, aad, al);
    s->aad_left -= al;
    if (s->aad_left == 0)
        br_gcm_flip(&s->k.gcm);
    return AEAD_OK;
}
static size_t update(void *c, int open, const uint8_t *in, size_t len, uint8_t *out)
{
    (void)in;
    br_gcm_run(&((struct streamed *)c)->k.gcm, !open, out, len);
    return len;
}
static uint32_t finish(void *c, int open, uint8_t *out, size_t *n, uint8_t *tag, size_t tl)
{
    br_gcm_context *g = &((struct streamed *)c)->k.gcm;
    (void)out;
    *n = 0;
    if (open)
        return br_gcm_check_tag_trunc(g, tag, tl) ? AEAD_OK : AEAD_REFUSED;
    br_gcm_get_tag_trunc(g, tag, tl);
    return AEAD_OK;
}

const aead_adapter VL_ADAPTER = {
    .name = VL_NAME, .primitive = AEAD_AES_GCM, .key_lens = AEAD_KEY(16) | AEAD_KEY(24) | AEAD_KEY(32),
    .nonce_lens = 0xFFFFFFFEu | AEAD_LEN_OTHER, .tag_lens = 0x1FFFEu, .buffers = AEAD_IN_PLACE, .tag_check = AEAD_TAG_LIBRARY_CALL,
    .after_refusal = AEAD_NOT_STATED, .null_len0_ok = 0, .flags = AEAD_AAD_PIECES, .max_call = 0, .ctx_size = ctx_size,
    .stream_size = stream_size, .setup = setup, .seal = seal, .open = open_, .start = start, .aad = aad_, .update = update,
    .finish = finish };
