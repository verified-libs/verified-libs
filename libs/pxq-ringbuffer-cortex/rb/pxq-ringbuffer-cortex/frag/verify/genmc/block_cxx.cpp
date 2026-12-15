001400	#elif defined(LIB_PXQ_N) || defined(LIB_PXQ_ZC) || defined(LIB_PXQ_PEEK)
001410	/* pxq RingBuffer_PackedState, Size CAP (CAP - 1 = 3 usable slots) */
001420	#include "pxq_genmc.h"
001430	constinit static RingBuffer_PackedState<uint8_t, CAP, PxqTopo> q;
001440	static void q_init() {}
001450	#if defined(LIB_PXQ_N)
001460	static size_t q_write(const uint8_t *src, size_t n) { return q.push_n(src, n); }
001470	static size_t q_read(uint8_t *dst, size_t n) { return q.pop_n(dst, n); }
001480	#elif defined(LIB_PXQ_ZC)
001490	static size_t q_write(const uint8_t *src, size_t n)
001500	{
001510	    auto a = q.get_contiguous_push_area(n);
001520	    for (size_t i = 0; i < a.count; i++) a.ptr[i] = src[i];
001530	    if (a.count) q.commit_push(a.count);
001540	    return a.count;
001550	}
001560	static size_t q_read(uint8_t *dst, size_t n)
001570	{
001580	    auto a = q.get_contiguous_pop_area(n);
001590	    for (size_t i = 0; i < a.count; i++) dst[i] = a.ptr[i];
001600	    if (a.count) q.commit_pop(a.count);
001610	    return a.count;
001620	}
001630	#else
001640	static size_t q_write(const uint8_t *src, size_t) { return q.push(src[0]) ? 1 : 0; }
001650	static size_t q_read(uint8_t *dst, size_t)
001660	{
001670	    if (!q.peek(dst[0])) return 0;
001680	    q.skip(1);
001690	    return 1;
001700	}
001710	#endif
