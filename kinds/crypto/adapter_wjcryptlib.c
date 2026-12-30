/* WjCryptLib's SHA-256 adapter of the cryptographic-primitives kind (https://github.com/WaterJuice/WjCryptLib.git, pinned
 * in libs.lock at ea5d1887671b69a0d2c8673b0cdb74572acb94ec, Version_3.1.0). Compiled once per configuration
 * (adapter_wjcryptlib_sha256) with -DVL_ADAPTER=<adapter>, -DVL_NAME="<its name>" and its defines (build.txt; none here).
 * The library's own calls only (lib/WjCryptLib_Sha256.h at the pin):
 *   one-shot: Sha256Calculate(Buffer, BufferSize, Digest) (84-89: "Combines Sha256Initialise, Sha256Update, and
 *     Sha256Finalise into one function", 80-81);
 *   streaming: Sha256Initialise (45-48), Sha256Update (57-62), Sha256Finalise (71-75: "After calling this,
 *     Sha256Initialise must be used to reuse the context", 67-68: reuse_after_final 0).
 *   Its lengths are uint32_t (BufferSize, 61 and 87): max_call 0xFFFFFFFF; the harness's updates are never longer.
 *   The header says nothing of a NULL Buffer with size 0: null_len0_ok 0.
 *   SHA256_HASH is a struct of 32 bytes (30-33), so the digest is written straight to out at any alignment. */
#include "crypto_kind.h"
#include "WjCryptLib_Sha256.h"

static uint32_t ctx_size(void) { return sizeof(Sha256Context); }
static void oneshot(const uint8_t *msg, size_t len, uint8_t *out) { Sha256Calculate(msg, (uint32_t)len, (SHA256_HASH *)out); }
static void init(void *c) { Sha256Initialise(c); }
static void update(void *c, const uint8_t *msg, size_t len) { Sha256Update(c, msg, (uint32_t)len); }
static void final(void *c, uint8_t *out) { Sha256Finalise(c, (SHA256_HASH *)out); }

const sha256_adapter VL_ADAPTER = { VL_NAME, ctx_size, oneshot, init, update, final, 0, 0, 0xFFFFFFFFu };
