001000	#elif defined(LIB_LOCKFREE)
001010	/* DNedic/lockfree 3.0.1, lockfree::spsc::RingBuf (as the benchmark adapter),
001020	 * with the settings its README gives for embedded systems. */
001030	#define LOCKFREE_CACHE_COHERENT false
001040	#define LOCKFREE_CACHELINE_LENGTH 64
001050	#include <new>
001060	/* Write/Read copy with memcpy and a run-time length, which GenMC cannot
001070	 * track: a byte loop with the same semantics (as for kostyk in spsc_c.c). */
001080	#include <cstring>
001090	static void *model_memcpy(void *dst, const void *src, size_t n)
001100	{
001110	    auto *d = static_cast<uint8_t *>(dst);
001120	    auto *s = static_cast<const uint8_t *>(src);
001130	    for (size_t i = 0; i < n; i++) d[i] = s[i];
001140	    return dst;
001150	}
001160	#define memcpy model_memcpy
001170	#include "lockfree/spsc/ring_buf.hpp"
001180	#undef memcpy
001190	static lockfree::spsc::RingBuf<uint8_t, CAP> *q;
001200	alignas(lockfree::spsc::RingBuf<uint8_t, CAP>) static unsigned char q_mem[sizeof(lockfree::spsc::RingBuf<uint8_t, CAP>)];
001210	static void q_init() { q = new (q_mem) lockfree::spsc::RingBuf<uint8_t, CAP>(); }
001220	static bool q_push(uint8_t v) { return q->Write(&v, 1); }
001230	static bool q_pop(uint8_t *v) { return q->Read(v, 1); }
001230-tools-01	#elif defined(LIB_LOCKFREE_BIP)
001230-tools-02	/* DNedic/lockfree 3.0.1, lockfree::spsc::BipartiteBuf (tools-v1.10, as the benchmark adapter): one element through
001230-tools-03	 * the library's regions, WriteAcquire(1) + WriteRelease(1), ReadAcquire() + ReadRelease(1); the README's settings for
001230-tools-04	 * embedded systems. */
001230-tools-05	#define LOCKFREE_CACHE_COHERENT false
001230-tools-06	#define LOCKFREE_CACHELINE_LENGTH 64
001230-tools-07	#include <new>
001230-tools-08	#include "lockfree/spsc/bipartite_buf.hpp"
001230-tools-09	using Q = lockfree::spsc::BipartiteBuf<uint8_t, CAP>;
001230-tools-10	alignas(Q) static unsigned char q_mem[sizeof(Q)];
001230-tools-11	static Q *q;
001230-tools-12	static void q_init() { q = new (q_mem) Q(); }
001230-tools-13	static bool q_push(uint8_t v) { uint8_t *p = q->WriteAcquire(1); if (!p) return false; *p = v; q->WriteRelease(1); return true; }
001230-tools-14	static bool q_pop(uint8_t *v) { auto r = q->ReadAcquire(); if (r.second == 0) return false; *v = r.first[0]; q->ReadRelease(1); return true; }
