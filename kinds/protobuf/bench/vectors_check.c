/* Host check of vectors.c (bench/vectors.py), before any image:
 *   - the C values of every valid and timed case give the text checksum that the reference's text of its bytes gives
 *     (values.c vl_checksum against cases.py text(): tsum), and the boards' checksum that vectors.py computed (bsum.c
 *     vl_bsum against vectors.py bsum(): sum);
 *   - our reference codec (ref_codec.c) decodes every valid, accept and timed case to both checksums, and for the
 *     valid and timed cases to exactly those C values, byte for byte, a map's entries in key order (our reference
 *     reads them in wire order, and so the board and step A's host encode give them to the library: pbmain.c
 *     load_values, host/harness.c encode);
 *   - it refuses every malformed one, every capacity one (each is past the set's sizes, which are our reference's) and
 *     the read check.
 * Exit 0 if all hold. Built and run in the toolchain image by bench/onepb.py before any image. */
#include <stdio.h>
#include <string.h>
#include "codec.h"
#include "bsum.h"
#include "vectors.h"

extern const pb_codec pb_ref;

/* A map's entries in key order (bubble sort of at most VL_ENTRIES), so that two tables with the same entries compare
 * equal: our reference reads them in wire order, vectors.py writes them sorted. */
static void sort_table(vl_values *v)
{
    vl_table *t = &v->table;
    unsigned n = t->n < VL_ENTRIES ? t->n : VL_ENTRIES;
    for (unsigned i = 0; i < n; i++)
        for (unsigned j = 0; j + 1 < n - i; j++)
            if (t->e[j].key > t->e[j + 1].key) { __typeof__(t->e[0]) x = t->e[j]; t->e[j] = t->e[j + 1]; t->e[j + 1] = x; }
}

static int one(const char *set, unsigned i, const vl_case *c, int want_ok)
{
    vl_values v, ref;
    int bad = 0;
    if (c->values) {
        memset(&v, 0, sizeof v);
        memcpy(&v, c->values, vl_member_size[c->msg]);
        if (vl_checksum(c->msg, &v) != c->tsum) { printf("%s %u: the C values' text checksum differs\n", set, i); bad = 1; }
        if (vl_bsum(c->msg, &v) != c->sum) { printf("%s %u: the C values' board checksum differs\n", set, i); bad = 1; }
    }
    int rc = pb_ref.decode(c->msg, c->bytes, c->len);
    if (want_ok) {
        if (rc) { printf("%s %u: our reference refused it (%d)\n", set, i, rc); return 1; }
        memset(&ref, 0, sizeof ref);
        pb_ref.read_all(c->msg, &ref);
        if (vl_checksum(c->msg, &ref) != c->tsum) { printf("%s %u: our reference's text checksum differs\n", set, i); bad = 1; }
        if (vl_bsum(c->msg, &ref) != c->sum) { printf("%s %u: our reference's board checksum differs\n", set, i); bad = 1; }
        if (c->values && c->msg == VL_TABLE) { sort_table(&ref); sort_table(&v); }
        if (c->values && memcmp(&ref, &v, sizeof v)) { printf("%s %u: our reference's values differ\n", set, i); bad = 1; }
    } else if (!rc) {
        printf("%s %u: our reference accepted it\n", set, i);
        bad = 1;
    }
    return bad;
}

int main(void)
{
    int bad = 0;
    for (unsigned i = 0; i < vl_n_valid; i++) bad |= one("valid", i, &vl_valid[i], 1);
    for (unsigned i = 0; i < vl_n_accept; i++) bad |= one("accept", i, &vl_accept[i], 1);
    for (unsigned i = 0; i < vl_n_malformed; i++) bad |= one("malformed", i, &vl_malformed[i], 0);
    for (unsigned i = 0; i < vl_n_capacity; i++) bad |= one("capacity", i, &vl_capacity[i], 0);   /* past our sizes */
    for (unsigned i = 0; i < vl_n_timed; i++) bad |= one("timed", i, &vl_timed[i], 1);
    bad |= one("readcheck", 0, &vl_readcheck, 0);
    printf("vectors_check: %u valid, %u accept, %u malformed, %u capacity, %u timed: %s\n", vl_n_valid, vl_n_accept,
           vl_n_malformed, vl_n_capacity, vl_n_timed, bad ? "FAIL" : "pass");
    return bad;
}
