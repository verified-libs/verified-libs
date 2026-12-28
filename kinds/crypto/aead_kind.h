/* The cryptographic-primitives kind (kinds/crypto): the adapter interface of its authenticated-encryption primitives,
 * ChaCha20-Poly1305 (RFC 8439), AES-GCM (NIST SP 800-38D) and AES-CCM (SP 800-38C), beside SHA-256's sha256_adapter
 * (crypto_kind.h). Every library's adapter (its own file, on its branch) fills in one aead_adapter per configuration,
 * with the library's own calls only.
 *
 * Return values are ours: AEAD_OK done (seal) or accepted (open), AEAD_REFUSED the tag was refused, AEAD_ERROR the
 * library reported anything else. An adapter never turns an error into one of the other two.
 *
 *   init()             the library's own one-time start (tables built in RAM), or NULL. Called once per start.
 *   setup(ctx, key)    the library's own key setup into ctx, or NULL where the key is given in each call. The harness
 *                      calls it once per key; several messages may follow.
 *   seal, open         one message in one call. They get the key again, so that a library without a key setup needs no
 *                      copy of ours; one with a key setup ignores it. in == out only where buffers allows it.
 *   start, aad, update, finish    the streamed form, or all four NULL. start gets every length, because CCM needs them.
 *                      aad is called at least once (with length 0 where there is none), then update at least once
 *                      (with length 0 for an empty message); in one piece unless AEAD_AAD_PIECES is set. update gives
 *                      the bytes it wrote to out, AEAD_FAILED on an error; finish writes what is left (*n bytes), and
 *                      the tag (open 0) or checks it (open 1).
 *   keystream          host only (AEAD_HOST, else NULL): the library's own ChaCha20 call with a start counter.
 *   open_joined        host only: the library's own open call that takes ciphertext and tag as one input of in_len
 *                      bytes, or NULL; for inputs shorter than the tag.
 * ctx is the harness's buffer of AEAD_CTX_MAX bytes, aligned to 16; ctx_size() says what setup fills of it (0 without a
 * key setup), stream_size() what the streamed form takes of it (0 without one). The library keeps nothing else between calls.
 *
 * A library is held to its own documentation, never to ours, by the fields below: the harness calls nothing outside
 * them and counts such a case as not taken by the library, never as passed. */
#pragma once
#include <stddef.h>
#include <stdint.h>

enum { AEAD_CHACHA20_POLY1305 = 1, AEAD_AES_GCM = 2, AEAD_AES_CCM = 3 };             /* primitive */
enum { AEAD_OK = 0, AEAD_REFUSED = 1, AEAD_ERROR = 2 };
/* buffers: in == out or separate; AEAD_OPEN_IN_PLACE: sealed into a separate buffer, opened either way */
enum { AEAD_BOTH = 0, AEAD_IN_PLACE = 1, AEAD_SEPARATE = 2, AEAD_OPEN_IN_PLACE = 3 };
/* who compares the tag: the library in the open call; a check function of the library the caller must call; the adapter */
enum { AEAD_TAG_LIBRARY = 0, AEAD_TAG_LIBRARY_CALL = 1, AEAD_TAG_ADAPTER = 2 };      /* tag_check */
/* what the library documents of the output after a refused tag */
enum { AEAD_NOT_STATED = 0, AEAD_UNTOUCHED = 1, AEAD_ZEROED = 2 };                   /* after_refusal */
/* null_len0_ok, a set: only where the library says outright that the pointer may be NULL with length 0 (in Rust: that the
 * additional data may be None, which the glue makes of NULL) */
enum { AEAD_NULL_AAD = 1, AEAD_NULL_MSG = 2 };
/* flags, a set: aad may be called more than once; the ChaCha20 call documents that it refuses a counter that would wrap;
 * it documents that it does not give the key stream's last block (counter 0xffffffff); its streamed form seals only;
 * buffers says separate, and the host test gives it the generated lengths in place too, for the right answers alone; it
 * documents that it refuses a message longer than its nonce allows (AES-CCM); it documents that a streamed operation must
 * be ended before its context is used again */
