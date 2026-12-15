001070	#elif defined(LIB_LOCKFREE_BULK)
001080	/* DNedic/lockfree 3.0.1 spsc::RingBuf bulk Write/Read (all or nothing), as
001090	 * the benchmark adapter uses it: ask GetFree/GetAvailable, move what fits. */
001100	#include <new>
001110	#include <cstring>
001120	static void *model_memcpy(void *dst, const void *src, size_t n)
001130	{
001140	    auto *d = static_cast<uint8_t *>(dst);
001150	    auto *s = static_cast<const uint8_t *>(src);
001160	    for (size_t i = 0; i < n; i++) d[i] = s[i];
001170	    return dst;
001180	}
001190	#define LOCKFREE_CACHE_COHERENT false
001200	#define LOCKFREE_CACHELINE_LENGTH 64
001210	#define memcpy model_memcpy
001220	#include "lockfree/spsc/ring_buf.hpp"
001230	#undef memcpy
001240	using LQ = lockfree::spsc::RingBuf<uint8_t, CAP>;
001250	alignas(LQ) static unsigned char q_mem[sizeof(LQ)];
001260	static LQ *q;
001270	static void q_init() { q = new (q_mem) LQ(); }
001280	static size_t q_write(const uint8_t *src, size_t n)
001290	{
001300	    size_t k = q->GetFree();
001310	    if (k > n) k = n;
001320	    return (k && q->Write(src, k)) ? k : 0;
001330	}
001340	static size_t q_read(uint8_t *dst, size_t n)
001350	{
001360	    size_t k = q->GetAvailable();
001370	    if (k > n) k = n;
001380	    return (k && q->Read(dst, k)) ? k : 0;
001390	}
