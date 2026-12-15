000850	#elif defined(LIB_PXQ_MP)
000860	#include "pxq_genmc.h"
000870	constinit static RingBuffer_PackedState<uint8_t, CAP, PxqTopo> q_obj;
000880	static void q_init() {}
000890	#if defined(PXQ_RESERVE)
000900	#ifdef PROBE_TWO_OPEN
000910	static int open_res;   /* reservations open now (test only) */
000920	#endif
000930	static bool q_push_lib(uint8_t v)
000940	{
000950	    auto r = q_obj.reserve(1);
000960	    if (!r.count) return false;
000970	#ifdef PROBE_TWO_OPEN
000980	    assert(__atomic_add_fetch(&open_res, 1, __ATOMIC_RELAXED) < 2);   /* fails if reached */
000990	#endif
001000	    r.ptr[0] = v;          /* filled outside the lock, as the README shows */
001010	#ifdef PROBE_TWO_OPEN
001020	    __atomic_sub_fetch(&open_res, 1, __ATOMIC_RELAXED);
001030	#endif
001040	    q_obj.commit(r);
001050	    return true;
001060	}
001070	#else
001080	static bool q_push_lib(uint8_t v) { return q_obj.push(v); }
001090	#endif
001100	static bool q_pop_lib(uint8_t *v) { return q_obj.pop(*v); }
