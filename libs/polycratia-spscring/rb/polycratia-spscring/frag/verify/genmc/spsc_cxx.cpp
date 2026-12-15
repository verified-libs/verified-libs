000740	#elif defined(LIB_POLYCRATIA)
000750	#include <new>
000760	#include "spscring/spscring.hpp"
000770	/* Placement new into static storage: a static object with a destructor
000780	 * would need __cxa_atexit/__dso_handle, which GenMC does not provide (same
000790	 * as in the firmware adapter). */
000800	using R = spscring::ring<uint8_t, CAP>;
000810	alignas(R) static unsigned char q_mem[sizeof(R)];
000820	static R *q;
000830	static void q_init() { q = new (q_mem) R(); }
000840	static bool q_push(uint8_t v) { return q->try_push(v); }
000850	static bool q_pop(uint8_t *v)
000860	{
000870	    auto r = q->try_pop();
000880	    if (!r) return false;
000890	    *v = *r;
000900	    return true;
000910	}
000920	
