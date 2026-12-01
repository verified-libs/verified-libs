/* The host harness of the Protocol Buffers kind (lab/plans/2026-11-29-protobuf-kind.md, sections 4 and 11, step A): one
 * library (CODEC, a pb_codec of ../codec.h) against cases that host/cases.py writes and judges. Built with and without
 * the sanitizers in the toolchain image; never on a board.
 *
 *   harness decode   reads lines "MSG HEX" (MSG the index of values.h's vl_msg, HEX the input), decodes each with the
 *                    library and prints "OK <canonical text>" (values.h vl_print) or "ERR <the library's code>"
 *   harness encode   reads the same lines, decodes each with our reference (pb_ref), loads the values into the
 *                    library, encodes and prints "OK <hex>", "ERR <code>" (the library refused), "SKIP" (a message the
 *                    library does not claim) or "REFERR <code>" (the reference refused the input: a case error)
 *
 * Every input is copied into a buffer of exactly its length on the heap, so that a read past it is seen by
 * AddressSanitizer (the host's catch of control 1). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "../codec.h"

#ifndef CODEC
#error CODEC: the pb_codec of the library under test
#endif
extern const pb_codec CODEC;
extern const pb_codec pb_ref;

static int unhex(const char *h, uint8_t *out, size_t cap, size_t *n)
{
    size_t k = 0;
    for (; h[0] && h[1] && h[0] != '\n'; h += 2) {
        unsigned v;
        if (k >= cap || sscanf(h, "%2x", &v) != 1) return -1;
        out[k++] = (uint8_t)v;
    }
    *n = k;
    return 0;
}

int main(int argc, char **argv)
{
    if (argc != 2 || (strcmp(argv[1], "decode") && strcmp(argv[1], "encode"))) {
        fprintf(stderr, "usage: harness decode|encode < cases\n");
        return 2;
    }
    int enc = !strcmp(argv[1], "encode");
    char line[16384];
    static uint8_t raw[8192], out[8192];
    while (fgets(line, sizeof line, stdin)) {
        unsigned msg;
        char *sp = strchr(line, ' ');
        size_t n = 0;
        if (!sp || sscanf(line, "%u", &msg) != 1 || msg >= VL_NMSG || unhex(sp + 1, raw, sizeof raw, &n)) {
            printf("BAD\n");
            continue;
        }
        uint8_t *in = malloc(n ? n : 1);   /* exactly the input: a read past it is out of bounds */
        memcpy(in, raw, n);
        vl_values v;
        memset(&v, 0, sizeof v);
        if (!(CODEC.supported >> msg & 1)) {
            printf("SKIP\n");
        } else if (!enc) {
            int e = CODEC.decode(msg, in, n);
            if (e) printf("ERR %d\n", e);
            else { CODEC.read_all(msg, &v); printf("OK "); vl_print(stdout, msg, &v); printf("\n"); }
        } else {
            int e = pb_ref.decode(msg, in, n);
            if (e) printf("REFERR %d\n", e);
            else {
                size_t len = 0;
                pb_ref.read_all(msg, &v);
                if ((e = CODEC.load(msg, &v)) || (e = CODEC.encode(msg, out, sizeof out, &len))) printf("ERR %d\n", e);
                else { printf("OK "); for (size_t i = 0; i < len; i++) printf("%02x", out[i]); printf("\n"); }
            }
        }
        free(in);
        fflush(stdout);
    }
    return 0;
}
