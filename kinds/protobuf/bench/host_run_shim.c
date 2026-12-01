/* The rest of the host run of pbmain.c (bench/hostrun.sh, host_board.h): an empty guards' table, and the stack run as a
 * plain call (the host run reads the sets' verdicts, not the stack). Never built for a board. */
#include <stddef.h>
#include <stdint.h>
#include "stackpaint.h"

const uint32_t __vl_guards_start[1] = {0};
extern const uint32_t __vl_guards_end[1] __attribute__((alias("__vl_guards_start")));   /* the same address: none */

uint32_t vl_stack_run(void (*fn)(void *), void *arg, uint32_t *stack, size_t words)
{
    (void)stack; (void)words;
    fn(arg);
    return 0;
}
