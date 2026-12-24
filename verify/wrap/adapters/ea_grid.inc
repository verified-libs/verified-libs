/* EmbeddedArtistry embedded-resources, examples/c/circular_buffer, for the
 * wrap check: one of its three implementations (EA_SRC), its public names
 * renamed through EA_PFX so the three link together. What they permit
 * (circular_buffer.h:13-15): any size > 0, holding size elements, for
 * circular_buffer.c and circular_buffer_no_modulo.c (a full flag,
 * circular_buffer.c:15, :35); size > 1, holding size - 1, for the
 * threadsafe one (circular_buffer_no_modulo_threadsafe.c: capacity is
 * max - 1). Indices are size_t, reduced modulo max (circular_buffer.c:22) or
 * reset at max (circular_buffer_no_modulo.c:23-26): no free-running counter.
 * The calls: try_put (the push), put (overwrites the oldest when full,
 * circular_buffer.h:28-33), get, peek(n elements from the oldest,
 * circular_buffer.h:66-71; more than the size is refused, so the adapter asks
 * for at most the size), size, reset (the clear). No block call: the loops
 * stand in, as in the benchmark adapter. */
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#define CAT2(a, b) a##b
#define CAT(a, b) CAT2(a, b)
#define circular_buf_init CAT(EA_PFX, init)
#define circular_buf_free CAT(EA_PFX, free)
#define circular_buf_reset CAT(EA_PFX, reset)
#define circular_buf_put CAT(EA_PFX, put)
#define circular_buf_try_put CAT(EA_PFX, try_put)
#define circular_buf_get CAT(EA_PFX, get)
#define circular_buf_empty CAT(EA_PFX, empty)
#define circular_buf_full CAT(EA_PFX, full)
#define circular_buf_capacity CAT(EA_PFX, capacity)
#define circular_buf_size CAT(EA_PFX, size)
#define circular_buf_peek CAT(EA_PFX, peek)
#include EA_SRC
#include "wrap.h"

#define EA_ROW(ID, SZ)                                                                                     \
    static cbuf_handle_t cb##ID;                                                                           \
    static uint8_t d##ID[SZ];                                                                              \
    static void rs##ID(void) { if (!cb##ID) cb##ID = circular_buf_init(d##ID, SZ); circular_buf_reset(cb##ID); } \
    static void cl##ID(void) { circular_buf_reset(cb##ID); }                                               \
    static uint32_t pu##ID(uintptr_t v, uintptr_t u) { (void)u; return circular_buf_try_put(cb##ID, (uint8_t)v) == 0; } \
    static uint32_t po##ID(uintptr_t p, uintptr_t u) { (void)u; return circular_buf_get(cb##ID, (uint8_t *)p) == 0; } \
    static uint32_t pn##ID(uintptr_t p, uintptr_t n) { uint32_t i = 0; while (i < n && pu##ID(((const uint8_t *)p)[i], 0)) i++; return i; } \
    static uint32_t on##ID(uintptr_t p, uintptr_t n) { uint32_t i = 0; while (i < n && po##ID(p + i, 0)) i++; return i; } \
    static uint32_t pk##ID(uintptr_t p, uintptr_t n)                                                       \
    {                                                                                                      \
        size_t s = circular_buf_size(cb##ID);                                                              \
        unsigned k = (unsigned)(n < s ? n : s);                                                            \
        return circular_buf_peek(cb##ID, (uint8_t *)p, k) == 0 ? k : 0;                                    \
    }                                                                                                      \
    static uint32_t ov##ID(uintptr_t v, uintptr_t u) { (void)u; circular_buf_put(cb##ID, (uint8_t)v); return 1; } \
    static uint32_t sz##ID(uintptr_t a, uintptr_t b) { (void)a; (void)b; return (uint32_t)circular_buf_size(cb##ID); } \
    static const rb_adapter a##ID = { rs##ID, pu##ID, po##ID, pn##ID, on##ID, 0, 0, 0, 0, 0, 0 };          \
    static const wrap_extra x##ID = { cl##ID, pk##ID, 0, ov##ID, sz##ID, 0, 0, 0 };

#define EA_T(ID, SZ) { "EmbeddedArtistry circular_buffer " EA_NAME ", size " #SZ, &a##ID, (SZ) - EA_LESS, 'p', 0, 1, 0, &x##ID, 0 }
