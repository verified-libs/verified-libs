/* The board's known-answer sets of an AEAD configuration (kat_aead.c), run in every bench image before the timing and in
 * the host test for every adapter, and the harness's own way to make one call (test_aead.c uses it too).
 *
 * The stored cases come from the vector block (bench/gen-aead.py: on a board one block per bundle outside the slots, on
 * the host an array): kat_aead_run() finds its primitive's part, hashes it with our SHA-256 before the first case, and
 * gives the digest, which the host compares with the generator's. Each set gives its number of cases and its fold, the
 * SHA-256 (ours, ref_sha256.c) of every case's answers in order: per seal a status byte, the ciphertext and the tag, per
 * open a status byte and the plaintext. Nothing is compared on the board: the host decides (kat_aead_expected.json).
 * A set the library does not take has 0 cases, and a case outside its lengths is left out.
 * This file, kat_aead.c and the numbers of kat_aead_cases.h are the same for all three primitives, AES's from the first
 * ChaCha20-Poly1305 image on, so that no image changes when a primitive's vectors are added to the block. */
#pragma once
#include <stddef.h>
#include <stdint.h>
#include "aead_kind.h"

#define KAT_AEAD_NSETS 5u
#define KAT_AEAD_GUARD 8u           /* bytes behind each output that must stay as they were */
#define KAT_AEAD_TAGBUF 24u         /* a tag of up to 16 bytes and the guard */
#define KAT_AEAD_LONGEST 1024u      /* the longest message of the board's sets */
#define KAT_AEAD_BUF (KAT_AEAD_LONGEST + KAT_AEAD_GUARD)

/* the classes of an output after a refused tag, a set: more than one in a configuration is a finding */
enum { AEAD_SEEN_UNTOUCHED = 1, AEAD_SEEN_ZEROED = 2, AEAD_SEEN_PLAINTEXT = 4, AEAD_SEEN_OTHER = 8 };
#define AEAD_WROTE_PAST 0x10u       /* in a status byte: a guard byte was changed */

struct aead_msg {
    const uint8_t *key, *nonce, *aad, *in;
    uint32_t key_len, nonce_len, aad_len, len, tag_len;
};
struct kat_aead_set { uint32_t cases; uint8_t fold[32]; };
struct kat_aead_result {
    uint32_t found;                 /* 1: the block has this primitive's part */
    uint8_t vectors_sha256[32];
    uint32_t refused_output;        /* AEAD_SEEN_*, the refused tags' set */
    uint32_t bad;                   /* answers wrong by themselves: a seal that failed, an open that refused what was just
                                     * sealed or gave another message, a changed tag accepted. The image times nothing
                                     * then; whether the ciphertexts are right only the folds say */
    struct kat_aead_set set[KAT_AEAD_NSETS];
};

/* the kind's pattern, as SHA-256's sets have it (kat.c kat_pat) */
static inline uint8_t aead_pat(uint32_t i) { return (uint8_t)((i * 167u + 13u) ^ (i >> 8)); }

/* whether the library takes these lengths, by its own fields (aead_kind.h) */
uint32_t kat_aead_takes(const aead_adapter *ad, uint32_t key_len, uint32_t nonce_len, uint32_t tag_len);

/* the library's key setup (AEAD_OK where it has none), and one call with the pointers as they are; in the address
 * sanitizer's build every buffer is a copy exactly as long as it says (kat_aead.c) */
uint32_t kat_aead_setup(const aead_adapter *ad, void *ctx, const uint8_t *key, uint32_t key_len);
uint32_t kat_aead_call(const aead_adapter *ad, void *ctx, int open, const struct aead_msg *m, uint8_t *out, uint8_t *tag, int in_place);

/* One message sealed or opened, the outputs filled with 0x5A first and their guards checked after: the adapter's
 * return value, and AEAD_WROTE_PAST. out holds len + KAT_AEAD_GUARD bytes, tag KAT_AEAD_TAGBUF. in_place: out gets the
 * input first and is given as the input. */
uint32_t kat_aead_seal(const aead_adapter *ad, void *ctx, const struct aead_msg *m, uint8_t *out, uint8_t *tag, int in_place);
uint32_t kat_aead_open(const aead_adapter *ad, void *ctx, const struct aead_msg *m, const uint8_t *tag, uint8_t *out, int in_place);
/* the same through start, aad, update and finish, in pieces (0: one piece); separate buffers where the library takes them */
uint32_t kat_aead_streamed(const aead_adapter *ad, void *ctx, const struct aead_msg *m, int open, uint32_t piece,
                           uint8_t *out, uint8_t *tag);
/* the class of out after a refusal, one of AEAD_SEEN_*; plain NULL: the right plaintext is not known (a changed key,
 * nonce or ciphertext), so what is neither untouched nor zeroed is no class of its own, 0 */
uint32_t kat_aead_class(const struct aead_msg *m, const uint8_t *out, const uint8_t *plain, int in_place);

/* The lengths of set 1 beside the short ones: a host's SIMD code may take over at 256 bytes, and then only the boards run
 * a library's portable code there. */
/* ctx: AEAD_CTX_MAX bytes, 16-aligned; a, b: KAT_AEAD_BUF bytes each */
void kat_aead_run(const aead_adapter *ad, void *ctx, uint8_t *a, uint8_t *b, const uint8_t *block, struct kat_aead_result *r);
