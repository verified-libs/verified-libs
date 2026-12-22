/* amosnier/sha-2's SHA-256 adapter of the cryptographic-primitives kind (https://github.com/amosnier/sha-2.git, pinned
 * in libs.lock at 565f65009bdd98267361b17d50cddd7c9beb3e6c). Compiled once per configuration (adapter_amosnier_sha256)
 * with -DVL_ADAPTER=<adapter>, -DVL_NAME="<its name>" and its defines (build.txt; none here). The library's own calls
 * only (sha-256.h at the pin):
 *   one-shot: calc_sha_256(hash, input, len) (sha-256.h:52; "If all of the data ... is available in a contiguous buffer
 *     in memory, this is the function you should use", 45-46);
 *   streaming: sha_256_init(sha_256, hash) gives the hash array where the result is delivered (66), sha_256_write (83)
 *     any number of times, sha_256_close (99), after which "the result is available in the hash buffer that initially
 *     was provided" (91-92). The context's size is the library's struct Sha_256 (120 bytes on the boards; the running
 *     state is in it, sha-256.h:36). The 32-byte array for the result is the caller's: it is named at init and must
 *     live until close. The adapter keeps it beside the struct in the harness's context buffer, and the streamed final
 *     copies it out, inside the timed call.
 *   "If either of the passed pointers is NULL, the results are unpredictable." (48, 64, 81): null_len0_ok 0.
 *   "Once a SHA-256 hash has been calculated ... a SHA-256 structure can be initialized again for the next
 *     calculation" (61-62): initialised again, never re-used after close (reuse_after_final 0). */
#include <string.h>
#include "crypto_kind.h"
#include "sha-256.h"

struct ctx { struct Sha_256 s; uint8_t hash[SIZE_OF_SHA_256_HASH]; };

_Static_assert(sizeof(struct ctx) <= CRYPTO_CTX_MAX, "the struct and the result's array fit the harness's buffer");

static uint32_t ctx_size(void) { return sizeof(struct Sha_256); }
static void oneshot(const uint8_t *msg, size_t len, uint8_t *out) { calc_sha_256(out, msg, len); }
static void init(void *c) { sha_256_init(&((struct ctx *)c)->s, ((struct ctx *)c)->hash); }
static void update(void *c, const uint8_t *msg, size_t len) { sha_256_write(&((struct ctx *)c)->s, msg, len); }
static void final(void *c, uint8_t *out)
{
    sha_256_close(&((struct ctx *)c)->s);
    memcpy(out, ((struct ctx *)c)->hash, SIZE_OF_SHA_256_HASH);
}

const sha256_adapter VL_ADAPTER = { VL_NAME, ctx_size, oneshot, init, update, final, 0, 0, 0 };   /* size_t lengths */
