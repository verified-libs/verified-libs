/* nanopb (nanopb-0.4.9.3, libs.lock) for the message set: static storage only (options/nanopb.options), no callbacks,
 * no malloc (PB_ENABLE_MALLOC not set). The generated code (vl.pb.c, vl_table.pb.c, vl2.pb.c) is made in the toolchain
 * image by gen/run_nanopb.py and never committed. Its documented contract is docs/security.md (quoted in the plan,
 * section 1). Errors: pb_decode/pb_encode return false; the adapter returns 1 and leaves the message's own text
 * (PB_GET_ERROR) to the harness's stderr when VL_DEBUG is set. Strings are NUL-terminated by nanopb (char[33]). */
#include <string.h>
#include <pb_decode.h>
#include <pb_encode.h>
#include "vl.pb.h"
#include "vl_table.pb.h"
#include "vl2.pb.h"
#include "codec.h"

static vl_Reading s_reading;
static vl_Config s_config;
static vl_Nested s_nested;
static vl_Choice s_choice;
static vl_Table s_table;
static vl2_Reading2 s_reading2;
static vl2_Config2 s_config2;

static const pb_msgdesc_t *const fields[VL_NMSG] = {
    vl_Reading_fields, vl_Config_fields, vl_Nested_fields, vl_Choice_fields, vl_Table_fields, vl2_Reading2_fields,
    vl2_Config2_fields,
};
static void *const storage[VL_NMSG] = { &s_reading, &s_config, &s_nested, &s_choice, &s_table, &s_reading2, &s_config2 };

static void to_cstr(char *dst, const vl_str *s) { memcpy(dst, s->s, s->len); dst[s->len] = 0; }
static size_t bounded_len(const char *s, size_t max) { size_t n = 0; while (n < max && s[n]) n++; return n; }   /* strnlen is POSIX, not C11 */
static void from_cstr(vl_str *dst, const char *s) { size_t n = bounded_len(s, VL_STR); memcpy(dst->s, s, n); dst->len = (uint8_t)n; }

static int load(unsigned msg, const vl_values *v)
{
    switch (msg) {
    case VL_READING: {
        const vl_reading *r = &v->reading;
        s_reading = (vl_Reading){ r->temp, r->delta, r->uptime, r->serial, r->gain, r->offset, r->ok, (vl_Mode)r->mode };
        break;
    }
    case VL_CONFIG: {
        const vl_config *c = &v->config;
        memset(&s_config, 0, sizeof s_config);
        to_cstr(s_config.name, &c->name);
        s_config.key.size = c->key.len;
        memcpy(s_config.key.bytes, c->key.s, c->key.len);
        s_config.levels_count = c->n_levels;
        memcpy(s_config.levels, c->levels, sizeof c->levels[0] * c->n_levels);
        s_config.points_count = c->n_points;
        for (unsigned i = 0; i < c->n_points; i++) s_config.points[i] = (vl_Point){ c->points[i].x, c->points[i].y };
        break;
    }
    case VL_NESTED: {
        const vl_nested *n = &v->nested;
        memset(&s_nested, 0, sizeof s_nested);
        s_nested.has_middle = n->has_middle;
        s_nested.middle.has_inner = n->has_inner;
        s_nested.middle.inner.id = n->inner_id;
        to_cstr(s_nested.middle.inner.tag, &n->tag);
        s_nested.middle.count = n->count;
        s_nested.stamp = n->stamp;
        break;
    }
    case VL_CHOICE: {
        const vl_choice *c = &v->choice;
        memset(&s_choice, 0, sizeof s_choice);
        if (c->which == 1) { s_choice.which_value = vl_Choice_number_tag; s_choice.value.number = c->number; }
        else if (c->which == 2) { s_choice.which_value = vl_Choice_text_tag; to_cstr(s_choice.value.text, &c->text); }
        else if (c->which == 3) { s_choice.which_value = vl_Choice_point_tag; s_choice.value.point = (vl_Point){ c->point.x, c->point.y }; }
        break;
    }
    case VL_TABLE: {
        const vl_table *t = &v->table;
        memset(&s_table, 0, sizeof s_table);
        s_table.entries_count = t->n;
        for (unsigned i = 0; i < t->n; i++) { s_table.entries[i].key = t->e[i].key; to_cstr(s_table.entries[i].value, &t->e[i].value); }
        break;
    }
    case VL_READING2: {
        const vl_reading2 *r = &v->reading2;
        memset(&s_reading2, 0, sizeof s_reading2);
        s_reading2.temp = r->temp;
        s_reading2.has_delta = r->delta != -7; s_reading2.delta = r->delta;
        s_reading2.has_uptime = r->has_uptime; s_reading2.uptime = r->uptime;
        s_reading2.serial = r->serial;
        s_reading2.has_ok = !r->ok; s_reading2.ok = r->ok;
        break;
    }
    case VL_CONFIG2: {
        const vl_config2 *c = &v->config2;
        memset(&s_config2, 0, sizeof s_config2);
        to_cstr(s_config2.name, &c->name);
        s_config2.has_key = c->has_key;
        s_config2.key.size = c->key.len;
        memcpy(s_config2.key.bytes, c->key.s, c->key.len);
        s_config2.levels_count = c->n_levels;
        memcpy(s_config2.levels, c->levels, sizeof c->levels[0] * c->n_levels);
        break;
    }
    default:
        return 1;
    }
    return 0;
}

