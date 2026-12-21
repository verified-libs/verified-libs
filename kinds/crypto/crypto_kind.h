/* The cryptographic-primitives kind (kinds/crypto; made from the kind skeleton): its adapter interface. The first
 * primitive is SHA-256 (FIPS 180-4); ChaCha20-Poly1305 (RFC 8439) gets an adapter type of its own beside this one.
 * Every library's adapter (its own file, on its branch) fills in one sha256_adapter per configuration, with the
 * library's own calls only:
 *   oneshot(msg, len, out)   the whole message in one call, the 32-byte digest to out
 *   init(ctx), update(ctx, msg, len) any number of times, final(ctx, out)
 * ctx is the harness's buffer of CRYPTO_CTX_MAX bytes, aligned to 16 (wolfCrypt asks 16 on x86_64); ctx_size() says how much of it the library's
 * context takes (a larger context is refused by the harness). reuse_after_final: 1 where the library documents that
 * a context takes a new message after final without init again; the harness calls init first otherwise.
 * null_len0_ok: 1 where the library documents a NULL pointer with length 0 as allowed; otherwise the harness's
 * (NULL, 0) cases pass a valid pointer with length 0 (a library is held to its own contract, never to ours).
 * max_call: the longest message one call takes by the library's own API (WjCryptLib's lengths are uint32_t), 0 for no
 * limit; the host's large lengths (test_large.c) give a longer one in one call only where it is 0 or not exceeded. */
#pragma once
#include <stddef.h>
#include <stdint.h>

#define SHA256_DIGEST 32u
#define CRYPTO_CTX_MAX 512u

/* an operation as the board's time_call() times it (firmware/common/<board>/board.h, bench/bench.h): a, b -> result */
typedef uint32_t (*crypto_op)(uintptr_t a, uintptr_t b);

typedef struct {
    const char *name;                       /* the configuration's name, as configs.txt has it */
    uint32_t (*ctx_size)(void);             /* the bytes of the library's context */
    void (*oneshot)(const uint8_t *msg, size_t len, uint8_t *out);
    void (*init)(void *ctx);
    void (*update)(void *ctx, const uint8_t *msg, size_t len);
    void (*final)(void *ctx, uint8_t *out);
    uint32_t reuse_after_final;
    uint32_t null_len0_ok;
    uint64_t max_call;
} sha256_adapter;

/* The digest buffer of the known-answer tests (kat.c, test_crypto.c, test_large.c): filled with a fixed byte before
 * every one-shot and every final. A call that fails and writes no digest (an error code an adapter cannot return) then
 * leaves these bytes, never the digest of the case before, which many neighbouring cases expect too. */
#define KAT_DIGEST_BUF 36u          /* 32 bytes, and the digest at offsets 1..3 */
static inline void kat_unset(uint8_t d[KAT_DIGEST_BUF])
{
    for (unsigned i = 0; i < KAT_DIGEST_BUF; i++)
        d[i] = 0x5A;
}
