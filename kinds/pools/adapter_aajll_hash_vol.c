/* aajll/pool-allocator, hash lookup, volatile flags (single-core, as above) (adapter_aajll.h). */
#define POOL_LOOKUP_STRATEGY POOL_LOOKUP_HASH
#define POOL_USE_VOLATILE_ATOMIC 1
#define AAJ_NAME adapter_aajll_hash_vol
#define AAJ_PFX aaj_hash_vol_
#define AAJ_TITLE "pool-allocator, hash, volatile (C)"
#define AAJ_LOCK 0
#include "adapter_aajll.h"
