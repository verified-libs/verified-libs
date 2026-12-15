001550	#elif defined(LIB_MICORING_MANY) || defined(LIB_MICORING_PEEK)
001560	/* Built in its documented SPSC mode (generated mring_config.h, see
001570	 * fetch-libs.sh), as in spsc_c.c. */
001580	#define memcpy model_memcpy
001590	#define memmove model_memmove
001600	#include "mring.h"
001610	#include "mring.c" /* GenMC checks one translation unit */
001620	#undef memcpy
001630	#undef memmove
001640	static mring_t q;
001650	static uint8_t storage[CAP];
001660	static void q_init(void) { mring_init(&q, storage, sizeof storage, CAP, 1); }
001670	
001680	#if defined(LIB_MICORING_MANY)
001690	static size_t q_write(const uint8_t *src, size_t n)
001700	{
001710	    size_t done = 0;
001720	    mring_err_t e = mring_push_many(&q, src, n, &done);
001730	    assert(e == MRING_OK);
001740	    return done;
001750	}
001760	static size_t q_read(uint8_t *dst, size_t n)
001770	{
001780	    size_t done = 0;
001790	    mring_err_t e = mring_pop_many(&q, dst, n, &done);
001800	    assert(e == MRING_OK);
001810	    return done;
001820	}
001830	#else
001840	static size_t q_write(const uint8_t *src, size_t n)
001850	{
001860	    (void)n;
001870	    return mring_push(&q, src) == MRING_OK ? 1 : 0;
001880	}
001890	static size_t q_read(uint8_t *dst, size_t n)
001900	{
001910	    (void)n;
001920	    if (mring_peek(&q, dst) != MRING_OK) return 0;
001930	    mring_err_t e = mring_pop(&q, NULL);   /* discard the peeked element */
001940	    assert(e == MRING_OK);
001950	    return 1;
001960	}
001970	#endif
001980	
