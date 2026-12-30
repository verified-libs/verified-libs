/* aajll/pool-allocator (include/pool.h, include/pool_conf.h, include/pool_platform.h, src/pool.c), pinned in
 * libs.lock at v2.2.0 (54d9610). The body of its five configurations: each adapter_aajll_*.c sets the library's own
 * compile-time options and this file's AAJ_* macros, then includes this file, which compiles the library into that
 * configuration's object, unchanged:
 *   - the layout: POOL_ITEM_SIZE and POOL_MAX_SLOTS, the pools kind's 32 blocks of 32 bytes ("they must be passed
 *     as -D flags with the same value to the library and every caller", include/pool_conf.h:11-13: here they are set
 *     in the one file that compiles both);
 *   - the code path: POOL_LOOKUP_STRATEGY (linear or hash) and the atomic mode (POOL_USE_C11_ATOMIC or
 *     POOL_USE_VOLATILE_ATOMIC), each configuration's;
 *   - the library's public names get the configuration's prefix (AAJ_PFX), so that the configurations' objects
 *     link together in the host test; the code is the library's;
 *   - its header is pool.h, as the kind's interface: it is included by its path under the library's directory.
 * The API is by slot ID (pool_acquire gives an ID, pool_release takes one, pool_get_pointer gives the slot's
 * address); the kind's interface is by address. alloc: pool_acquire, then pool_get_pointer of that ID; the adapter
 * keeps the ID the library gave for each slot (ids[], ours, counted apart as the adapter's storage per block) and
 * free gives it back by pool_release. A free of an address outside the slots or of a slot without an ID is
 * refused (0). pool_release's answer: POOL_OK -> 1, anything else -> 0.
 * align: "Every slot is aligned to at least _Alignof(pool_align_t) when POOL_ITEM_SIZE is a multiple of that
 * alignment (enforced by a _Static_assert in this header)" (include/pool.h:239-241).
 * AAJ_LOCK 1: acquire and release run with interrupts off (the kind's pool_irq_disable/pool_irq_restore), the
 * caller's own exclusion the library asks of two writers: "such as a mutex or a masked interrupt"
 * (docs/design.md:51); the lock is ours. */
#include "pool.h"

#define POOL_ITEM_SIZE POOL_BLOCK_SIZE
#define POOL_MAX_SLOTS POOL_BLOCKS
#define AAJ_CAT2(a, b) a##b
#define AAJ_CAT(a, b) AAJ_CAT2(a, b)
#define pool_init AAJ_CAT(AAJ_PFX, init)
#define pool_acquire AAJ_CAT(AAJ_PFX, acquire)
#define pool_release AAJ_CAT(AAJ_PFX, release)
#define pool_get_pointer AAJ_CAT(AAJ_PFX, get_pointer)
#define pool_get_pointer_checked AAJ_CAT(AAJ_PFX, get_pointer_checked)
#define pool_footprint AAJ_CAT(AAJ_PFX, footprint)
#include "pool-allocator/include/pool.h"
#include "pool-allocator/src/pool.c"

static POOL_GUARDED(struct pool_t pool;) g;
static pool_id_t ids[POOL_BLOCKS];
static unsigned char have[POOL_BLOCKS];

static void aaj_init(void)
{
    for (unsigned i = 0; i < POOL_BLOCKS; i++) have[i] = 0;
    (void)pool_init(&g.pool);
}
static uintptr_t aaj_alloc(uintptr_t a, uintptr_t b)
{
    (void)a; (void)b;
    pool_id_t id;
#if AAJ_LOCK
    unsigned s = pool_irq_disable();
#endif
    pool_status_t r = pool_acquire(&g.pool, &id);
#if AAJ_LOCK
    pool_irq_restore(s);
#endif
    if (r != POOL_OK) return 0;
    uintptr_t p = (uintptr_t)pool_get_pointer(&g.pool, id);
    uintptr_t k = (p - (uintptr_t)g.pool.storage.bytes) / POOL_ITEM_SIZE;
    if (p && k < POOL_BLOCKS) { ids[k] = id; have[k] = 1; }
    return p;
}
static uint32_t aaj_free(uintptr_t a, uintptr_t b)
{
    (void)b;
    uintptr_t k = (a - (uintptr_t)g.pool.storage.bytes) / POOL_ITEM_SIZE;
    if (a < (uintptr_t)g.pool.storage.bytes || k >= POOL_BLOCKS || !have[k]) return 0;
    have[k] = 0;
#if AAJ_LOCK
    unsigned s = pool_irq_disable();
#endif
    pool_status_t r = pool_release(&g.pool, ids[k]);
#if AAJ_LOCK
    pool_irq_restore(s);
#endif
    return r == POOL_OK;
}
static void aaj_region(uintptr_t *lo, uintptr_t *hi)
{
    *lo = (uintptr_t)g.pool.storage.bytes;
    *hi = (uintptr_t)g.pool.storage.bytes + sizeof(g.pool.storage.bytes);
}

const pool_adapter AAJ_NAME = {
    AAJ_TITLE, aaj_init, aaj_alloc, aaj_free, aaj_region, _Alignof(pool_align_t), g.canary_lo, g.canary_hi
};
