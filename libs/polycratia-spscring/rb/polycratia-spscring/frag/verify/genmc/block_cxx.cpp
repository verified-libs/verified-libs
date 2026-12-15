000750	#elif defined(LIB_POLYCRATIA_N)
000760	#include <new>
000770	#include "spscring/spscring.hpp"
000780	using R = spscring::ring<uint8_t, CAP>;
000790	alignas(R) static unsigned char q_mem[sizeof(R)];
000800	static R *q;
000810	static void q_init() { q = new (q_mem) R(); }
000820	static size_t q_write(const uint8_t *src, size_t n) { return q->try_push_n(src, n); }
000830	static size_t q_read(uint8_t *dst, size_t n) { return q->try_pop_n(dst, n); }
000840	
