000720	#elif defined(LIB_LOCKFREE_MPMC)
000730	/* DNedic/lockfree 3.0.1 lockfree::mpmc::Queue (lock-free, CAS), with the
000740	 * settings its README gives for embedded systems. */
000750	#include <new>
000760	#define LOCKFREE_CACHE_COHERENT false
000770	#define LOCKFREE_CACHELINE_LENGTH 64
000780	#include "lockfree/mpmc/queue.hpp"
000790	using Q = lockfree::mpmc::Queue<uint8_t, CAP>;
000800	alignas(Q) static unsigned char q_mem[sizeof(Q)];
000810	static Q *q;
000820	static void q_init() { q = new (q_mem) Q(); }
000830	static bool q_push_lib(uint8_t v) { return q->Push(v); }
000840	static bool q_pop_lib(uint8_t *v) { return q->Pop(*v); }