static int encode(unsigned msg, uint8_t *out, size_t cap, size_t *len)
{
    pb_ostream_t os = pb_ostream_from_buffer(out, cap);
    if (!pb_encode(&os, fields[msg], storage[msg])) return 1;
    *len = os.bytes_written;
    return 0;
}

static int decode(unsigned msg, const uint8_t *in, size_t len)
{
    pb_istream_t is = pb_istream_from_buffer(in, len);
    return pb_decode(&is, fields[msg], storage[msg]) ? 0 : 1;
}

static void read_all(unsigned msg, vl_values *v)
{
    memset(v, 0, sizeof *v);
    switch (msg) {
    case VL_READING: {
        vl_reading *r = &v->reading;
        *r = (vl_reading){ s_reading.temp, s_reading.delta, s_reading.uptime, s_reading.serial, s_reading.gain,
                           s_reading.offset, s_reading.ok, (int32_t)s_reading.mode };
        break;
    }
    case VL_CONFIG: {
        vl_config *c = &v->config;
        from_cstr(&c->name, s_config.name);
        c->key.len = (uint8_t)s_config.key.size;
        memcpy(c->key.s, s_config.key.bytes, s_config.key.size);
        c->n_levels = (uint8_t)s_config.levels_count;
        memcpy(c->levels, s_config.levels, sizeof c->levels[0] * c->n_levels);
        c->n_points = (uint8_t)s_config.points_count;
        for (unsigned i = 0; i < c->n_points; i++) c->points[i] = (vl_point){ s_config.points[i].x, s_config.points[i].y };
        break;
    }
    case VL_NESTED: {
        vl_nested *n = &v->nested;
        n->has_middle = s_nested.has_middle;
        n->has_inner = s_nested.middle.has_inner;
        n->inner_id = s_nested.middle.inner.id;
        from_cstr(&n->tag, s_nested.middle.inner.tag);
        n->count = s_nested.middle.count;
        n->stamp = s_nested.stamp;
        break;
    }
    case VL_CHOICE: {
        vl_choice *c = &v->choice;
        if (s_choice.which_value == vl_Choice_number_tag) { c->which = 1; c->number = s_choice.value.number; }
        else if (s_choice.which_value == vl_Choice_text_tag) { c->which = 2; from_cstr(&c->text, s_choice.value.text); }
        else if (s_choice.which_value == vl_Choice_point_tag) { c->which = 3; c->point = (vl_point){ s_choice.value.point.x, s_choice.value.point.y }; }
        break;
    }
    case VL_TABLE: {
        vl_table *t = &v->table;
        t->n = (uint8_t)s_table.entries_count;
        for (unsigned i = 0; i < t->n; i++) { t->e[i].key = s_table.entries[i].key; from_cstr(&t->e[i].value, s_table.entries[i].value); }
        break;
    }
    case VL_READING2: {
        vl_reading2 *r = &v->reading2;
        r->temp = s_reading2.temp; r->delta = s_reading2.delta;
        r->has_uptime = s_reading2.has_uptime; r->uptime = s_reading2.uptime;
        r->serial = s_reading2.serial; r->ok = s_reading2.ok;
        break;
    }
    case VL_CONFIG2: {
        vl_config2 *c = &v->config2;
        from_cstr(&c->name, s_config2.name);
        c->has_key = s_config2.has_key;
        c->key.len = (uint8_t)s_config2.key.size;
        memcpy(c->key.s, s_config2.key.bytes, s_config2.key.size);
        c->n_levels = (uint8_t)s_config2.levels_count;
        memcpy(c->levels, s_config2.levels, sizeof c->levels[0] * c->n_levels);
        break;
    }
    }
}

const pb_codec pb_nanopb = { "nanopb 0.4.9.3 (C)", VL_ALL, load, encode, decode, read_all };
