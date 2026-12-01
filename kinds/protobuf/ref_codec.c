/* Our reference encoder and decoder for the message set (lab/plans/2026-11-29-protobuf-kind.md, section 7): hand-written
 * C, no heap, every length checked, the format's rules (protobuf's encoding guide) for the decoder:
 *   - fields in any order; the last of a singular field wins; an embedded message that occurs twice is merged;
 *   - a repeated scalar in packed and unpacked form, mixed; a map entry whose key occurs again replaces it; the last
 *     member of a oneof that occurs wins;
 *   - unknown fields of wire types 0, 1, 2 and 5 skipped; groups (3, 4) and wire types 6 and 7 refused;
 *   - a varint of at most 10 bytes; field number 0 and above 2^29-1 refused; a length past the input refused;
 *   - a string or bytes over 32 bytes, more than 16 levels, 4 points or 8 entries refused (the set's capacity);
 *   - a proto3 string that is not valid UTF-8 refused.
 * The encoder writes fields in tag order, omits proto3 defaults (0, empty), packs repeated scalars, and writes a oneof
 * member and an embedded message whenever they are set.
 *
 * Built as the controls with REF_BROKEN (section 7), each must be caught:
 *   1  the length check removed: a length-delimited field may read past the input
 *   2  one repeated Point more than the capacity accepted: written past the end of the Config storage
 *   3  an 11-byte varint accepted
 *   4  the last field of Reading (mode) not decoded
 * The decoded values are the canonical ones of values.h: the reference's own form. */
#include <string.h>
#include "codec.h"

#ifndef REF_BROKEN
#define REF_BROKEN 0
#endif
#ifndef REF_CODEC
#define REF_CODEC pb_ref
#endif

enum { E_OK, E_TRUNCATED, E_VARINT, E_WIRETYPE, E_TAG, E_CAPACITY, E_UTF8, E_NESTING, E_ENCODE_SPACE, E_MSG };

/* The storage the decoder writes: one message at a time. Config has a static of its own, which ends with its points, so
 * that control 2's extra Point lands past the end of an object (the guard bytes on a board, ASan on the host), not
 * inside the union of the other messages. */
static vl_values store;
static vl_config cfg_store;

typedef struct { const uint8_t *p, *end; } rd;

