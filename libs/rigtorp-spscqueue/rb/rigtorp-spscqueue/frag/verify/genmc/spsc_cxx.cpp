000380	#elif defined(LIB_RIGTORP)
000390	#include <new>
000400	#include "rigtorp/SPSCQueue.h"
000410	/* The queue object is over-aligned (alignas cache line); plain "new" would
000420	 * call the aligned operator new, which GenMC does not provide. Placement new
000430	 * into aligned static storage instead, as in the firmware adapter. The
000440	 * queue's slot array is still allocated by the library itself. */
000450	using Q = rigtorp::SPSCQueue<uint8_t>;
000460	alignas(Q) static unsigned char q_mem[sizeof(Q)];
000470	static Q *q;
000480	static void q_init() { q = new (q_mem) Q(CAP); }
000490	static bool q_push(uint8_t v) { return q->try_push(v); }
000500	static bool q_pop(uint8_t *v)
000510	{
000520	    uint8_t *f = q->front();
000530	    if (!f) return false;
000540	    *v = *f;
000550	    q->pop();
000560	    return true;
000570	}
000580	
