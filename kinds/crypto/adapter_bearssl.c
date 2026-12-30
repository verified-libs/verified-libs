/* BearSSL's SHA-256 adapter of the cryptographic-primitives kind (https://www.bearssl.org/git/BearSSL, pinned in
 * libs.lock at 7bea48e5e850ab4cafbe68d3765cdaba13a86d6f). Compiled once per configuration (adapter_bearssl_sha256) with
 * -DVL_ADAPTER=<adapter>, -DVL_NAME="<its name>" and its defines (build.txt; none here). The library's own calls only
 * (inc/bearssl_hash.h at the pin): br_sha256_init (694), br_sha256_update (708, the same as br_sha224_update, 710),
 * br_sha256_out (725). BearSSL has no one-shot call for SHA-256: one-shot is init, update and out here.
 *   "If the number of bytes (`len`) is zero, then the data pointer (`data`) is ignored and may be `NULL`, and this
 *     function does nothing." (701-702): null_len0_ok 1.
 *   br_sha256_out: "The context itself is not modified, so extra bytes may be injected afterwards to continue that
 *     computation" (719-721): a continuation, not a new message; init again (reuse_after_final 0). size_t lengths. */
#include "crypto_kind.h"
#include "bearssl_hash.h"

static uint32_t ctx_size(void) { return sizeof(br_sha256_context); }
static void oneshot(const uint8_t *msg, size_t len, uint8_t *out)
{
    br_sha256_context c;
    br_sha256_init(&c);
    br_sha256_update(&c, msg, len);
    br_sha256_out(&c, out);
}
static void init(void *c) { br_sha256_init(c); }
static void update(void *c, const uint8_t *msg, size_t len) { br_sha256_update(c, msg, len); }
static void final(void *c, uint8_t *out) { br_sha256_out(c, out); }

const sha256_adapter VL_ADAPTER = { VL_NAME, ctx_size, oneshot, init, update, final, 0, 1, 0 };
