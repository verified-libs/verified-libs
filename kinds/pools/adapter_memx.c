/* memx, as its README shows it: no lock (one context; in the concurrency series an interrupt handler and the main loop without the interrupts off its README asks for: outside its documentation) (adapter_memx.h). */
#define MX_NAME adapter_memx
#define MX_PFX mx_plain_
#define MX_TITLE "memx (C)"
#define MX_LOCK 0
#include "adapter_memx.h"
