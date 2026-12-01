/* The null codec: every message, nothing done. Linked into every image (the fixed part): its stack depth for each call
 * is subtracted from a codec's (lab/plans/2026-11-29-protobuf-kind.md, section 5), and an image with it as the
 * configuration is the null image of the sizes (bench/onepb.py), never written to a board. */
#include "codec.h"

static int nl_load(unsigned msg, const vl_values *v) { (void)msg; (void)v; return 0; }
static int nl_encode(unsigned msg, uint8_t *out, size_t cap, size_t *len) { (void)msg; (void)out; (void)cap; *len = 0; return 0; }
static int nl_decode(unsigned msg, const uint8_t *in, size_t len) { (void)msg; (void)in; (void)len; return 0; }
static void nl_read_all(unsigned msg, vl_values *v) { (void)msg; (void)v; }

const pb_codec pb_null = { "null", VL_ALL, nl_load, nl_encode, nl_decode, nl_read_all };
