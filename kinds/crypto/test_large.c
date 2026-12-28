/* The cryptographic-primitives kind's host-only large lengths (make large; x86_64 only, a 64-bit size_t): SHA-256 of
 * zero bytes at lengths around the 32-bit counters a library may keep, 2^29 bytes (2^32 bits) to 5 GiB, each in one
 * call (where the adapter's max_call allows it) and in 1 MiB updates, against hashlib's digests (bench/gen-vectors.py large: build/gen/large.h). The bytes are
 * pages mapped from nothing (they read as zero and take no memory). Prints one line per case, "KAT<TAB>adapter<TAB>
 * large lengths<TAB>vectors<TAB>passed", and exits 1 on a failure. One configuration per binary, as test_crypto.c. */
#define _GNU_SOURCE
#include <stdio.h>
#include <string.h>
#include <sys/mman.h>
#include "crypto_kind.h"
#include "large.h"

extern const sha256_adapter VL_TEST_ADAPTER;
static _Alignas(16) uint8_t ctx[CRYPTO_CTX_MAX];

int main(void)
{
    const sha256_adapter *ad = &VL_TEST_ADAPTER;
    size_t most = 0;
    for (size_t i = 0; i < LARGE_N; i++)
        if (LARGE_LEN[i] > most)
            most = LARGE_LEN[i];
    const uint8_t *z = mmap(NULL, most, PROT_READ, MAP_PRIVATE | MAP_ANONYMOUS | MAP_NORESERVE, -1, 0);
    if (z == MAP_FAILED) {
        perror("mmap");
        return 2;
    }
    unsigned long n = 0, passed = 0;
    uint8_t d[KAT_DIGEST_BUF];
    for (size_t i = 0; i < LARGE_N; i++) {
        size_t len = LARGE_LEN[i];
        if (ad->max_call == 0 || len <= ad->max_call) {   /* one call only where the library's API takes it */
            kat_unset(d); ad->oneshot(z, len, d);
            n++;
            if (memcmp(d, LARGE_MD + 32 * i, 32) == 0) passed++;
            else printf("FAIL %s: large lengths: one call of %zu bytes\n", ad->name, len);
        }
        ad->init(ctx);
        for (size_t k = 0; k < len; k += 1u << 20)
            ad->update(ctx, z + k, len - k < (1u << 20) ? len - k : (1u << 20));
        kat_unset(d); ad->final(ctx, d);
        n++;
        if (memcmp(d, LARGE_MD + 32 * i, 32) == 0) passed++;
        else printf("FAIL %s: large lengths: %zu bytes in 1 MiB updates\n", ad->name, len);
    }
    printf("KAT\t%s\tlarge lengths\t%lu\t%lu\n", ad->name, n, passed);
    return passed != n;
}
