/* diffstorm cb for the wrap check: one build per item type and C mode (DS_PFX,
 * CB_ITEM_TYPE, -std), its public names renamed through DS_PFX so the builds
 * link together. What it permits: CB_ITEM_TYPE (cb.h, "Configurable item
 * type", uint8_t by default), any bufferLength > 0 holding bufferLength - 1
 * (cb.c: free space (size - 1) - (in - out)), the overwrite mode
 * (cb_set_overwrite), C11 atomics or, without them, the detected atomic index
 * type (cb.h: CB_HAS_C11_ATOMICS; cb_atomicindex_detect.h). in and out are
 * reduced modulo size (cb.c: (current_in + 1) % size): no free-running
 * counter. The calls: insert, remove, insert_bulk/remove_bulk, peek(offset)
 * (here one item at each offset), dataSize, freeSpace, reset, insert and insert_bulk
 * with the overwrite mode on as the overwrite (single and block). */
#include <stddef.h>
#include <stdint.h>
#include <string.h>
#define CAT2(a, b) a##b
#define CAT(a, b) CAT2(a, b)
#define cb_clear_error CAT(DS_PFX, cb_clear_error)
#define cb_dataSize CAT(DS_PFX, cb_dataSize)
#define cb_dataSize_ex CAT(DS_PFX, cb_dataSize_ex)
#define cb_error_string CAT(DS_PFX, cb_error_string)
#define cb_freeSpace CAT(DS_PFX, cb_freeSpace)
#define cb_freeSpace_ex CAT(DS_PFX, cb_freeSpace_ex)
#define cb_get_last_error CAT(DS_PFX, cb_get_last_error)
#define cb_get_overwrite CAT(DS_PFX, cb_get_overwrite)
#define cb_get_overwrite_ex CAT(DS_PFX, cb_get_overwrite_ex)
#define cb_get_stats CAT(DS_PFX, cb_get_stats)
#define cb_init CAT(DS_PFX, cb_init)
#define cb_init_ex CAT(DS_PFX, cb_init_ex)
#define cb_insert CAT(DS_PFX, cb_insert)
#define cb_insert_bulk CAT(DS_PFX, cb_insert_bulk)
#define cb_insert_bulk_ex CAT(DS_PFX, cb_insert_bulk_ex)
#define cb_insert_ex CAT(DS_PFX, cb_insert_ex)
#define cb_insert_timeout CAT(DS_PFX, cb_insert_timeout)
#define cb_insert_timeout_ex CAT(DS_PFX, cb_insert_timeout_ex)
#define cb_peek CAT(DS_PFX, cb_peek)
#define cb_peek_ex CAT(DS_PFX, cb_peek_ex)
#define cb_remove CAT(DS_PFX, cb_remove)
#define cb_remove_bulk CAT(DS_PFX, cb_remove_bulk)
#define cb_remove_bulk_ex CAT(DS_PFX, cb_remove_bulk_ex)
#define cb_remove_ex CAT(DS_PFX, cb_remove_ex)
#define cb_remove_timeout CAT(DS_PFX, cb_remove_timeout)
#define cb_remove_timeout_ex CAT(DS_PFX, cb_remove_timeout_ex)
#define cb_reset CAT(DS_PFX, cb_reset)
#define cb_reset_stats CAT(DS_PFX, cb_reset_stats)
#define cb_sanity_check CAT(DS_PFX, cb_sanity_check)
#define cb_sanity_check_ex CAT(DS_PFX, cb_sanity_check_ex)
#define cb_set_overwrite CAT(DS_PFX, cb_set_overwrite)
#define cb_set_overwrite_ex CAT(DS_PFX, cb_set_overwrite_ex)
#include "cb.c"
#include "wrap.h"

/* every byte of an item carries the byte pushed */
static CbItem mk(uint8_t b) { CbItem e; memset(&e, b, sizeof e); return e; }
static int gt(CbItem e, uint8_t *b)
{
    const uint8_t *q = (const uint8_t *)&e;
    *b = q[0];
    for (size_t i = 1; i < sizeof e; i++) if (q[i] != q[0]) return 0;
    return 1;
}

