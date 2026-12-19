// roo_pb (1.0.1, libs.lock, with roo_io, roo_logging, roo_backport, roo_time, roo_threads and roo_flags at the
// versions its and roo_logging's MODULE.bazel name) for the message set: bounded inline storage only
// (options/roo_pb/*.roo_pb.toml), no dynamic or callback storage. The generated headers (vl.pb.h, vl_table.pb.h,
// vl2.pb.h) are made in the toolchain image by gen/run_roo_pbc.py and never committed. Errors: roo_pb::Parse and
// roo_pb::Serialize return a roo_pb::Status; the adapter returns its value (kOk is 0).
#include <cstring>
#include <new>
#include "roo_pb.h"
#include "vl.pb.h"
#include "vl_table.pb.h"
#include "vl2.pb.h"
extern "C" {
#include "codec.h"
}

namespace {

// The messages have non-trivial destructors: as plain statics they would need __dso_handle on the boards (no start
// files). So they live in static storage and are built once with placement new by a constructor function (no
// destructor is registered), as the ETL adapters of the other kinds do; s_x names the object at a fixed address.
alignas(vl::Reading) unsigned char m_reading[sizeof(vl::Reading)];
alignas(vl::Config) unsigned char m_config[sizeof(vl::Config)];
alignas(vl::Nested) unsigned char m_nested[sizeof(vl::Nested)];
alignas(vl::Choice) unsigned char m_choice[sizeof(vl::Choice)];
alignas(vl::Table) unsigned char m_table[sizeof(vl::Table)];
alignas(vl2::Reading2) unsigned char m_reading2[sizeof(vl2::Reading2)];
alignas(vl2::Config2) unsigned char m_config2[sizeof(vl2::Config2)];
__attribute__((constructor)) void build_messages() {
    new (m_reading) vl::Reading;
    new (m_config) vl::Config;
    new (m_nested) vl::Nested;
    new (m_choice) vl::Choice;
    new (m_table) vl::Table;
    new (m_reading2) vl2::Reading2;
    new (m_config2) vl2::Config2;
}
#define s_reading (*std::launder(reinterpret_cast<vl::Reading*>(m_reading)))
#define s_config (*std::launder(reinterpret_cast<vl::Config*>(m_config)))
#define s_nested (*std::launder(reinterpret_cast<vl::Nested*>(m_nested)))
#define s_choice (*std::launder(reinterpret_cast<vl::Choice*>(m_choice)))
#define s_table (*std::launder(reinterpret_cast<vl::Table*>(m_table)))
#define s_reading2 (*std::launder(reinterpret_cast<vl2::Reading2*>(m_reading2)))
#define s_config2 (*std::launder(reinterpret_cast<vl2::Config2*>(m_config2)))

template <typename S>
void from_str(vl_str* dst, const S& s) {
    size_t n = s.size() < VL_STR ? s.size() : VL_STR;
    std::memcpy(dst->s, s.data(), n);
    dst->len = static_cast<uint8_t>(n);
}
::roo::string_view sv(const vl_str& s) { return ::roo::string_view(s.s, s.len); }

int load(unsigned msg, const vl_values* v) {
    switch (msg) {
    case VL_READING: {
        const vl_reading& r = v->reading;
        s_reading.Clear();
        s_reading.set_temp(r.temp); s_reading.set_delta(r.delta); s_reading.set_uptime(r.uptime);
        s_reading.set_serial(r.serial); s_reading.set_gain(r.gain); s_reading.set_offset(r.offset);
        s_reading.set_ok(r.ok); s_reading.set_mode(static_cast<vl::Mode>(r.mode));
        return 0;
    }
    case VL_CONFIG: {
        const vl_config& c = v->config;
        s_config.Clear();
        s_config.set_name(sv(c.name)); s_config.set_key(sv(c.key));
        for (unsigned i = 0; i < c.n_levels; i++) s_config.add_levels(c.levels[i]);
        for (unsigned i = 0; i < c.n_points; i++) { vl::Point p; p.set_x(c.points[i].x); p.set_y(c.points[i].y); s_config.add_points(p); }
        return 0;
    }
    case VL_NESTED: {
        const vl_nested& n = v->nested;
        s_nested.Clear();
        if (n.has_middle) {
            vl::Middle* m = s_nested.mutable_middle();
            if (n.has_inner) { vl::Inner* in = m->mutable_inner(); in->set_id(n.inner_id); in->set_tag(sv(n.tag)); }
            m->set_count(n.count);
        }
        s_nested.set_stamp(n.stamp);
        return 0;
    }
    case VL_CHOICE: {
        const vl_choice& c = v->choice;
        s_choice.Clear();
        if (c.which == 1) s_choice.set_number(c.number);
        else if (c.which == 2) s_choice.set_text(sv(c.text));
        else if (c.which == 3) { vl::Point* p = s_choice.mutable_point(); p->set_x(c.point.x); p->set_y(c.point.y); }
        return 0;
    }
    case VL_TABLE: {
        const vl_table& t = v->table;
        s_table.Clear();
        for (unsigned i = 0; i < t.n; i++) {
            vl::Table_EntriesEntry e; e.set_key(t.e[i].key); e.set_value(sv(t.e[i].value));
            if (!s_table.try_insert_entries(e)) return 1;
        }
        return 0;
    }
    case VL_READING2: {
        const vl_reading2& r = v->reading2;
        s_reading2.Clear();
        s_reading2.set_temp(r.temp);
        if (r.delta != -7) s_reading2.set_delta(r.delta);
        if (r.has_uptime) s_reading2.set_uptime(r.uptime);
        s_reading2.set_serial(r.serial);
        if (!r.ok) s_reading2.set_ok(false);
        return 0;
    }
    case VL_CONFIG2: {
        const vl_config2& c = v->config2;
        s_config2.Clear();
        s_config2.set_name(sv(c.name));
        if (c.has_key) s_config2.set_key(sv(c.key));
        for (unsigned i = 0; i < c.n_levels; i++) s_config2.add_levels(c.levels[i]);
        return 0;
    }
    }
    return 1;
}

template <typename M>
int enc(const M& m, uint8_t* out, size_t cap, size_t* len) {
    size_t written = 0;
    ::roo_pb::Status st = ::roo_pb::Serialize(m, out, cap, written);
    *len = written;
    return static_cast<int>(st);
}
template <typename M>
int dec(M& m, const uint8_t* in, size_t len) {
    return static_cast<int>(::roo_pb::Parse(in, len, m));
}

int encode(unsigned msg, uint8_t* out, size_t cap, size_t* len) {
    switch (msg) {
    case VL_READING: return enc(s_reading, out, cap, len);
    case VL_CONFIG: return enc(s_config, out, cap, len);
    case VL_NESTED: return enc(s_nested, out, cap, len);
    case VL_CHOICE: return enc(s_choice, out, cap, len);
    case VL_TABLE: return enc(s_table, out, cap, len);
    case VL_READING2: return enc(s_reading2, out, cap, len);
    case VL_CONFIG2: return enc(s_config2, out, cap, len);
    }
    return 1;
}

int decode(unsigned msg, const uint8_t* in, size_t len) {
    switch (msg) {
    case VL_READING: return dec(s_reading, in, len);
    case VL_CONFIG: return dec(s_config, in, len);
    case VL_NESTED: return dec(s_nested, in, len);
    case VL_CHOICE: return dec(s_choice, in, len);
    case VL_TABLE: return dec(s_table, in, len);
    case VL_READING2: return dec(s_reading2, in, len);
    case VL_CONFIG2: return dec(s_config2, in, len);
    }
    return 1;
}

void read_all(unsigned msg, vl_values* v) {
    std::memset(v, 0, sizeof *v);
    switch (msg) {
    case VL_READING: {
        vl_reading& r = v->reading;
        r.temp = s_reading.temp(); r.delta = s_reading.delta(); r.uptime = s_reading.uptime(); r.serial = s_reading.serial();
        r.gain = s_reading.gain(); r.offset = s_reading.offset(); r.ok = s_reading.ok(); r.mode = static_cast<int32_t>(s_reading.mode());
        break;
    }
    case VL_CONFIG: {
        vl_config& c = v->config;
        from_str(&c.name, s_config.name()); from_str(&c.key, s_config.key());
        c.n_levels = static_cast<uint8_t>(s_config.levels_size());
        for (unsigned i = 0; i < c.n_levels && i < VL_LEVELS; i++) c.levels[i] = s_config.levels(i);
        c.n_points = static_cast<uint8_t>(s_config.points_size());
        for (unsigned i = 0; i < c.n_points && i < VL_POINTS; i++) c.points[i] = vl_point{ s_config.points(i).x(), s_config.points(i).y() };
        break;
    }
    case VL_NESTED: {
        vl_nested& n = v->nested;
        n.has_middle = s_nested.has_middle();
        n.has_inner = s_nested.middle().has_inner();
        n.inner_id = s_nested.middle().inner().id();
        from_str(&n.tag, s_nested.middle().inner().tag());
        n.count = s_nested.middle().count();
        n.stamp = s_nested.stamp();
        break;
    }
    case VL_CHOICE: {
        vl_choice& c = v->choice;
        if (s_choice.has_number()) { c.which = 1; c.number = s_choice.number(); }
        else if (s_choice.has_text()) { c.which = 2; from_str(&c.text, s_choice.text()); }
        else if (s_choice.has_point()) { c.which = 3; c.point = vl_point{ s_choice.point().x(), s_choice.point().y() }; }
        break;
    }
    case VL_TABLE: {
        vl_table& t = v->table;
        t.n = static_cast<uint8_t>(s_table.entries_size());
        for (unsigned i = 0; i < t.n && i < VL_ENTRIES; i++) { t.e[i].key = s_table.entries(i).key(); from_str(&t.e[i].value, s_table.entries(i).value()); }
        break;
    }
    case VL_READING2: {
        vl_reading2& r = v->reading2;
        r.temp = s_reading2.temp(); r.delta = s_reading2.delta();
        r.has_uptime = s_reading2.has_uptime(); r.uptime = s_reading2.uptime();
        r.serial = s_reading2.serial(); r.ok = s_reading2.ok();
        break;
    }
    case VL_CONFIG2: {
        vl_config2& c = v->config2;
        from_str(&c.name, s_config2.name());
        c.has_key = s_config2.has_key(); from_str(&c.key, s_config2.key());
        c.n_levels = static_cast<uint8_t>(s_config2.levels_size());
        for (unsigned i = 0; i < c.n_levels && i < VL_LEVELS; i++) c.levels[i] = s_config2.levels(i);
        break;
    }
    }
}

}  // namespace

extern "C" const pb_codec pb_roo_pb = { "roo_pb 1.0.0 (C++17)", VL_ALL, load, encode, decode, read_all };  // the images of the 1.0.1 series (2026-12-03) still carry "1.0.0" here; the library built is the 1.0.1 pin (libs.lock, the image ledger); corrected with the next series of this configuration (../NEXT-SERIES.md)
