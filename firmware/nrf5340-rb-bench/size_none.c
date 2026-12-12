/* rbsize.py: the reference image, the harness with no library (BENCH_ONE=adapter_none). In a file of its own so
 * that the compiler cannot see in main.c that the entry is empty and drop the harness. */
#include "bench.h"
const rb_adapter adapter_none = {0};
