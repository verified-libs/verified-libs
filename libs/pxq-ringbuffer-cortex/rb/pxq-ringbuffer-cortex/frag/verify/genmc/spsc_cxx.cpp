001240	#elif defined(LIB_PXQ)
001250	/* pxq RingBuffer_PackedState: Size CAP, so CAP - 1 = 3 usable slots (as lwrb);
001260	 * topology and settings in pxq_genmc.h. constinit: CrossCore needs an object
001270	 * without start-up code, as the README asks. */
001280	#include "pxq_genmc.h"
001290	constinit static RingBuffer_PackedState<uint8_t, CAP, PxqTopo> q;
001300	static void q_init() {}
001310	static bool q_push(uint8_t v) { return q.push(v); }
001320	static bool q_pop(uint8_t *v) { return q.pop(*v); }
