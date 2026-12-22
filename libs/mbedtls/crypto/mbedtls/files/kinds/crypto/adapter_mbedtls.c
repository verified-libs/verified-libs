/* Mbed TLS's SHA-256 adapter of the cryptographic-primitives kind (https://github.com/Mbed-TLS/mbedtls.git, pinned in
 * libs.lock at 82e69999f91126589a28b70dd75b69fbcabe2711, v3.6.8). Compiled once per configuration
 * (adapter_mbedtls_sha256, adapter_mbedtls_sha256_smaller) with -DVL_ADAPTER=<adapter>, -DVL_NAME="<its name>" and its
 * defines (build.txt: MBEDTLS_SHA256_SMALLER for the second, include/mbedtls/mbedtls_config.h:1552-1565; the rest of
 * the default configuration as shipped). The library's own calls only (include/mbedtls/sha256.h at the pin):
 *   one-shot: mbedtls_sha256(input, ilen, output, 0) (167-170; is224 0: SHA-256);
 *   streaming: mbedtls_sha256_init (60), mbedtls_sha256_starts(ctx, 0) (95), mbedtls_sha256_update (110-112),
 *     mbedtls_sha256_finish (127-128). The header says nothing of a new message after finish: init and starts again
 *     (reuse_after_final 0); input "must be a readable buffer of length ilen Bytes" (102-104): null_len0_ok 0.
 *   A call's error code (a negative value) leaves the digest unwritten: the harness's known answers then fail.
 *   size_t lengths: max_call 0. */
#include "crypto_kind.h"
#include "mbedtls/sha256.h"

static uint32_t ctx_size(void) { return sizeof(mbedtls_sha256_context); }
static void oneshot(const uint8_t *msg, size_t len, uint8_t *out) { (void)mbedtls_sha256(msg, len, out, 0); }
static void init(void *c)
{
    mbedtls_sha256_init(c);
    (void)mbedtls_sha256_starts(c, 0);
}
static void update(void *c, const uint8_t *msg, size_t len) { (void)mbedtls_sha256_update(c, msg, len); }
static void final(void *c, uint8_t *out) { (void)mbedtls_sha256_finish(c, out); }

const sha256_adapter VL_ADAPTER = { VL_NAME, ctx_size, oneshot, init, update, final, 0, 0, 0 };
