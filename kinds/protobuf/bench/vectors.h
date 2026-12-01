/* The board's inputs (bench/vectors.py writes vectors.c from the reference, Python protobuf 7.36.1 with upb, and
 * host/cases.py's sets; never committed, its sha256 in every record): the host tests' four sets, so that each image
 * judges on the board what step A judged on the host, and one value set per message for the cycles and stack.
 *   sum:    the boards' checksum (bsum.c vl_bsum, vectors.py bsum()) of what the reference makes of the bytes; for a
 *           case the reference refuses 0
 * On the host only (not VL_BOARD: vectors_check.c):
 *   tsum:   FNV-1a of the canonical text (values.c vl_checksum, cases.py text()) of the same
 *   values: the case's values in our canonical form (values.h), the member of vl_values for msg; 0 where none
 *           (the accept, malformed and capacity sets are bytes only)
 * The board takes a case's values from our reference's decode of its bytes (pbmain.c load_values, as the host tests'
 * encode does); vectors_check.c checks that they are these values, byte for byte. */
#ifndef VL_VECTORS_H
#define VL_VECTORS_H
#include <stdint.h>
#include "values.h"

typedef struct {
    uint8_t msg;
    uint16_t len;
    const uint8_t *bytes;
    uint32_t sum;
#ifndef VL_BOARD
    uint32_t tsum;
    const void *values;
#endif
} vl_case;

extern const vl_case vl_valid[], vl_accept[], vl_malformed[], vl_capacity[], vl_timed[];
extern const uint16_t vl_n_valid, vl_n_accept, vl_n_malformed, vl_n_capacity, vl_n_timed;
/* The board's read check (lab/plans/2026-11-29-protobuf-kind.md, section 7): a Config whose name has a length that
 * runs VL_MARKER_LEN bytes past the input's end; the harness puts the marker (VL_MARKER_BYTE) right behind the input. */
extern const vl_case vl_readcheck;
#define VL_MARKER_LEN 8u
#define VL_MARKER_BYTE 0x58u   /* 'X' */
/* The size of a message's canonical member (values.h), for copying a case's values into a vl_values. */
extern const uint16_t vl_member_size[VL_NMSG];
#endif