static int varint(rd *r, uint64_t *out)
{
    uint64_t v = 0;
    for (unsigned i = 0; i < (REF_BROKEN == 3 ? 11u : 10u); i++) {
        if (r->p >= r->end) return E_TRUNCATED;
        uint8_t b = *r->p++;
        if (i < 10) v |= (uint64_t)(b & 0x7f) << (7 * i);
        if (!(b & 0x80)) { *out = v; return E_OK; }
    }
    return E_VARINT;
}
static int fixed(rd *r, unsigned n, uint64_t *out)
{
    if ((size_t)(r->end - r->p) < n) return E_TRUNCATED;
    uint64_t v = 0;
    for (unsigned i = 0; i < n; i++) v |= (uint64_t)r->p[i] << (8 * i);
    r->p += n;
    *out = v;
    return E_OK;
}
static int tag(rd *r, uint32_t *field, unsigned *wt)
{
    uint64_t t;
    int e = varint(r, &t);
    if (e) return e;
    *wt = (unsigned)(t & 7);
    if ((t >> 3) == 0 || (t >> 3) > 0x1fffffff) return E_TAG;
    *field = (uint32_t)(t >> 3);
    if (*wt == 3 || *wt == 4 || *wt > 5) return E_WIRETYPE;
    return E_OK;
}
static int length(rd *r, rd *sub)
{
    uint64_t n;
    int e = varint(r, &n);
    if (e) return e;
#if REF_BROKEN != 1
    if (n > (uint64_t)(r->end - r->p)) return E_TRUNCATED;
#endif
    sub->p = r->p;
    sub->end = r->p + n;
    r->p += n;
    return E_OK;
}
static int skip(rd *r, unsigned wt)
{
    uint64_t v;
    rd s;
    switch (wt) {
    case 0: return varint(r, &v);
    case 1: return fixed(r, 8, &v);
    case 5: return fixed(r, 4, &v);
    case 2: return length(r, &s);
    default: return E_WIRETYPE;
    }
}
static int utf8_ok(const uint8_t *s, size_t n)
{
    for (size_t i = 0; i < n;) {
        uint8_t c = s[i];
        size_t k = c < 0x80 ? 1 : (c & 0xe0) == 0xc0 ? 2 : (c & 0xf0) == 0xe0 ? 3 : (c & 0xf8) == 0xf0 ? 4 : 0;
        if (!k || i + k > n) return 0;
        uint32_t cp = k == 1 ? c : k == 2 ? (c & 0x1fu) : k == 3 ? (c & 0x0fu) : (c & 0x07u);
        for (size_t j = 1; j < k; j++) {
            if ((s[i + j] & 0xc0) != 0x80) return 0;
            cp = cp << 6 | (s[i + j] & 0x3fu);
        }
        if ((k == 2 && cp < 0x80) || (k == 3 && cp < 0x800) || (k == 4 && (cp < 0x10000 || cp > 0x10ffff))
            || (cp >= 0xd800 && cp <= 0xdfff)) return 0;
        i += k;
    }
    return 1;
}
static int str(rd *r, vl_str *out, int is_string)
{
    rd s;
    int e = length(r, &s);
    if (e) return e;
    size_t n = (size_t)(s.end - s.p);
    if (n > VL_STR) return E_CAPACITY;
    if (is_string && !utf8_ok(s.p, n)) return E_UTF8;
    memcpy(out->s, s.p, n);
    out->len = (uint8_t)n;
    return E_OK;
}
/* a repeated uint32: one value (wire type 0) or a packed run (wire type 2) */
static int levels(rd *r, unsigned wt, uint8_t *count, uint32_t *arr)
{
    uint64_t v;
    int e;
    if (wt == 0) {
        if ((e = varint(r, &v))) return e;
        if (*count >= VL_LEVELS) return E_CAPACITY;
        arr[(*count)++] = (uint32_t)v;
        return E_OK;
    }
    if (wt != 2) return skip(r, wt);
    rd s;
    if ((e = length(r, &s))) return e;
    while (s.p < s.end) {
        if ((e = varint(&s, &v))) return e;
        if (*count >= VL_LEVELS) return E_CAPACITY;
        arr[(*count)++] = (uint32_t)v;
    }
    return E_OK;
}
static int point(rd *r, vl_point *pt)
{
    rd s;
    int e = length(r, &s);
    if (e) return e;
    while (s.p < s.end) {
        uint32_t f; unsigned wt; uint64_t v;
        if ((e = tag(&s, &f, &wt))) return e;
        if ((f == 1 || f == 2) && wt == 0) { if ((e = varint(&s, &v))) return e; if (f == 1) pt->x = (int32_t)v; else pt->y = (int32_t)v; }
        else if ((e = skip(&s, wt))) return e;
    }
    return E_OK;
}

