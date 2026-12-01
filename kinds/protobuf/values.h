/* The message set in a canonical form of our own (lab/plans/2026-11-29-protobuf-kind.md, sections 2 and 3): one plain C
 * struct per message, the same for every library. An adapter fills its library's form from it before an encode (untimed)
 * and reads its library's decoded form back into it (read_all: every field once). vl_print writes it as one line of text
 * that the host tests compare with what the reference (Python protobuf, upb) makes of the same bytes (host/cases.py).
 * Sizes are the set's: strings 32 bytes, bytes 32, repeated scalars 16, repeated messages 4, map entries 8. */
#ifndef VL_VALUES_H
#define VL_VALUES_H
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>

enum vl_msg { VL_READING, VL_CONFIG, VL_NESTED, VL_CHOICE, VL_TABLE, VL_READING2, VL_CONFIG2, VL_NMSG };
#define VL_STR 32
#define VL_LEVELS 16
#define VL_POINTS 4
#define VL_ENTRIES 8

typedef struct { int32_t x, y; } vl_point;
typedef struct { uint8_t len; char s[VL_STR]; } vl_str;                 /* string or bytes, not terminated */

typedef struct { int32_t temp, delta; uint64_t uptime; uint32_t serial; float gain; double offset; bool ok; int32_t mode; } vl_reading;
typedef struct { vl_str name, key; uint8_t n_levels; uint32_t levels[VL_LEVELS]; uint8_t n_points; vl_point points[VL_POINTS]; } vl_config;
typedef struct { bool has_middle, has_inner; uint32_t inner_id; vl_str tag; uint32_t count; int64_t stamp; } vl_nested;
typedef struct { uint8_t which; uint32_t number; vl_str text; vl_point point; } vl_choice;   /* which: 0 none, 1, 2, 3 */
typedef struct { uint8_t n; struct { uint32_t key; vl_str value; } e[VL_ENTRIES]; } vl_table;  /* sorted by key in vl_print */
typedef struct { int32_t temp, delta; bool has_uptime; uint64_t uptime; uint32_t serial; bool ok; } vl_reading2;
typedef struct { vl_str name; bool has_key; vl_str key; uint8_t n_levels; uint32_t levels[VL_LEVELS]; } vl_config2;

typedef union {
    vl_reading reading; vl_config config; vl_nested nested; vl_choice choice; vl_table table;
    vl_reading2 reading2; vl_config2 config2;
} vl_values;

/* One line, the same text host/cases.py makes from the reference's message: fields in tag order, numbers in decimal,
 * float and double by their bits in hex (exact), strings and bytes in hex, map entries sorted by key. */
void vl_print(FILE *f, unsigned msg, const vl_values *v);
/* A checksum of the same fields (the boards' check of read_all, where no text is printed). */
uint32_t vl_checksum(unsigned msg, const vl_values *v);

#endif
