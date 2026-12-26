001540-qp-lfrb-01	#elif defined(LIB_QP_BLOCK) || defined(LIB_QP_PUT_BLOCK) || defined(LIB_QP_GET_BLOCK)
001540-qp-lfrb-02	/* QuantumLeaps LFRB's block calls (v4.1.0, ring_buf_block.c), on both sides, or on one with the single call on the
001540-qp-lfrb-03	 * other. A buffer of CAP elements holds CAP - 1. */
001540-qp-lfrb-04	#define memcpy model_memcpy
001540-qp-lfrb-05	#include "ring_buf.h"
001540-qp-lfrb-06	#include "ring_buf.c"         /* GenMC checks one translation unit */
001540-qp-lfrb-07	#include "ring_buf_block.c"
001540-qp-lfrb-08	#undef memcpy
001540-qp-lfrb-09	static RingBuf q;
001540-qp-lfrb-10	static RingBufElement sto[CAP];
001540-qp-lfrb-11	static void q_init(void) { RingBuf_ctor(&q, sto, CAP); }
001540-qp-lfrb-12	static size_t q_write(const uint8_t *src, size_t n)
001540-qp-lfrb-13	{
001540-qp-lfrb-14	#if defined(LIB_QP_GET_BLOCK)
001540-qp-lfrb-15	    (void)n;
001540-qp-lfrb-16	    return RingBuf_put(&q, src[0]) ? 1 : 0;
001540-qp-lfrb-17	#else
001540-qp-lfrb-18	#if defined(PROBE_WRAP)
001540-qp-lfrb-19	    /* head is the producer's own: a relaxed read of it is not a race */
001540-qp-lfrb-20	    size_t head = atomic_load_explicit(&q.head, memory_order_relaxed);
001540-qp-lfrb-21	#endif
001540-qp-lfrb-22	    size_t w = RingBuf_put_block(&q, src, (RingBufCtr)n);
001540-qp-lfrb-23	#if defined(PROBE_WRAP)
001540-qp-lfrb-24	    assert(!(head + w > CAP));   /* reachable: one block split at the wrap */
001540-qp-lfrb-25	#endif
001540-qp-lfrb-26	    return w;
001540-qp-lfrb-27	#endif
001540-qp-lfrb-28	}
001540-qp-lfrb-29	static size_t q_read(uint8_t *dst, size_t n)
001540-qp-lfrb-30	{
001540-qp-lfrb-31	#if defined(LIB_QP_PUT_BLOCK)
001540-qp-lfrb-32	    (void)n;
001540-qp-lfrb-33	    return RingBuf_get(&q, dst) ? 1 : 0;
001540-qp-lfrb-34	#else
001540-qp-lfrb-35	    return RingBuf_get_block(&q, dst, (RingBufCtr)n);
001540-qp-lfrb-36	#endif
001540-qp-lfrb-37	}
001540-qp-lfrb-38	