static int dec_reading(rd *r, vl_reading *m)
{
    int e;
    while (r->p < r->end) {
        uint32_t f; unsigned wt; uint64_t v;
        if ((e = tag(r, &f, &wt))) return e;
        if (f == 1 && wt == 0) { if ((e = varint(r, &v))) return e; m->temp = (int32_t)v; }
        else if (f == 2 && wt == 0) { if ((e = varint(r, &v))) return e; m->delta = (int32_t)((uint32_t)(v >> 1) ^ (uint32_t)-(int32_t)(v & 1)); }
        else if (f == 3 && wt == 0) { if ((e = varint(r, &v))) return e; m->uptime = v; }
        else if (f == 4 && wt == 5) { if ((e = fixed(r, 4, &v))) return e; m->serial = (uint32_t)v; }
        else if (f == 5 && wt == 5) { if ((e = fixed(r, 4, &v))) return e; uint32_t b = (uint32_t)v; memcpy(&m->gain, &b, 4); }
        else if (f == 6 && wt == 1) { if ((e = fixed(r, 8, &v))) return e; memcpy(&m->offset, &v, 8); }
        else if (f == 7 && wt == 0) { if ((e = varint(r, &v))) return e; m->ok = v != 0; }
#if REF_BROKEN != 4
        else if (f == 8 && wt == 0) { if ((e = varint(r, &v))) return e; m->mode = (int32_t)v; }
#endif
        else if ((e = skip(r, wt))) return e;
    }
    return E_OK;
}
static int dec_config(rd *r, vl_config *m)
{
    int e;
    while (r->p < r->end) {
        uint32_t f; unsigned wt;
        if ((e = tag(r, &f, &wt))) return e;
        if (f == 1 && wt == 2) { if ((e = str(r, &m->name, 1))) return e; }
        else if (f == 2 && wt == 2) { if ((e = str(r, &m->key, 0))) return e; }
        else if (f == 3 && (wt == 0 || wt == 2)) { if ((e = levels(r, wt, &m->n_levels, m->levels))) return e; }
        else if (f == 4 && wt == 2) {
#if REF_BROKEN == 2
            if (m->n_points > VL_POINTS) return E_CAPACITY;   /* one too many: the fifth lands past the storage */
#else
            if (m->n_points >= VL_POINTS) return E_CAPACITY;
#endif
            vl_point pt = { 0, 0 };
            if ((e = point(r, &pt))) return e;
            m->points[m->n_points++] = pt;
        }
        else if ((e = skip(r, wt))) return e;
    }
    return E_OK;
}
static int dec_inner(rd *r, vl_nested *m)
{
    int e;
    while (r->p < r->end) {
        uint32_t f; unsigned wt; uint64_t v;
        if ((e = tag(r, &f, &wt))) return e;
        if (f == 1 && wt == 0) { if ((e = varint(r, &v))) return e; m->inner_id = (uint32_t)v; }
        else if (f == 2 && wt == 2) { if ((e = str(r, &m->tag, 1))) return e; }
        else if ((e = skip(r, wt))) return e;
    }
    return E_OK;
}
static int dec_middle(rd *r, vl_nested *m)
{
    int e;
    while (r->p < r->end) {
        uint32_t f; unsigned wt; uint64_t v;
        if ((e = tag(r, &f, &wt))) return e;
        if (f == 1 && wt == 2) { rd s; if ((e = length(r, &s))) return e; m->has_inner = true; if ((e = dec_inner(&s, m))) return e; }
        else if (f == 2 && wt == 0) { if ((e = varint(r, &v))) return e; m->count = (uint32_t)v; }
        else if ((e = skip(r, wt))) return e;
    }
    return E_OK;
}
static int dec_nested(rd *r, vl_nested *m)
{
    int e;
    while (r->p < r->end) {
        uint32_t f; unsigned wt; uint64_t v;
        if ((e = tag(r, &f, &wt))) return e;
        if (f == 1 && wt == 2) { rd s; if ((e = length(r, &s))) return e; m->has_middle = true; if ((e = dec_middle(&s, m))) return e; }
        else if (f == 2 && wt == 0) { if ((e = varint(r, &v))) return e; m->stamp = (int64_t)v; }
        else if ((e = skip(r, wt))) return e;
    }
    return E_OK;
}
static int dec_choice(rd *r, vl_choice *m)
{
    int e;
    while (r->p < r->end) {
        uint32_t f; unsigned wt; uint64_t v;
        if ((e = tag(r, &f, &wt))) return e;
        if (f == 1 && wt == 0) { if ((e = varint(r, &v))) return e; m->which = 1; m->number = (uint32_t)v; }
        else if (f == 2 && wt == 2) { vl_str t = { 0 }; if ((e = str(r, &t, 1))) return e; m->which = 2; m->text = t; }
        else if (f == 3 && wt == 2) {
            vl_point pt = m->which == 3 ? m->point : (vl_point){ 0, 0 };   /* the same member again: merged */
            if ((e = point(r, &pt))) return e;
            m->which = 3; m->point = pt;
        }
        else if ((e = skip(r, wt))) return e;
    }
    return E_OK;
}
static int dec_table(rd *r, vl_table *m)
{
    int e;
    while (r->p < r->end) {
        uint32_t f; unsigned wt;
        if ((e = tag(r, &f, &wt))) return e;
        if (f == 1 && wt == 2) {
            rd s;
            if ((e = length(r, &s))) return e;
            uint32_t key = 0; vl_str val = { 0 };
            while (s.p < s.end) {
                uint32_t ef; unsigned ewt; uint64_t v;
                if ((e = tag(&s, &ef, &ewt))) return e;
                if (ef == 1 && ewt == 0) { if ((e = varint(&s, &v))) return e; key = (uint32_t)v; }
                else if (ef == 2 && ewt == 2) { if ((e = str(&s, &val, 1))) return e; }
                else if ((e = skip(&s, ewt))) return e;
            }
            unsigned i = 0;
            while (i < m->n && m->e[i].key != key) i++;
            if (i == m->n) { if (m->n >= VL_ENTRIES) return E_CAPACITY; m->n++; }
            m->e[i].key = key; m->e[i].value = val;
        }
        else if ((e = skip(r, wt))) return e;
    }
    return E_OK;
}
static int dec_reading2(rd *r, vl_reading2 *m, unsigned *seen)
{
    int e;
    m->delta = -7; m->ok = true;   /* proto2 defaults */
    while (r->p < r->end) {
        uint32_t f; unsigned wt; uint64_t v;
        if ((e = tag(r, &f, &wt))) return e;
        if (f == 1 && wt == 0) { if ((e = varint(r, &v))) return e; m->temp = (int32_t)v; *seen |= 1; }
        else if (f == 2 && wt == 0) { if ((e = varint(r, &v))) return e; m->delta = (int32_t)((uint32_t)(v >> 1) ^ (uint32_t)-(int32_t)(v & 1)); }
        else if (f == 3 && wt == 0) { if ((e = varint(r, &v))) return e; m->has_uptime = true; m->uptime = v; }
        else if (f == 4 && wt == 5) { if ((e = fixed(r, 4, &v))) return e; m->serial = (uint32_t)v; *seen |= 2; }
        else if (f == 7 && wt == 0) { if ((e = varint(r, &v))) return e; m->ok = v != 0; }
        else if ((e = skip(r, wt))) return e;
    }
    return *seen == 3 ? E_OK : E_MSG;   /* both required fields */
}
static int dec_config2(rd *r, vl_config2 *m, unsigned *seen)
{
    int e;
    while (r->p < r->end) {
        uint32_t f; unsigned wt;
        if ((e = tag(r, &f, &wt))) return e;
        if (f == 1 && wt == 2) { if ((e = str(r, &m->name, 1))) return e; *seen |= 1; }
        else if (f == 2 && wt == 2) { if ((e = str(r, &m->key, 0))) return e; m->has_key = true; }
        else if (f == 3 && (wt == 0 || wt == 2)) { if ((e = levels(r, wt, &m->n_levels, m->levels))) return e; }
        else if ((e = skip(r, wt))) return e;
    }
    return *seen == 1 ? E_OK : E_MSG;
}

