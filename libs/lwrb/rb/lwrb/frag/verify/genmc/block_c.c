000740	#elif defined(LIB_LWRB_BLOCK) || defined(LIB_LWRB_ZC)
000750	#include "lwrb/lwrb.h"
000760	/* lwrb_init (from v3.4.0) clears the whole structure with memset, which
000770	 * GenMC cannot model over atomic objects ("Invalid call to memset()"). The
000780	 * structure here is a static object, zero from the start, and lwrb_init runs
000790	 * before the threads exist: clearing it to zero changes nothing, so the model
000800	 * leaves the write out and only checks that zero is the value asked for. */
000810	static void *model_memset(void *dst, int c, size_t n)
000820	{
000830	    (void)n;
000840	    assert(c == 0);
000850	    return dst;
000860	}
000870	#define memcpy model_memcpy
000880	#define memset model_memset
000890	#include "lwrb/lwrb.c" /* GenMC checks one translation unit */
000900	#undef memcpy
000910	#undef memset
000920	static lwrb_t rb;
000930	static uint8_t storage[CAP];
000940	static void q_init(void) { lwrb_init(&rb, storage, CAP); }
000950	
000960	#if defined(LIB_LWRB_BLOCK)
000970	static size_t q_write(const uint8_t *src, size_t n) { return lwrb_write(&rb, src, n); }
000980	static size_t q_read(uint8_t *dst, size_t n) { return lwrb_read(&rb, dst, n); }
000990	#else
001000	/* The DMA pattern: ask for the linear block, fill/drain it in place, then
001010	 * publish with lwrb_advance / release with lwrb_skip. */
001020	static size_t q_write(const uint8_t *src, size_t n)
001030	{
001040	    uint8_t *a = lwrb_get_linear_block_write_address(&rb);
001050	    size_t len = lwrb_get_linear_block_write_length(&rb);
001060	    if (len > n) len = n;
001070	    for (size_t i = 0; i < len; i++) a[i] = src[i];
001080	    return lwrb_advance(&rb, len);
001090	}
001100	static size_t q_read(uint8_t *dst, size_t n)
001110	{
001120	    const uint8_t *a = lwrb_get_linear_block_read_address(&rb);
001130	    size_t len = lwrb_get_linear_block_read_length(&rb);
001140	    if (len > n) len = n;
001150	    for (size_t i = 0; i < len; i++) dst[i] = a[i];
001160	    return lwrb_skip(&rb, len);
001170	}
001180	#endif
001190	
002130	#if defined(PROBE_WRAP) && (defined(LIB_LWRB_BLOCK) || defined(LIB_LWRB_ZC))
002140	        /* w_ptr is producer-owned: a relaxed read of it is not a race */
002150	        size_t wp = atomic_load_explicit(&rb.w_ptr, memory_order_relaxed);
002160	#endif
002200	#if defined(PROBE_WRAP) && defined(LIB_LWRB_BLOCK)
002210	        assert(!(wp + w > CAP));        /* reachable: one lwrb_write split at the wrap */
002220	#elif defined(PROBE_WRAP) && defined(LIB_LWRB_ZC)
002230	        assert(!(w > 0 && w < want && wp + w == CAP)); /* reachable: linear block ended at the wrap */
002240	#endif
