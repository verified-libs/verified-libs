000720	#elif defined(LIB_LOCKFREE_MPMC)
000730	/* DNedic/lockfree 3.0.2 lockfree::mpmc::Queue (lock-free, CAS), with the
000740	 * settings its README gives for embedded systems. */
000750	#include <new>
000760	#define LOCKFREE_CACHE_COHERENT false
000770	#define LOCKFREE_CACHELINE_LENGTH 64
000780	#include "lockfree/mpmc/queue.hpp"
000790	using Q = lockfree::mpmc::Queue<uint8_t, CAP>;
000800	alignas(Q) static unsigned char q_mem[sizeof(Q)];
000810	static Q *q;
000820-lockfree-dnedic-01	/* LFM_START n: n values go through the queue first, so that the run crosses the end of the ring.
000820-lockfree-dnedic-02	 * LFM_FILL n: n values 0 are inside before the threads start (the full queue is near); a pop goes past them.
000820-lockfree-dnedic-03	 * LFM_PREPUSH: every value is inside before the consumers start, the producers' own pushes do nothing: no pop
000820-lockfree-dnedic-04	 * may find the queue empty (with -DPROBE_EMPTY). */
000820-lockfree-dnedic-05	#ifndef LFM_START
000820-lockfree-dnedic-06	#define LFM_START 0
000820-lockfree-dnedic-07	#endif
000820-lockfree-dnedic-08	#ifndef LFM_FILL
000820-lockfree-dnedic-09	#define LFM_FILL 0
000820-lockfree-dnedic-10	#endif
000820-lockfree-dnedic-11	static void q_init()
000820-lockfree-dnedic-12	{
000820-lockfree-dnedic-13	    q = new (q_mem) Q();
000820-lockfree-dnedic-14	    for (int i = 0; i < LFM_START; i++) { uint8_t v = 0; bool a = q->Push(1), b = q->Pop(v); assert(a && b && v == 1); }
000820-lockfree-dnedic-15	    for (int i = 0; i < LFM_FILL; i++) { bool a = q->Push(0); assert(a); }
000820-lockfree-dnedic-16	#ifdef LFM_PREPUSH
000820-lockfree-dnedic-17	    for (int p = 0; p < NP; p++)
000820-lockfree-dnedic-18	        for (int i = 1; i <= K; i++) { bool a = q->Push((uint8_t)(p * 16 + i)); assert(a); }
000820-lockfree-dnedic-19	#endif
000820-lockfree-dnedic-20	}
000820-lockfree-dnedic-21	#ifdef LFM_PREPUSH
000820-lockfree-dnedic-22	static bool q_push_lib(uint8_t) { return true; }
000820-lockfree-dnedic-23	#else
000820-lockfree-dnedic-24	static bool q_push_lib(uint8_t v) { return q->Push(v); }
000820-lockfree-dnedic-25	#endif
000820-lockfree-dnedic-26	static bool q_pop_lib(uint8_t *v)
000820-lockfree-dnedic-27	{
000820-lockfree-dnedic-28	    bool ok;
000820-lockfree-dnedic-29	    do ok = q->Pop(*v); while (ok && *v == 0);
000820-lockfree-dnedic-30	    return ok;
000820-lockfree-dnedic-31	}