static int ref_decode(unsigned msg, const uint8_t *in, size_t len)
{
    rd r = { in, in + len };
    unsigned seen = 0;
    memset(&store, 0, sizeof store);
    switch (msg) {
    case VL_READING: return dec_reading(&r, &store.reading);
    case VL_CONFIG: memset(&cfg_store, 0, sizeof cfg_store); return dec_config(&r, &cfg_store);
    case VL_NESTED: return dec_nested(&r, &store.nested);
    case VL_CHOICE: return dec_choice(&r, &store.choice);
    case VL_TABLE: return dec_table(&r, &store.table);
    case VL_READING2: return dec_reading2(&r, &store.reading2, &seen);
    case VL_CONFIG2: return dec_config2(&r, &store.config2, &seen);
    default: return E_MSG;
    }
}

/* ---- the encoder ---- */
typedef struct { uint8_t *p, *end; int err; } wr;

static void w_byte(wr *w, uint8_t b) { if (w->p < w->end) *w->p++ = b; else w->err = E_ENCODE_SPACE; }
static void w_varint(wr *w, uint64_t v) { while (v >= 0x80) { w_byte(w, (uint8_t)(v | 0x80)); v >>= 7; } w_byte(w, (uint8_t)v); }
static void w_tag(wr *w, uint32_t f, unsigned wt) { w_varint(w, (uint64_t)f << 3 | wt); }
static void w_fixed(wr *w, uint64_t v, unsigned n) { for (unsigned i = 0; i < n; i++) w_byte(w, (uint8_t)(v >> (8 * i))); }
static size_t varint_len(uint64_t v) { size_t n = 1; while (v >= 0x80) { v >>= 7; n++; } return n; }
static void w_bytes(wr *w, uint32_t f, const vl_str *s) { w_tag(w, f, 2); w_varint(w, s->len); for (unsigned i = 0; i < s->len; i++) w_byte(w, (uint8_t)s->s[i]); }
static size_t point_len(const vl_point *p)
{
    return (p->x ? 1 + varint_len((uint64_t)(int64_t)p->x) : 0) + (p->y ? 1 + varint_len((uint64_t)(int64_t)p->y) : 0);
}
static void w_point(wr *w, uint32_t f, const vl_point *p)
{
    w_tag(w, f, 2); w_varint(w, point_len(p));
    if (p->x) { w_tag(w, 1, 0); w_varint(w, (uint64_t)(int64_t)p->x); }
    if (p->y) { w_tag(w, 2, 0); w_varint(w, (uint64_t)(int64_t)p->y); }
}
static void w_levels(wr *w, uint32_t f, uint8_t n, const uint32_t *l)
{
    if (!n) return;
    size_t len = 0;
    for (unsigned i = 0; i < n; i++) len += varint_len(l[i]);
    w_tag(w, f, 2); w_varint(w, len);
    for (unsigned i = 0; i < n; i++) w_varint(w, l[i]);
}
static uint32_t zz(int32_t v) { return ((uint32_t)v << 1) ^ (uint32_t)(v >> 31); }

