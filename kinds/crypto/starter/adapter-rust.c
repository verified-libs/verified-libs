/* {{title}}'s SHA-256 adapter of the cryptographic-primitives kind: the C side over the library's glue crate
 * (rust/{{lib}}/src/lib.rs, the crate {{crate}} {{crateversion}} from crates.io), laid whole by
 * lab/tools/model/starter.py; it only calls the glue. Compiled once per configuration ({{ids}}) with
 * -DVL_ADAPTER=<adapter> and -DVL_NAME="<its name>"; the glue is built per configuration with its cfg (build.txt). The
 * glue documents re-use after final and (NULL, 0) as the crate does (VL_REUSE_AFTER_FINAL, VL_NULL_LEN0_OK below,
 * set by hand where the crate's own documentation says so). */
#include "crypto_kind.h"

uint32_t vl_{{libid}}_ctx_size(void);
void vl_{{libid}}_oneshot(const uint8_t *msg, size_t len, uint8_t *out);
void vl_{{libid}}_init(void *ctx);
void vl_{{libid}}_update(void *ctx, const uint8_t *msg, size_t len);
void vl_{{libid}}_final(void *ctx, uint8_t *out);

#ifndef VL_REUSE_AFTER_FINAL
#define VL_REUSE_AFTER_FINAL 0
#endif
#ifndef VL_NULL_LEN0_OK
#define VL_NULL_LEN0_OK 0
#endif
const sha256_adapter VL_ADAPTER = { VL_NAME, vl_{{libid}}_ctx_size, vl_{{libid}}_oneshot, vl_{{libid}}_init,
                                    vl_{{libid}}_update, vl_{{libid}}_final, VL_REUSE_AFTER_FINAL, VL_NULL_LEN0_OK };
