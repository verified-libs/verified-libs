/* memx with interrupts off around alloc and free, the protection its README asks for when an interrupt handler and the main loop share a pool (the concurrency series) (adapter_memx.h). */
#define MX_NAME adapter_memx_lock
#define MX_PFX mx_lock_
#define MX_TITLE "memx, interrupts off (C)"
#define MX_LOCK 1
#include "adapter_memx.h"
