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
001980-micoring-01	#elif defined(LIB_MICORING_ZC)
001980-micoring-02	/* micoring's zero-copy interface (mring_zc.h, v1.0.1) in the SPSC mode of the generated mring_config.h: one reservation
001980-micoring-03	 * per call, of one or two spans, filled or read in place, then committed or released whole. */
001980-micoring-04	#define memcpy model_memcpy
001980-micoring-05	#define memmove model_memmove
001980-micoring-06	#include "mring_zc.h"
001980-micoring-07	#include "mring_zc.c" /* GenMC checks one translation unit */
001980-micoring-08	#undef memcpy
001980-micoring-09	#undef memmove
001980-micoring-10	static mring_zc_t q;
001980-micoring-11	static uint8_t storage[CAP];
001980-micoring-12	static void q_init(void) { mring_zc_init(&q, storage, sizeof storage, CAP, 1, 1); }
001980-micoring-13	static size_t q_write(const uint8_t *src, size_t n)
001980-micoring-14	{
001980-micoring-15	    mring_zc_lease_t l;
001980-micoring-16	    if (mring_zc_write_reserve(&q, n, false, &l) != MRING_ZC_OK) return 0;
001980-micoring-17	    for (size_t s = 0, i = 0; s < l.span_count; s++)
001980-micoring-18	        for (size_t k = 0; k < l.spans[s].count; k++) l.spans[s].data[k] = src[i++];
001980-micoring-19	    mring_zc_err_t e = mring_zc_write_commit(&q, &l, l.count);
001980-micoring-20	    assert(e == MRING_ZC_OK);
001980-micoring-21	    return l.count;
001980-micoring-22	}
001980-micoring-23	static size_t q_read(uint8_t *dst, size_t n)
001980-micoring-24	{
001980-micoring-25	    mring_zc_lease_t l;
001980-micoring-26	    if (mring_zc_read_reserve(&q, n, false, &l) != MRING_ZC_OK) return 0;
001980-micoring-27	    for (size_t s = 0, i = 0; s < l.span_count; s++)
001980-micoring-28	        for (size_t k = 0; k < l.spans[s].count; k++) dst[i++] = l.spans[s].data[k];
001980-micoring-29	    mring_zc_err_t e = mring_zc_read_release(&q, &l, l.count);
001980-micoring-30	    assert(e == MRING_ZC_OK);
001980-micoring-31	    return l.count;
001980-micoring-32	}
001980-micoring-33	
