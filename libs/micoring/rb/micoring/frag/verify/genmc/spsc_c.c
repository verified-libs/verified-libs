000520	#elif defined(LIB_MICORING)
000530	/* Built in its documented SPSC mode: the generated mring_config.h (see
000540	 * fetch-libs.sh) selects MRING_CONCURRENCY_SPSC_ATOMIC, which uses the GCC
000550	 * __atomic builtins with acquire/release. Items are copied with memcpy and
000560	 * memmove and a run-time size: byte loops as for kostyk (memmove one handles
000570	 * overlap in both directions). */
000580	#include <string.h>
000590	static void *model_memcpy(void *dst, const void *src, size_t n)
000600	{
000610	    uint8_t *d = dst;
000620	    const uint8_t *s = src;
000630	    for (size_t i = 0; i < n; i++) d[i] = s[i];
000640	    return dst;
000650	}
000660	static void *model_memmove(void *dst, const void *src, size_t n)
000670	{
000680	    uint8_t *d = dst;
000690	    const uint8_t *s = src;
000700	    if (d < s) for (size_t i = 0; i < n; i++) d[i] = s[i];
000710	    else for (size_t i = n; i-- > 0;) d[i] = s[i];
000720	    return dst;
000730	}
000740	#define memcpy model_memcpy
000750	#define memmove model_memmove
000760	#include "mring.h"
000770	#include "mring.c"   /* GenMC checks one translation unit */
000780	#undef memcpy
000790	#undef memmove
000800	static mring_t q;
000810	static uint8_t storage[CAP];
000820	static void q_init(void) { mring_init(&q, storage, sizeof storage, CAP, 1); }
000830	static bool q_push(uint8_t v) { return mring_push(&q, &v) == MRING_OK; }
000840	static bool q_pop(uint8_t *v) { return mring_pop(&q, v) == MRING_OK; }
000850	
