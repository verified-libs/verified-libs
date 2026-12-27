/* aajll/pool-allocator, its default (linear, C11) with interrupts off around acquire and release: the caller's exclusion its documentation asks of two writers (the concurrency series bundle 301) (adapter_aajll.h). */
#define POOL_LOOKUP_STRATEGY POOL_LOOKUP_LINEAR
#define POOL_USE_C11_ATOMIC 1
#define AAJ_NAME adapter_aajll_lock
#define AAJ_PFX aaj_lin_c11_lock_
#define AAJ_TITLE "pool-allocator, linear, interrupts off (C)"
#define AAJ_LOCK 1
#include "adapter_aajll.h"