enum { AEAD_AAD_PIECES = 1, AEAD_COUNTER_REFUSES = 2, AEAD_COUNTER_NOT_LAST = 4, AEAD_STREAM_SEALS = 8,
       AEAD_HOST_IN_PLACE = 16, AEAD_LENGTH_REFUSES = 32, AEAD_END_FIRST = 64 };

#define AEAD_KEY(bytes) (1u << ((bytes) / 8u))      /* key_lens: a set of 16, 24, 32 bytes */
#define AEAD_LEN(bytes) (1u << (bytes))             /* nonce_lens, tag_lens: a set of 1 to 31 bytes */
#define AEAD_LEN_OTHER 1u                           /* nonce_lens: any longer nonce too */

#define AEAD_CTX_MAX 8192u
#define AEAD_FAILED ((size_t)-1)

typedef struct {
    const char *name;                       /* the configuration's name, as configs.txt has it */
    uint32_t primitive;
    uint32_t key_lens, nonce_lens, tag_lens;
    uint32_t buffers, tag_check, after_refusal, null_len0_ok, flags;
    uint64_t max_call;                      /* the longest message or additional data of one call, 0 for no limit */
    uint32_t (*ctx_size)(void);
    uint32_t (*stream_size)(void);
    void (*init)(void);
    uint32_t (*setup)(void *ctx, const uint8_t *key, size_t key_len);
    uint32_t (*seal)(void *ctx, const uint8_t *key, size_t key_len, const uint8_t *nonce, size_t nonce_len,
                     const uint8_t *aad, size_t aad_len, const uint8_t *in, size_t len, uint8_t *out, uint8_t *tag,
                     size_t tag_len);
    uint32_t (*open)(void *ctx, const uint8_t *key, size_t key_len, const uint8_t *nonce, size_t nonce_len,
                     const uint8_t *aad, size_t aad_len, const uint8_t *in, size_t len, const uint8_t *tag,
                     size_t tag_len, uint8_t *out);
    uint32_t (*start)(void *ctx, int open, const uint8_t *key, size_t key_len, const uint8_t *nonce, size_t nonce_len,
                      size_t aad_len, size_t len, size_t tag_len);
    uint32_t (*aad)(void *ctx, int open, const uint8_t *aad, size_t aad_len);
    size_t (*update)(void *ctx, int open, const uint8_t *in, size_t len, uint8_t *out);
    uint32_t (*finish)(void *ctx, int open, uint8_t *out, size_t *n, uint8_t *tag, size_t tag_len);
    uint32_t (*keystream)(const uint8_t *key, const uint8_t *nonce, uint32_t counter, const uint8_t *in, size_t len,
                          uint8_t *out);
    uint32_t (*open_joined)(const uint8_t *key, const uint8_t *nonce, const uint8_t *aad, size_t aad_len,
                            const uint8_t *in, size_t in_len, uint8_t *out);
#if !defined(__arm__)
    /* the host test's alone, no board call comes near them, 0 for none: the longest additional data where that is another
     * limit than max_call's (AEAD_AAD_MAX), and the longest message opened where more can be sealed (AEAD_OPEN_MAX) */
    uint64_t aad_max, open_max;
#endif
} aead_adapter;

/* a host-only call or limit in a descriptor: on a board a call would be linked, and counted in the library's flash */
#if defined(__arm__)
#define AEAD_HOST(f) NULL
#define AEAD_AAD_MAX(n)
#define AEAD_OPEN_MAX(n)
#else
#define AEAD_HOST(f) (f)
#define AEAD_AAD_MAX(n) .aad_max = (n),
#define AEAD_OPEN_MAX(n) .open_max = (n),
#endif

/* The tag comparison where the library leaves it to the caller (tag_check AEAD_TAG_ADAPTER, a streamed form): all bytes,
 * no early exit. One function for every adapter; it is compiled into the adapter, so its time and bytes are counted. */
static inline uint32_t aead_tag_differs(const uint8_t *a, const uint8_t *b, size_t n)
{
    uint32_t d = 0;
    for (size_t i = 0; i < n; i++)
        d |= (uint32_t)(a[i] ^ b[i]);
    return d ? AEAD_REFUSED : AEAD_OK;
}