#define DS_ROW(ID, SZ)                                                                                     \
    static cb r##ID;                                                                                       \
    static CbItem s##ID[SZ];                                                                               \
    static CbItem t##ID[SZ];                                                                               \
    static void rs##ID(void) { cb_init(&r##ID, s##ID, SZ); }                                               \
    static void cl##ID(void) { cb_reset(&r##ID); }                                                         \
    static uint32_t pu##ID(uintptr_t v, uintptr_t u) { (void)u; return cb_insert(&r##ID, mk((uint8_t)v)); } \
    static uint32_t po##ID(uintptr_t p, uintptr_t u)                                                       \
    {                                                                                                      \
        (void)u;                                                                                           \
        CbItem e;                                                                                          \
        if (!cb_remove(&r##ID, &e)) return 0;                                                              \
        if (!gt(e, (uint8_t *)p)) wrap_torn = wrap_torn + 1;                                               \
        return 1;                                                                                          \
    }                                                                                                      \
    static uint32_t pn##ID(uintptr_t p, uintptr_t n)                                                       \
    {                                                                                                      \
        size_t k = n < (SZ) ? n : (SZ); /* more than SZ never fits */                                      \
        for (size_t i = 0; i < k; i++) t##ID[i] = mk(((const uint8_t *)p)[i]);                             \
        return k ? (uint32_t)cb_insert_bulk(&r##ID, t##ID, (CbIndex)k) : 0;                                \
    }                                                                                                      \
    static uint32_t on##ID(uintptr_t p, uintptr_t n)                                                       \
    {                                                                                                      \
        size_t k = n < (SZ) ? n : (SZ);                                                                    \
        uint32_t got = k ? (uint32_t)cb_remove_bulk(&r##ID, t##ID, (CbIndex)k) : 0;                        \
        for (uint32_t i = 0; i < got; i++)                                                                 \
            if (!gt(t##ID[i], (uint8_t *)p + i)) wrap_torn = wrap_torn + 1;                                \
        return got;                                                                                        \
    }                                                                                                      \
    static uint32_t pk##ID(uintptr_t p, uintptr_t n)                                                       \
    {                                                                                                      \
        uint32_t i = 0;                                                                                    \
        CbItem e;                                                                                          \
        while (i < n && cb_peek(&r##ID, (CbIndex)i, &e)) {                                                 \
            if (!gt(e, (uint8_t *)p + i)) wrap_torn = wrap_torn + 1;                                       \
            i++;                                                                                           \
        }                                                                                                  \
        return i;                                                                                          \
    }                                                                                                      \
    static uint32_t ov##ID(uintptr_t v, uintptr_t u)                                                       \
    {                                                                                                      \
        (void)u;                                                                                           \
        cb_set_overwrite(&r##ID, true);                                                                    \
        bool ok = cb_insert(&r##ID, mk((uint8_t)v));                                                       \
        cb_set_overwrite(&r##ID, false);                                                                   \
        return ok;                                                                                         \
    }                                                                                                      \
    static uint32_t on_ov##ID(uintptr_t p, uintptr_t n)                                                    \
    {                                                                                                      \
        uint32_t done = 0;                                                                                 \
        cb_set_overwrite(&r##ID, true);                                                                    \
        while (done < n) { /* in pieces of at most SZ items (the staging array) */                         \
            size_t k = n - done < (SZ) ? n - done : (SZ);                                                  \
            for (size_t i = 0; i < k; i++) t##ID[i] = mk(((const uint8_t *)p)[done + i]);                  \
            CbIndex got = cb_insert_bulk(&r##ID, t##ID, (CbIndex)k);                                       \
            done += (uint32_t)got;                                                                         \
            if (got != k) break;                                                                           \
        }                                                                                                  \
        cb_set_overwrite(&r##ID, false);                                                                   \
        return done;                                                                                       \
    }                                                                                                      \
    static uint32_t sz##ID(uintptr_t a, uintptr_t b) { (void)a; (void)b; return (uint32_t)cb_dataSize(&r##ID); } \
    static uint32_t rm##ID(uintptr_t a, uintptr_t b) { (void)a; (void)b; return (uint32_t)cb_freeSpace(&r##ID); } \
    static const rb_adapter a##ID = { rs##ID, pu##ID, po##ID, pn##ID, on##ID, 0, 0, 0, 0, 0, 0 };          \
    static const wrap_extra x##ID = { cl##ID, pk##ID, 0, ov##ID, sz##ID, rm##ID, 0, 0, on_ov##ID };

#define STR2(x) #x
#define STR(x) STR2(x)
#define DS_T(ID, SZ) { "diffstorm cb, CB_ITEM_TYPE " STR(CB_ITEM_TYPE) DS_MODE ", size " #SZ, &a##ID, (SZ) - 1, 'p', 0, 1, 0, &x##ID, 0 }
