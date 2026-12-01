/* The interface of the Protocol Buffers kind (lab/plans/2026-11-29-protobuf-kind.md, section 2): one library's encoder and
 * decoder for the message set, bound to the canonical values of values.h. The same for every library and for our
 * reference. The library's storage is the adapter's own, static.
 *
 *   load(msg, values)            fill the library's form of msg from the canonical values (untimed; 0 ok)
 *   encode(msg, out, cap, &len)  encode the loaded message into out (timed; 0 ok, else the library refused)
 *   decode(msg, in, len)         decode in into the library's form (timed with read_all; 0 ok, else the library's error,
 *                                 as a code of its own, recorded and printed by the harness)
 *   read_all(msg, values)        read every field of the last decode once into the canonical values (timed with decode)
 *   supported                    a bit per message the library claims (1u << VL_READING, ...)
 */
#ifndef VL_CODEC_H
#define VL_CODEC_H
#include "values.h"

typedef struct {
    const char *name;
    unsigned supported;
    int (*load)(unsigned msg, const vl_values *values);
    int (*encode)(unsigned msg, uint8_t *out, size_t cap, size_t *len);
    int (*decode)(unsigned msg, const uint8_t *in, size_t len);
    void (*read_all)(unsigned msg, vl_values *values);
} pb_codec;

#define VL_ALL_PROTO3 ((1u << VL_READING) | (1u << VL_CONFIG) | (1u << VL_NESTED) | (1u << VL_CHOICE) | (1u << VL_TABLE))
#define VL_ALL (VL_ALL_PROTO3 | (1u << VL_READING2) | (1u << VL_CONFIG2))

#endif
