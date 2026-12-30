/* aajll/pool-allocator, hash lookup ("Start the scan at the saved next-index cursor"), C11 atomics (adapter_aajll.h). */
#define POOL_LOOKUP_STRATEGY POOL_LOOKUP_HASH
#define POOL_USE_C11_ATOMIC 1
#define AAJ_NAME adapter_aajll_hash
#define AAJ_PFX aaj_hash_c11_
#define AAJ_TITLE "pool-allocator, hash (C)"
#define AAJ_LOCK 0
#include "adapter_aajll.h"
