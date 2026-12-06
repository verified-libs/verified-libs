/* Controls for the wrap check: small byte FIFOs with one planted defect each.
 * Each must be caught (wrap_target.expect = 0). Their sizes are their own,
 * independent of RB_SLOTS.
 *   wrap_mod:  free-running 32-bit counters reduced with % by a storage of 100
 *              (not a power of two): correct until the counter wraps at 2^32.
 *   cross_end: a block write that continues at slot 1 instead of slot 0 where
 *              it crosses the end of the storage.
 *   one_free:  reports full one element early (at capacity - 1).
 *   mod_S:     wrap_mod's defect with a storage of S. At the wrap of the 32-bit
 *              counters the slot jumps back by g = 2^32 mod S, onto the slot of
 *              the element written g before: that element is lost only if it
 *              is still unread, so only a crossing with at least g unread
 *              elements before the write shows it. S = 255 (g = 1): every level
 *              but empty; S = 6 (g = 4): levels C-1 and full; S = 641 (g = 640):
 *              level full only. With the levels in rising fill, each is caught
 *              first at its own level, and wrap_mod (S = 100, g = 96) at C-1.
 *   ow_twice:  capacity 15, indices in [0, 30) (two laps of the storage, so full and
 *              empty differ without a reserved slot); the read corrects one overflow, as
 *              documented for such buffers, but an overwrite always advances the write
 *              index: after 15 overwrites past full the write index is a whole index
 *              space ahead and the buffer reads as empty. Caught only in the overwrite
 *              phase, and only from the 15th overwrite past full on.
 *   vary_ref:  a FIFO whose capacity depends on the position (15 to 20, as a library of
 *              blocks whose room depends on where the reader is): checked as a range
 *              (cap 15, cap_hi 20), it must pass.
 *   vary_lose: vary_ref, but a push it takes beyond 15 overwrites the element before it
 *              and reports success: an element is lost. Caught wherever the fill goes past 15. */
#include <stdint.h>
#include <string.h>
#include "wrap.h"

