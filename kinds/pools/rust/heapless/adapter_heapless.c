/* heapless's pool through the C interface of its crate (src/lib.rs). heapless's pool needs LDREX/STREX on Arm (its
 * src/pool.rs: "not thumbv6m-none-eabi"), so it is not built for the two Cortex-M0+ boards (boards.txt). */
#include "../rust_adapter.h"

#if !defined(__arm__) || (__ARM_ARCH >= 7)
RUST_ADAPTER(adapter_heapless, vl_heapless, "heapless pool, BoxPool (Rust)")
#endif
