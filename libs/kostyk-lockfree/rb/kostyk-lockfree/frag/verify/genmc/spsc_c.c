000160	#elif defined(LIB_KOSTYK)
000170	/* lf_spsc copies items with memcpy and a run-time element size, which GenMC
000180	 * cannot track; a byte loop with the same semantics replaces it (as for lwrb
000190	 * in lwrb_spsc.c). string.h first, so its declaration keeps its name. */
000200	#include <string.h>
000210	static void *model_memcpy(void *dst, const void *src, size_t n)
000220	{
000230	    uint8_t *d = dst;
000240	    const uint8_t *s = src;
000250	    for (size_t i = 0; i < n; i++) d[i] = s[i];
000260	    return dst;
000270	}
000280	#define memcpy model_memcpy
000290	#include "lockfree.h"   /* header-only */
000300	#undef memcpy
000310	static lf_spsc_ring_t q;
000320	static uint8_t storage[CAP];
000330	static void q_init(void) { lf_spsc_init(&q, storage, CAP, 1); }
000340	static bool q_push(uint8_t v) { return lf_spsc_push(&q, &v); }
000350	static bool q_pop(uint8_t *v) { return lf_spsc_pop(&q, v); }
000360	
