/* {{title}}'s SHA-256 adapter of the cryptographic-primitives kind ({{url}}, pinned in libs.lock at {{pin}}), laid by
 * lab/tools/model/starter.py. Compiled once per configuration ({{ids}}) with -DVL_ADAPTER=<adapter>, -DVL_NAME="<its
 * name>" and that configuration's defines (build.txt). By hand (RUNBOOK 4.7 step 2): the body, with the library's own
 * calls only, each with its lines at the pin; then remove the #error. */
#include "crypto_kind.h"

#error "{{lib}}: the adapter's body is written by hand (RUNBOOK 4.7 step 2)"

/* the library's context in the harness's buffer (ctx, CRYPTO_CTX_MAX bytes, 8-aligned):
 * static uint32_t ctx_size(void) { return sizeof(<the library's context>); }
 * static void oneshot(const uint8_t *msg, size_t len, uint8_t *out) { ... }
 * static void init(void *ctx) { ... }
 * static void update(void *ctx, const uint8_t *msg, size_t len) { ... }
 * static void final(void *ctx, uint8_t *out) { ... }
 * const sha256_adapter VL_ADAPTER = { VL_NAME, ctx_size, oneshot, init, update, final,
 *     <reuse_after_final: 1 only where the library documents a new message after final without init>,
 *     <null_len0_ok: 1 only where the library documents a NULL pointer with length 0 as allowed>,
 *     <max_call: the longest message one call takes by its API (e.g. 0xFFFFFFFF for a uint32_t length), 0 for none> }; */
