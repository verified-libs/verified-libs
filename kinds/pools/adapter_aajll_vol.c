/* aajll/pool-allocator, linear lookup, volatile flags ("Correct only on single-core targets", include/pool_conf.h:74-77: one core here) (adapter_aajll.h). */
#define POOL_LOOKUP_STRATEGY POOL_LOOKUP_LINEAR
#define POOL_USE_VOLATILE_ATOMIC 1
#define AAJ_NAME adapter_aajll_vol
#define AAJ_PFX aaj_lin_vol_
#define AAJ_TITLE "pool-allocator, linear, volatile (C)"
#define AAJ_LOCK 0
#include "adapter_aajll.h"
