000370	#elif defined(LIB_QP)
000380	#include "ring_buf.h"
000390	#include "ring_buf.c"   /* GenMC checks one translation unit */
000400	static RingBuf q;
000410	static RingBufElement sto[CAP];
000420	static void q_init(void) { RingBuf_ctor(&q, sto, CAP); }
000430	static bool q_push(uint8_t v) { return RingBuf_put(&q, (RingBufElement)v); }
000440	static bool q_pop(uint8_t *v)
000450	{
000460	    RingBufElement e;
000470	    if (!RingBuf_get(&q, &e)) return false;
000480	    *v = (uint8_t)e;
000490	    return true;
000500	}
000510	
