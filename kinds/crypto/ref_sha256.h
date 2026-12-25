/* Our SHA-256 (ref_sha256.c): the kinds' reference, never a row. */
#pragma once
#include <stddef.h>
#include <stdint.h>

typedef struct {
    uint32_t h[8];
    uint8_t buf[64];
    uint64_t len;          /* bytes so far */
} ref_sha256_ctx;

void ref_sha256_init(ref_sha256_ctx *c);
void ref_sha256_update(ref_sha256_ctx *c, const uint8_t *p, size_t n);
void ref_sha256_final(ref_sha256_ctx *c, uint8_t out[32]);
void ref_sha256(const uint8_t *p, size_t n, uint8_t out[32]);