#define BENCH_LOOP(prefix)                                                             \
    static uint32_t prefix##_push_n(uintptr_t p, uintptr_t n)                          \
    { const uint8_t *s = (const uint8_t *)p; uint32_t i = 0;                           \
      while (i < n && prefix##_push(s[i], 0)) i++; return i; }                         \
    static uint32_t prefix##_pop_n(uintptr_t p, uintptr_t n)                           \
    { uint8_t *d = (uint8_t *)p; uint32_t i = 0;                                       \
      while (i < n && prefix##_pop((uintptr_t)&d[i], 0)) i++; return i; }

/* wrap_mod */
#define WM_S 100u
static uint8_t wm_buf[WM_S];
static uint32_t wm_w, wm_r;
static void wm_reset(void) { wm_w = wm_r = 0; }
static uint32_t wm_push(uintptr_t v, uintptr_t u) { (void)u; if (wm_w - wm_r == WM_S) return 0; wm_buf[wm_w % WM_S] = (uint8_t)v; wm_w++; return 1; }
static uint32_t wm_pop(uintptr_t p, uintptr_t u) { (void)u; if (wm_w == wm_r) return 0; *(uint8_t *)p = wm_buf[wm_r % WM_S]; wm_r++; return 1; }
BENCH_LOOP(wm)
const rb_adapter wrap_mut_wrap_mod = { wm_reset, wm_push, wm_pop, wm_push_n, wm_pop_n, 0, 0, 0, 0, 0, 0 };

/* cross_end: indices reduced modulo a storage of 16, one slot reserved (capacity 15) */
#define CE_S 16u
static uint8_t ce_buf[CE_S];
static uint32_t ce_h, ce_t;   /* write and read slot */
static uint32_t ce_fill(void) { return (ce_h + CE_S - ce_t) % CE_S; }
static void ce_reset(void) { ce_h = ce_t = 0; }
static uint32_t ce_push(uintptr_t v, uintptr_t u) { (void)u; if (ce_fill() == CE_S - 1) return 0; ce_buf[ce_h] = (uint8_t)v; ce_h = (ce_h + 1) % CE_S; return 1; }
static uint32_t ce_pop(uintptr_t p, uintptr_t u) { (void)u; if (ce_h == ce_t) return 0; *(uint8_t *)p = ce_buf[ce_t]; ce_t = (ce_t + 1) % CE_S; return 1; }
static uint32_t ce_push_n(uintptr_t p, uintptr_t n)
{
    uint32_t room = CE_S - 1 - ce_fill();
    uint32_t k = n < room ? (uint32_t)n : room;
    uint32_t first = k < CE_S - ce_h ? k : CE_S - ce_h;
    memcpy(&ce_buf[ce_h], (const uint8_t *)p, first);
    memcpy(&ce_buf[1], (const uint8_t *)p + first, k - first);   /* the planted defect: slot 1, not slot 0 */
    ce_h = (ce_h + k) % CE_S;
    return k;
}
static uint32_t ce_pop_n(uintptr_t p, uintptr_t n)
{
    uint8_t *d = (uint8_t *)p; uint32_t i = 0;
    while (i < n && ce_pop((uintptr_t)&d[i], 0)) i++;
    return i;
}
const rb_adapter wrap_mut_cross_end = { ce_reset, ce_push, ce_pop, ce_push_n, ce_pop_n, 0, 0, 0, 0, 0, 0 };

/* one_free: as cross_end without its defect, but full at 14 of 15 */
static uint32_t of_push(uintptr_t v, uintptr_t u) { (void)u; if (ce_fill() >= CE_S - 2) return 0; ce_buf[ce_h] = (uint8_t)v; ce_h = (ce_h + 1) % CE_S; return 1; }
#define of_pop ce_pop
BENCH_LOOP(of)
const rb_adapter wrap_mut_one_free = { ce_reset, of_push, ce_pop, of_push_n, of_pop_n, 0, 0, 0, 0, 0, 0 };

/* the same FIFO without a defect: a control that must pass (the harness itself) */
static uint32_t ok_push_n(uintptr_t p, uintptr_t n)
{
    const uint8_t *s = (const uint8_t *)p; uint32_t i = 0;
    while (i < n && ce_push(s[i], 0)) i++;
    return i;
}
const rb_adapter wrap_ref_mod16 = { ce_reset, ce_push, ce_pop, ok_push_n, ce_pop_n, 0, 0, 0, 0, 0, 0 };

/* mod_S: the wrap_mod defect at three storage sizes (see the top) */
#define MOD_S(S)                                                                                 \
    static uint8_t m##S##_buf[S];                                                                 \
    static uint32_t m##S##_w, m##S##_r;                                                           \
    static void m##S##_reset(void) { m##S##_w = m##S##_r = 0; }                                   \
    static uint32_t m##S##_push(uintptr_t v, uintptr_t u)                                         \
    { (void)u; if (m##S##_w - m##S##_r == S) return 0; m##S##_buf[m##S##_w % S] = (uint8_t)v;     \
      m##S##_w++; return 1; }                                                                     \
    static uint32_t m##S##_pop(uintptr_t p, uintptr_t u)                                          \
    { (void)u; if (m##S##_w == m##S##_r) return 0; *(uint8_t *)p = m##S##_buf[m##S##_r % S];      \
      m##S##_r++; return 1; }                                                                     \
    BENCH_LOOP(m##S)                                                                              \
    const rb_adapter wrap_mut_mod##S = { m##S##_reset, m##S##_push, m##S##_pop, m##S##_push_n,    \
                                         m##S##_pop_n, 0, 0, 0, 0, 0, 0 };
MOD_S(6)
MOD_S(255)
MOD_S(641)

/* ow_twice */
#define OW_C 15u
static uint8_t ow_buf[OW_C];
static uint32_t ow_w, ow_r;   /* in [0, 2C) */
static uint32_t ow_diff(void) { return (ow_w + 2 * OW_C - ow_r) % (2 * OW_C); }
static void ow_reset(void) { ow_w = ow_r = 0; }
static uint32_t ow_push(uintptr_t v, uintptr_t u) { (void)u; if (ow_diff() >= OW_C) return 0; ow_buf[ow_w % OW_C] = (uint8_t)v; ow_w = (ow_w + 1) % (2 * OW_C); return 1; }
static uint32_t ow_pop(uintptr_t p, uintptr_t u)
{
    (void)u;
    if (ow_diff() > OW_C) ow_r = (ow_w + 2 * OW_C - OW_C) % (2 * OW_C);   /* one overflow corrected */
    if (ow_diff() == 0) return 0;
    *(uint8_t *)p = ow_buf[ow_r % OW_C];
    ow_r = (ow_r + 1) % (2 * OW_C);
    return 1;
}
static uint32_t ow_over(uintptr_t v, uintptr_t u) { (void)u; ow_buf[ow_w % OW_C] = (uint8_t)v; ow_w = (ow_w + 1) % (2 * OW_C); return 1; }
static uint32_t ow_size(uintptr_t a, uintptr_t b) { (void)a; (void)b; uint32_t d = ow_diff(); return d < OW_C ? d : OW_C; }
BENCH_LOOP(ow)
const rb_adapter wrap_mut_ow_twice = { ow_reset, ow_push, ow_pop, ow_push_n, ow_pop_n, 0, 0, 0, 0, 0, 0 };
const wrap_extra wrap_mut_ow_twice_x = { 0, 0, 0, ow_over, ow_size, 0, 0, 0, 0 };

/* sanitizer control (built with ASan only): a FIFO of capacity 15 on heap storage of exactly 16 bytes that also
   writes one byte past that storage at every push. Its FIFO answers are right; the write is out of bounds, which
   AddressSanitizer must report (the run ends with ASAN_OPTIONS exitcode 86). */
#if defined(__SANITIZE_ADDRESS__)
#include <stdlib.h>
static uint8_t *ob_buf;
static uint32_t ob_w, ob_r;
static void ob_reset(void) { if (!ob_buf) ob_buf = (uint8_t *)malloc(16); ob_w = ob_r = 0; }
static uint32_t ob_push(uintptr_t v, uintptr_t u)
{
    (void)u;
    if (ob_w - ob_r >= 15u) return 0;
    ob_buf[ob_w % 16u] = (uint8_t)v;
    ((volatile uint8_t *)ob_buf)[16] = (uint8_t)v;   /* the planted defect: one past the storage */
    ob_w++;
    return 1;
}
static uint32_t ob_pop(uintptr_t p, uintptr_t u) { (void)u; if (ob_w == ob_r) return 0; *(uint8_t *)p = ob_buf[ob_r % 16u]; ob_r++; return 1; }
BENCH_LOOP(ob)
const rb_adapter wrap_mut_oob = { ob_reset, ob_push, ob_pop, ob_push_n, ob_pop_n, 0, 0, 0, 0, 0, 0 };
#endif

/* vary_ref and vary_lose: storage 32, capacity 15 + (the write count / 7) % 6 */
#define VR_S 32u
static uint8_t vr_buf[VR_S];
static uint32_t vr_w, vr_r;
static uint32_t vr_cap(void) { return 15u + (vr_w / 7u) % 6u; }
static void vr_reset(void) { vr_w = vr_r = 0; }
static uint32_t vr_push(uintptr_t v, uintptr_t u) { (void)u; if (vr_w - vr_r >= vr_cap()) return 0; vr_buf[vr_w % VR_S] = (uint8_t)v; vr_w++; return 1; }
static uint32_t vr_pop(uintptr_t p, uintptr_t u) { (void)u; if (vr_w == vr_r) return 0; *(uint8_t *)p = vr_buf[vr_r % VR_S]; vr_r++; return 1; }
BENCH_LOOP(vr)
const rb_adapter wrap_ref_vary = { vr_reset, vr_push, vr_pop, vr_push_n, vr_pop_n, 0, 0, 0, 0, 0, 0 };
static uint32_t vl_push(uintptr_t v, uintptr_t u)
{
    (void)u;
    if (vr_w - vr_r >= vr_cap()) return 0;
    if (vr_w - vr_r >= 15u) { vr_buf[(vr_w - 1u) % VR_S] = (uint8_t)v; return 1; }   /* the planted defect */
    vr_buf[vr_w % VR_S] = (uint8_t)v; vr_w++; return 1;
}
#define vl_pop vr_pop
BENCH_LOOP(vl)
const rb_adapter wrap_mut_vary_lose = { vr_reset, vl_push, vr_pop, vl_push_n, vl_pop_n, 0, 0, 0, 0, 0, 0 };
