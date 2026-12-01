/* The fuzz target of the Protocol Buffers kind (lab/plans/2026-11-29-protobuf-kind.md, section 4): libFuzzer on one
 * library's decode of one message (CODEC, MSG), with read_all after a successful decode (every field read once, as the
 * bench does). Built with clang -fsanitize=fuzzer,address,undefined; the input is libFuzzer's own buffer of exactly its
 * size, so a read past it is seen. A crash or a sanitizer report is what the plan's table classes (judged where the
 * library documents its input handling, observed elsewhere); the error codes themselves are not checked here. */
#include <stddef.h>
#include <stdint.h>
#include <string.h>
#include "../codec.h"

#ifndef CODEC
#error CODEC: the pb_codec of the library under test
#endif
#ifndef MSG
#error MSG: the message (values.h vl_msg)
#endif
extern const pb_codec CODEC;

int LLVMFuzzerTestOneInput(const uint8_t *data, size_t size)
{
    static vl_values v;
    if (!(CODEC.supported >> MSG & 1)) return -1;    /* not claimed: reject, so no corpus grows */
    if (CODEC.decode(MSG, data, size) == 0) CODEC.read_all(MSG, &v);
    return 0;
}
