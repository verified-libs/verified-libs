/* GenMC: diffstorm cb's block calls between two threads (the producer one cb_insert_bulk, the consumer one
 * cb_remove_bulk of the same count, asserting the values). BLK items per call, BUF slots; CB_MEMCPY_THRESHOLD as the
 * library documents it (default 8). The barrier is mapped to a seq_cst fence, as in verify/genmc/diffstorm_spsc.c. */
#include <assert.h>
#include <pthread.h>
#include <stdatomic.h>
#include <stdint.h>
#include <genmc.h>
#define CB_MEMORY_BARRIER() atomic_thread_fence(memory_order_seq_cst)
#include <string.h>
#include <stddef.h>
/* GenMC cannot track memcpy with a run-time length (it would hide the buffer accesses from the race check): a byte
 * loop with the same semantics replaces it in the library code, as verify/genmc/block_c.c does; cb_init's memset
 * clears static, already zero objects before the threads exist, so it is checked to be a clear and left out */
static void *model_memcpy(void *dst, const void *src, size_t n) { uint8_t *d = dst; const uint8_t *s = src;
    for (size_t i = 0; i < n; i++) d[i] = s[i]; return dst; }
static void *model_memset(void *dst, int c, size_t n) { (void)n; assert(c == 0); return dst; }
#define memcpy model_memcpy
#define memset model_memset
#include "cb.c"
#undef memcpy
#undef memset
#ifndef BLK
#define BLK 2
#endif
#ifndef BUF
#define BUF 4
#endif
static cb ring;
static CbItem storage[BUF];
static void *producer(void *a) { (void)a; CbItem in[BLK]; for (int i = 0; i < BLK; i++) in[i] = (CbItem)(i + 1);
    __VERIFIER_assume(cb_insert_bulk(&ring, in, BLK) == BLK); return 0; }
static void *consumer(void *a) { (void)a; CbItem out[BLK] = {0};
    __VERIFIER_assume(cb_remove_bulk(&ring, out, BLK) == BLK);
    for (int i = 0; i < BLK; i++) assert(out[i] == (CbItem)(i + 1)); return 0; }
int main(void) { pthread_t p, c; cb_init(&ring, storage, BUF);
    pthread_create(&p, 0, producer, 0); pthread_create(&c, 0, consumer, 0);
    pthread_join(p, 0); pthread_join(c, 0); return 0; }
