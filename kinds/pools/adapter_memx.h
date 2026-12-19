/* memx (Luhaosong001; include/memx/memx.h, src/memx.c), pinned in libs.lock at 8ae5a2c (its only commit, "memx
 * v0.1.0"). The body of its two configurations: each adapter_memx*.c sets this file's MX_* macros, then includes this
 * file, which compiles the library into that configuration's object, unchanged; its public names get the
 * configuration's prefix (MX_PFX), so that both objects link together in the host test. Its header and source are
 * found by the library's include/ and src/ directories (-I).
 * The pool: mx_init over storage the adapter owns, the pools kind's 32 blocks of 32 bytes. "storage must be aligned
 * memory (a static array satisfies this naturally)" (include/memx/memx.h:14, ours in English): the storage is a
 * static array in a union with a pointer, so that it is aligned to the pointer width in every build; mx_init
 * returns false otherwise (src/memx.c:18-21). The block size 32 is a multiple of the pointer width, so mx_init keeps
 * it (src/memx.c:23-24) and cuts 32 blocks.
 * alloc: mx_alloc (NULL when the pool is full: "does not block or wait", include/memx/memx.h:35). free: mx_free,
 * which returns nothing and ignores a pointer that is not one of its blocks (include/memx/memx.h:38): 1.
 * align: the pointer width (the storage's alignment and the block size rounded up to it).
 * MX_LOCK 1: alloc and free run with interrupts off (the kind's pool_irq_disable/pool_irq_restore), as its README
 * asks when an interrupt handler and the main loop share a pool on single-core bare metal ("needs interrupts off as
 * protection", README.md:71-72, ours in English); the lock is ours. */
#include "pool.h"

#define MX_CAT2(a, b) a##b
#define MX_CAT(a, b) MX_CAT2(a, b)
#define mx_init MX_CAT(MX_PFX, init)
#define mx_alloc MX_CAT(MX_PFX, alloc)
#define mx_free MX_CAT(MX_PFX, free)
#define mx_owned MX_CAT(MX_PFX, owned)
#define mx_fit MX_CAT(MX_PFX, fit)
#include "memx/memx.h"
#include "memx.c"

static POOL_GUARDED(mx_pool_t pool; union { void *align; uint8_t bytes[POOL_BLOCKS * POOL_BLOCK_SIZE]; } mem;) g;

static void mxa_init(void)
{
    (void)mx_init(&g.pool, g.mem.bytes, sizeof(g.mem.bytes), POOL_BLOCK_SIZE);
}
static uintptr_t mxa_alloc(uintptr_t a, uintptr_t b)
{
    (void)a; (void)b;
#if MX_LOCK
    unsigned s = pool_irq_disable();
#endif
    void *p = mx_alloc(&g.pool);
#if MX_LOCK
    pool_irq_restore(s);
#endif
    return (uintptr_t)p;
}
static uint32_t mxa_free(uintptr_t a, uintptr_t b)
{
    (void)b;
#if MX_LOCK
    unsigned s = pool_irq_disable();
#endif
    mx_free(&g.pool, (void *)a);
#if MX_LOCK
    pool_irq_restore(s);
#endif
    return 1;
}
static void mxa_region(uintptr_t *lo, uintptr_t *hi)
{
    *lo = (uintptr_t)g.mem.bytes;
    *hi = (uintptr_t)g.mem.bytes + sizeof(g.mem.bytes);
}

const pool_adapter MX_NAME = {
    MX_TITLE, mxa_init, mxa_alloc, mxa_free, mxa_region, sizeof(void *), g.canary_lo, g.canary_hi
};
