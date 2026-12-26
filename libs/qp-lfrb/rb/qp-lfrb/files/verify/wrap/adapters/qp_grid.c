/* QuantumLeaps lock-free ring buffer for the wrap check, one variant of its
 * two typedefs: RingBufCtr (uint16_t as shipped; "the maximum size of
 * RingBufCtr would be uint8_t" on an 8-bit CPU, ring_buf.h:41-55) and
 * RingBufElement ("can be an integer type (uint16_t, uint32_t, uint64_t), a
 * pointer type, or even a struct type", ring_buf.h:57-66). run.sh writes the
 * variant's ring_buf.h (the two typedef lines edited, as a user does) and a
 * copy of ring_buf.c and ring_buf_block.c into one directory per variant; this
 * file renames the public functions with QP_PFX and includes those two, so the
 * variants link into one program. A buffer of sto_len elements holds
 * sto_len - 1 (README.md:76, :80). push_n/pop_n are the library's block calls,
 * whose length is a RingBufCtr and counts elements, "not bytes" (ring_buf.h:90,
 * :114): a count beyond the type's largest value is given as that value, which
 * no buffer of the type can hold, and elements wider than a byte are made from
 * and turned back into the check's bytes in an array beside the buffer. Before
 * each block call one of length 0 is made with the same pointer: it must move
 * nothing. A NULL pointer is not tried: the library says nothing of it.
 * RingBuf_num_free is the room. Set by the build: QP_PFX, QP_NAME (the
 * variant), QP_SIZES (a list of QP_ROW(id, sto_len)). */
#include <stdint.h>
#define QC2(a, b) a##b
#define QC(a, b) QC2(a, b)
#define QN(n) QC(QP_PFX, n)
#define RingBuf_ctor QN(ctor)
#define RingBuf_num_free QN(num_free)
#define RingBuf_put QN(put)
#define RingBuf_get QN(get)
#define RingBuf_process_all QN(process_all)
#define RingBuf_put_block QN(put_block)
#define RingBuf_get_block QN(get_block)
#include "ring_buf.c"
#include "ring_buf_block.c"
#include "wrap.h"

#define EL_MAKE(b) ((RingBufElement)(sizeof(RingBufElement) == 1 ? (b) : 0x01010101u * (uint8_t)(b)))
#define EL_WIDE (sizeof(RingBufElement) > 1)
#define LEN(n) ((RingBufCtr)((n) > (RingBufCtr)-1 ? (RingBufCtr)-1 : (n)))

#define QP_ROW(ID, N)                                                                                        \
    static RingBuf rb##ID;                                                                                   \
    static RingBufElement sto##ID[N];                                                                        \
    static void rs##ID(void) { RingBuf_ctor(&rb##ID, sto##ID, (RingBufCtr)(N)); }                            \
    static uint32_t pu##ID(uintptr_t v, uintptr_t u) { (void)u; return RingBuf_put(&rb##ID, EL_MAKE(v)); }   \
    static uint32_t po##ID(uintptr_t p, uintptr_t u)                                                         \
    {                                                                                                        \
        (void)u;                                                                                             \
        RingBufElement e;                                                                                    \
        if (!RingBuf_get(&rb##ID, &e)) return 0;                                                             \
        *(uint8_t *)p = (uint8_t)e;                                                                          \
        if (e != EL_MAKE((uint8_t)e)) wrap_torn = wrap_torn + 1;                                             \
        return 1;                                                                                            \
    }                                                                                                        \
    static RingBufElement el##ID[EL_WIDE ? (N) : 1];   /* one block of wider elements: no call moves more */     \
    static uint32_t pn##ID(uintptr_t p, uintptr_t n)                                                         \
    {                                                                                                        \
        const RingBufElement *src = (const RingBufElement *)p;                                               \
        if (EL_WIDE) {                                                                                       \
            if (n > (N)) n = (N);                                                                            \
            for (uintptr_t i = 0; i < n; i++) el##ID[i] = EL_MAKE(((const uint8_t *)p)[i]);                  \
            src = el##ID;                                                                                    \
        }                                                                                                    \
        if (RingBuf_put_block(&rb##ID, src, 0)) wrap_torn = wrap_torn + 1;                                   \
        return RingBuf_put_block(&rb##ID, src, LEN(n));                                                      \
    }                                                                                                        \
    static uint32_t on##ID(uintptr_t p, uintptr_t n)                                                         \
    {                                                                                                        \
        RingBufElement *dst = EL_WIDE ? el##ID : (RingBufElement *)p;                                        \
        if (EL_WIDE && n > (N)) n = (N);                                                                     \
        if (RingBuf_get_block(&rb##ID, dst, 0)) wrap_torn = wrap_torn + 1;                                   \
        RingBufCtr k = RingBuf_get_block(&rb##ID, dst, LEN(n));                                              \
        if (EL_WIDE)                                                                                         \
            for (RingBufCtr i = 0; i < k; i++) {                                                             \
                ((uint8_t *)p)[i] = (uint8_t)el##ID[i];                                                      \
                if (el##ID[i] != EL_MAKE((uint8_t)el##ID[i])) wrap_torn = wrap_torn + 1;                     \
            }                                                                                                \
        return k;                                                                                            \
    }                                                                                                        \
    static uint32_t rm##ID(uintptr_t a, uintptr_t b) { (void)a; (void)b; return RingBuf_num_free(&rb##ID); } \
    static const rb_adapter a##ID = { rs##ID, pu##ID, po##ID, pn##ID, on##ID, 0, 0, 0, 0, 0, 0 };            \
    static const wrap_extra x##ID = { 0, 0, 0, 0, 0, rm##ID, 0, 0 };

QP_SIZES

#undef QP_ROW
#define QP_ROW(ID, N) { "QP LFRB " QP_NAME ", sto_len " #N, &a##ID, (N) - 1, 'p', 0, 1, 1, &x##ID, 0 },
const wrap_target QN(grid)[] = { QP_SIZES };
const int QN(grid_n) = sizeof(QN(grid)) / sizeof(wrap_target);
