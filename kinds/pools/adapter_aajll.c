/* aajll/pool-allocator, its default: linear lookup ("Scan from index 0 upwards"), C11 atomics; no lock (the concurrency series: two writers are outside its documentation) (adapter_aajll.h). */
#define POOL_LOOKUP_STRATEGY POOL_LOOKUP_LINEAR
#define POOL_USE_C11_ATOMIC 1
#define AAJ_NAME adapter_aajll
#define AAJ_PFX aaj_lin_c11_
#define AAJ_TITLE "pool-allocator, linear (C)"
#define AAJ_LOCK 0
#include "adapter_aajll.h"
