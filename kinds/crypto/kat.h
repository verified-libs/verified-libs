/* The board's known-answer sets (kat.c), as bench/gen-vectors.py defines them: run in every bench image before the
 * timing, and in the host test for every adapter. Each set gives its number of cases and its fold, the SHA-256 (ours,
 * ref_sha256.c) of the concatenated digests the library gave, in order; the runner compares the fold with
 * kat_expected.json. Nothing is compared on the board: the host decides. */
#pragma once
#include <stdint.h>
#include "crypto_kind.h"

#define KAT_NSETS 5u
#define KAT_BUF (4096u + 8u)        /* the message buffer the caller gives: the longest one-shot and offsets 1..3 */

struct kat_set { uint32_t cases; uint8_t fold[32]; };

/* ctx: CRYPTO_CTX_MAX bytes, 8-aligned; buf: KAT_BUF bytes, 8-aligned */
void kat_run(const sha256_adapter *ad, void *ctx, uint8_t *buf, struct kat_set out[KAT_NSETS]);
uint8_t kat_pat(uint32_t i);
