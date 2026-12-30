/* wolfCrypt's SHA-256 adapter of the cryptographic-primitives kind (https://github.com/wolfSSL/wolfssl.git, pinned in
 * libs.lock at e45c9bb894c69176b7c1b8c45aa04fbe258a3370, v5.9.6-stable). Compiled once per configuration (eight:
 * build.txt) with -DVL_ADAPTER=<adapter>, -DVL_NAME="<its name>" and its defines: WOLFSSL_USER_SETTINGS with the
 * library's user settings (wolfssl-settings/user_settings.h: wolfCrypt alone, bare metal, SHA-256 alone), and the
 * configuration's SHA-256 options as wolfcrypt/src/sha256.c:47-56 and configure.ac (--enable-armasm=...,
 * sha256-small) name them. The library's own calls only (doc/dox_comments/header_files/sha256.h and hash.h at the pin):
 *   one-shot: wc_Sha256Hash(data, len, hash) ("Convenience function, handles all the hashing", hash.h:408-414);
 *   streaming: wc_InitSha256 (sha256.h doc 4-32), wc_Sha256Update (37-65), wc_Sha256Final (70-97: "Resets state of
 *     sha256 struct": reuse_after_final 1).
 *   "BAD_ALIGN_E On x86_64, if sha256 is not 16-byte aligned" (8): the harness's context is aligned to 16.
 *   Lengths are word32 (sha256.h:324, hash.h:366): max_call 0xFFFFFFFF; nothing is documented of a NULL data with
 *     len 0: null_len0_ok 0. A call's error code leaves the digest unwritten: the harness's known answers then fail. */
#include "crypto_kind.h"
#include <wolfssl/wolfcrypt/settings.h>
#include <wolfssl/wolfcrypt/sha256.h>
#include <wolfssl/wolfcrypt/hash.h>

static uint32_t ctx_size(void) { return sizeof(wc_Sha256); }
static void oneshot(const uint8_t *msg, size_t len, uint8_t *out) { (void)wc_Sha256Hash(msg, (word32)len, out); }
static void init(void *c) { (void)wc_InitSha256(c); }
static void update(void *c, const uint8_t *msg, size_t len) { (void)wc_Sha256Update(c, msg, (word32)len); }
static void final(void *c, uint8_t *out) { (void)wc_Sha256Final(c, out); }

const sha256_adapter VL_ADAPTER = { VL_NAME, ctx_size, oneshot, init, update, final, 1, 0, 0xFFFFFFFFu };
