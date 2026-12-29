/* orion's SHA-256 adapter of the cryptographic-primitives kind: the C side over the library's glue crate
 * (rust/orion/src/lib.rs, the crate orion 0.18.2 from crates.io), laid whole by
 * lab/tools/model/starter.py; it only calls the glue. Compiled once per configuration (adapter_orion_sha256) with
 * -DVL_ADAPTER=<adapter> and -DVL_NAME="<its name>"; the glue is built per configuration with its cfg (build.txt). The
 * glue documents re-use after final and (NULL, 0) as the crate does (VL_REUSE_AFTER_FINAL, VL_NULL_LEN0_OK below,
 * set by hand where the crate's own documentation says so). */
#include "crypto_kind.h"

uint32_t vl_orion_ctx_size(void);
void vl_orion_oneshot(const uint8_t *msg, size_t len, uint8_t *out);
void vl_orion_init(void *ctx);
void vl_orion_update(void *ctx, const uint8_t *msg, size_t len);
void vl_orion_final(void *ctx, uint8_t *out);

#ifndef VL_REUSE_AFTER_FINAL
#define VL_REUSE_AFTER_FINAL 0
#endif
#ifndef VL_NULL_LEN0_OK
#define VL_NULL_LEN0_OK 0
#endif
/* thin calls of our own, so that the adapter's code lies before the gap and the crate's behind it, as every image of
 * the kind has it (bench/onecrypto.py check()) */
static uint32_t ctx_size(void) { return vl_orion_ctx_size(); }
static void oneshot(const uint8_t *msg, size_t len, uint8_t *out) { vl_orion_oneshot(msg, len, out); }
static void init(void *ctx) { vl_orion_init(ctx); }
static void update(void *ctx, const uint8_t *msg, size_t len) { vl_orion_update(ctx, msg, len); }
static void final(void *ctx, uint8_t *out) { vl_orion_final(ctx, out); }

const sha256_adapter VL_ADAPTER = { VL_NAME, ctx_size, oneshot, init, update, final, VL_REUSE_AFTER_FINAL,
                                    VL_NULL_LEN0_OK, 0 };   /* max_call 0: a Rust slice takes any length */
