000570	#elif defined(LIB_ETL_MPMC)
000580	#include <type_traits>
000590	#include <new>
000600	#include "etl/queue_mpmc_mutex.h"
000610	#if !ETL_HAS_MUTEX
000620	#error "ETL selected no mutex implementation"
000630	#endif
000640	/* Placement new: a static object with a destructor needs __dso_handle,
000650	 * which GenMC does not provide (as in spsc_cxx.cpp). */
000660	using Q = etl::queue_mpmc_mutex<uint8_t, CAP>;
000670	alignas(Q) static unsigned char q_mem[sizeof(Q)];
000680	static Q *q;
000690	static void q_init() { q = new (q_mem) Q(); }
000700	static bool q_push_lib(uint8_t v) { return q->push(v); }
000710	static bool q_pop_lib(uint8_t *v) { return q->pop(*v); }