static int ref_encode(unsigned msg, uint8_t *out, size_t cap, size_t *len)
{
    wr w = { out, out + cap, 0 };
    const vl_values *v = &store;
    switch (msg) {
    case VL_READING: {
        const vl_reading *m = &v->reading;
        uint32_t g; uint64_t o;
        memcpy(&g, &m->gain, 4); memcpy(&o, &m->offset, 8);
        if (m->temp) { w_tag(&w, 1, 0); w_varint(&w, (uint64_t)(int64_t)m->temp); }
        if (m->delta) { w_tag(&w, 2, 0); w_varint(&w, zz(m->delta)); }
        if (m->uptime) { w_tag(&w, 3, 0); w_varint(&w, m->uptime); }
        if (m->serial) { w_tag(&w, 4, 5); w_fixed(&w, m->serial, 4); }
        if (g) { w_tag(&w, 5, 5); w_fixed(&w, g, 4); }
        if (o) { w_tag(&w, 6, 1); w_fixed(&w, o, 8); }
        if (m->ok) { w_tag(&w, 7, 0); w_varint(&w, 1); }
        if (m->mode) { w_tag(&w, 8, 0); w_varint(&w, (uint64_t)(int64_t)m->mode); }
        break;
    }
    case VL_CONFIG: {
        const vl_config *m = &cfg_store;
        if (m->name.len) w_bytes(&w, 1, &m->name);
        if (m->key.len) w_bytes(&w, 2, &m->key);
        w_levels(&w, 3, m->n_levels, m->levels);
        for (unsigned i = 0; i < m->n_points; i++) w_point(&w, 4, &m->points[i]);
        break;
    }
    case VL_NESTED: {
        const vl_nested *m = &v->nested;
        if (m->has_middle) {
            size_t inner = 0;
            if (m->has_inner) inner = (m->inner_id ? 1 + varint_len(m->inner_id) : 0) + (m->tag.len ? 1 + varint_len(m->tag.len) + m->tag.len : 0);
            size_t mid = (m->has_inner ? 1 + varint_len(inner) + inner : 0) + (m->count ? 1 + varint_len(m->count) : 0);
            w_tag(&w, 1, 2); w_varint(&w, mid);
            if (m->has_inner) {
                w_tag(&w, 1, 2); w_varint(&w, inner);
                if (m->inner_id) { w_tag(&w, 1, 0); w_varint(&w, m->inner_id); }
                if (m->tag.len) w_bytes(&w, 2, &m->tag);
            }
            if (m->count) { w_tag(&w, 2, 0); w_varint(&w, m->count); }
        }
        if (m->stamp) { w_tag(&w, 2, 0); w_varint(&w, (uint64_t)m->stamp); }
        break;
    }
    case VL_CHOICE: {
        const vl_choice *m = &v->choice;
        if (m->which == 1) { w_tag(&w, 1, 0); w_varint(&w, m->number); }
        else if (m->which == 2) w_bytes(&w, 2, &m->text);
        else if (m->which == 3) w_point(&w, 3, &m->point);
        break;
    }
    case VL_TABLE: {
        const vl_table *m = &v->table;
        for (unsigned i = 0; i < m->n; i++) {
            size_t el = (m->e[i].key ? 1 + varint_len(m->e[i].key) : 0) + (m->e[i].value.len ? 1 + varint_len(m->e[i].value.len) + m->e[i].value.len : 0);
            w_tag(&w, 1, 2); w_varint(&w, el);
            if (m->e[i].key) { w_tag(&w, 1, 0); w_varint(&w, m->e[i].key); }
            if (m->e[i].value.len) w_bytes(&w, 2, &m->e[i].value);
        }
        break;
    }
    case VL_READING2: {
        const vl_reading2 *m = &v->reading2;
        w_tag(&w, 1, 0); w_varint(&w, (uint64_t)(int64_t)m->temp);
        if (m->delta != -7) { w_tag(&w, 2, 0); w_varint(&w, zz(m->delta)); }
        if (m->has_uptime) { w_tag(&w, 3, 0); w_varint(&w, m->uptime); }
        w_tag(&w, 4, 5); w_fixed(&w, m->serial, 4);
        if (!m->ok) { w_tag(&w, 7, 0); w_varint(&w, 0); }
        break;
    }
    case VL_CONFIG2: {
        const vl_config2 *m = &v->config2;
        w_bytes(&w, 1, &m->name);
        if (m->has_key) w_bytes(&w, 2, &m->key);
        w_levels(&w, 3, m->n_levels, m->levels);
        break;
    }
    default:
        return E_MSG;
    }
    *len = (size_t)(w.p - out);
    return w.err;
}

static int ref_load(unsigned msg, const vl_values *values)
{
    if (msg == VL_CONFIG) cfg_store = values->config; else store = *values;
    return 0;
}
static void ref_read_all(unsigned msg, vl_values *values)
{
    if (msg == VL_CONFIG) values->config = cfg_store; else *values = store;
}

const pb_codec REF_CODEC = { "reference (ours)", VL_ALL, ref_load, ref_encode, ref_decode, ref_read_all };
