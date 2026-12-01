"""Write the board's inputs (vectors.h) as C: host/cases.py's valid, accept, malformed and capacity sets, the read check,
and the timed value set of each message (TIMED below), from the reference (Python protobuf 7.36.1, upb, with the _pb2
modules of gen/gen-all.sh). Runs inside the toolchain image, python3 -I, offline. Each case carries the boards'
checksum (bsum(), bsum.c's) and, for the host only, that of cases.py's text() (values.c vl_checksum) and its values.

Usage: python3 -I bench/vectors.py GEN_PY OUT.c
"""
import importlib.util
import math
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GEN, OUT = sys.argv[1], sys.argv[2]
sys.argv = [os.path.join(HERE, "../host/cases.py"), GEN, "-"]   # cases.py reads its GEN_DIR at import; no harness is run
spec = importlib.util.spec_from_file_location("cases", sys.argv[0])
cs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cs)

R, C, N, CH, T, R2, C2 = range(7)
MEMBER = ["reading", "config", "nested", "choice", "table", "reading2", "config2"]
CTYPE = ["vl_reading", "vl_config", "vl_nested", "vl_choice", "vl_table", "vl_reading2", "vl_config2"]


def timed():
    """One value set per message for the cycles and the stack: every field set, typical sizes (the method page states
    them): M1 all eight fields; M2 a 9-byte name, a 16-byte key, 8 levels of 1 to 3 bytes, 2 points; M3 both nested
    levels; M4 the string member; M5 4 entries; M1b and M2b (proto2) every field."""
    P = cs.vl_pb2.Point
    t = cs.vl_table_pb2.Table()
    for k, s in ((1, "one"), (2, "two"), (3, "three"), (300, "three hundred")):
        t.entries[k] = s
    return [(R, cs.vl_pb2.Reading(temp=215, delta=-3, uptime=86400, serial=0x12345678, gain=1.25, offset=-0.5, ok=True,
                                  mode=1)),
            (C, cs.vl_pb2.Config(name="sensor-07", key=bytes(range(16)), levels=[1, 2, 3, 100, 1000, 100000, 7, 8],
                                 points=[P(x=1, y=2), P(x=-3, y=4)])),
            (N, cs.vl_pb2.Nested(middle=cs.vl_pb2.Middle(inner=cs.vl_pb2.Inner(id=7, tag="node"), count=3),
                                 stamp=1700000000000)),
            (CH, cs.vl_pb2.Choice(text="status-ok")),
            (T, t),
            (R2, cs.vl2_pb2.Reading2(temp=21, delta=-1, uptime=3600, serial=42, ok=True)),
            (C2, cs.vl2_pb2.Config2(name="cfg", key=b"k1", levels=[1, 2, 3]))]


def fnv(s):
    return fnvb(s.encode())


def fnvb(data):
    h = 2166136261
    for b in data:
        h = ((h ^ b) * 16777619) & 0xFFFFFFFF
    return h


def bsum(msg, m):
    """bsum.c vl_bsum, from the reference's message: the fields the canonical text prints, as fixed-width bytes."""
    o = bytearray([msg])
    u8 = lambda x: o.append(x & 0xFF)
    u32 = lambda x: o.extend(struct.pack("<I", x & 0xFFFFFFFF))
    u64 = lambda x: o.extend(struct.pack("<Q", x & 0xFFFFFFFFFFFFFFFF))

    def st(b):
        u8(len(b)); o.extend(b)
    if msg == R:
        u32(m.temp); u32(m.delta); u64(m.uptime); u32(m.serial)
        o.extend(struct.pack("<f", m.gain)); o.extend(struct.pack("<d", m.offset)); u8(int(m.ok)); u32(int(m.mode))
    elif msg == C:
        st(m.name.encode()); st(m.key)
        u8(len(m.levels)); [u32(x) for x in m.levels]
        u8(len(m.points)); [(u32(p.x), u32(p.y)) for p in m.points]
    elif msg == N:
        hm = m.HasField("middle")
        u8(int(hm))
        if hm:
            hi = m.middle.HasField("inner")
            u8(int(hi))
            if hi:
                u32(m.middle.inner.id); st(m.middle.inner.tag.encode())
            u32(m.middle.count)
        u64(m.stamp)
    elif msg == CH:
        w = {None: 0, "number": 1, "text": 2, "point": 3}[m.WhichOneof("value")]
        u8(w)
        if w == 1:
            u32(m.number)
        elif w == 2:
            st(m.text.encode())
        elif w == 3:
            u32(m.point.x); u32(m.point.y)
    elif msg == T:
        for k in sorted(m.entries):
            u8(1); u32(k); st(m.entries[k].encode())
        u8(0)
    elif msg == R2:
        u32(m.temp); u32(m.delta)
        hu = m.HasField("uptime")
        u8(int(hu))
        if hu:
            u64(m.uptime)
        u32(m.serial); u8(int(m.ok))
    elif msg == C2:
        st(m.name.encode())
        hk = m.HasField("key")
        u8(int(hk))
        if hk:
            st(m.key)
        u8(len(m.levels)); [u32(x) for x in m.levels]
    else:
        raise ValueError(msg)
    return fnvb(bytes(o))


def cbytes(b):
    return "{" + ", ".join(f"0x{x:02x}" for x in b) + "}" if b else "{0}"


def cstr(b):
    assert len(b) <= 32, b
    return f"{{ {len(b)}, {{{', '.join(str(x) for x in b)}}} }}" if b else "{ 0, {0} }"


def cfloat(x, single):
    if math.isinf(x):
        return ("-" if x < 0 else "") + ("__builtin_inff()" if single else "__builtin_inf()")
    assert not math.isnan(x)
    return x.hex() + ("f" if single else "")


def cvalues(msg, m):
    """The C initializer of the canonical member for message msg (values.h, field for field)."""
    if msg == R:
        g = struct.unpack("<f", struct.pack("<f", m.gain))[0]
        return (f"{{ {m.temp}, {m.delta}, {m.uptime}ull, {m.serial}u, {cfloat(g, True)}, {cfloat(m.offset, False)}, "
                f"{int(m.ok)}, {int(m.mode)} }}")
    if msg == C:
        lv = list(m.levels) + [0] * (16 - len(m.levels))
        pts = [f"{{ {p.x}, {p.y} }}" for p in m.points] + ["{ 0, 0 }"] * (4 - len(m.points))
        return (f"{{ {cstr(m.name.encode())}, {cstr(m.key)}, {len(m.levels)}, {{{', '.join(f'{x}u' for x in lv)}}}, "
                f"{len(m.points)}, {{{', '.join(pts)}}} }}")
    if msg == N:
        hm = m.HasField("middle")
        hi = hm and m.middle.HasField("inner")
        iid = m.middle.inner.id if hi else 0
        tag = m.middle.inner.tag.encode() if hi else b""
        cnt = m.middle.count if hm else 0
        stamp = "(-9223372036854775807ll - 1)" if m.stamp == -2**63 else f"{m.stamp}ll"
        return f"{{ {int(hm)}, {int(hi)}, {iid}u, {cstr(tag)}, {cnt}u, {stamp} }}"
    if msg == CH:
        w = m.WhichOneof("value")
        which = {None: 0, "number": 1, "text": 2, "point": 3}[w]
        num = m.number if w == "number" else 0
        txt = m.text.encode() if w == "text" else b""
        pt = f"{{ {m.point.x}, {m.point.y} }}" if w == "point" else "{ 0, 0 }"
        return f"{{ {which}, {num}u, {cstr(txt)}, {pt} }}"
    if msg == T:
        ks = sorted(m.entries)
        es = [f"{{ {k}u, {cstr(m.entries[k].encode())} }}" for k in ks] + ["{ 0, { 0, {0} } }"] * (8 - len(ks))
        return f"{{ {len(ks)}, {{{', '.join(es)}}} }}"
    if msg == R2:
        hu = m.HasField("uptime")
        return f"{{ {m.temp}, {m.delta}, {int(hu)}, {m.uptime if hu else 0}ull, {m.serial}u, {int(m.ok)} }}"
    if msg == C2:
        hk = m.HasField("key")
        lv = list(m.levels) + [0] * (16 - len(m.levels))
        return (f"{{ {cstr(m.name.encode())}, {int(hk)}, {cstr(m.key if hk else b'')}, {len(m.levels)}, "
                f"{{{', '.join(f'{x}u' for x in lv)}}} }}")
    raise ValueError(msg)


def main():
    out = ["/* Written by bench/vectors.py from the reference and host/cases.py; never committed. */",
           '#include "vectors.h"', ""]
    sets = {}

    def emit(set_name, cases):
        rows = []
        for i, (msg, data, m) in enumerate(cases):
            bn = f"{set_name}_b{i}"
            out.append(f"static const uint8_t {bn}[] = {cbytes(data)};")
            vn = "0"
            if m is not None:
                vn = f"&{set_name}_v{i}"
                out.append("#ifndef VL_BOARD")
                out.append(f"static const {CTYPE[msg]} {set_name}_v{i} = {cvalues(msg, m)};")
                out.append("#endif")
            s = t = 0
            if not cs.refused_by_reference(msg, data):
                ref = cs.parse(msg, data)
                t = fnv(cs.text(msg, ref))
                # bsum's canonical form holds at most VL_STR bytes, VL_LEVELS levels, VL_POINTS points; past them (the
                # capacity set) the board compares no checksum, only whether the library refuses
                s = bsum(msg, ref) if set_name != "vl_capacity" else 0
            rows.append(f"    {{ {msg}, {len(data)}, {bn}, 0x{s:08x}u,\n#ifndef VL_BOARD\n      0x{t:08x}u, {vn}\n#endif\n    }},")
        sets[set_name] = rows

    valid = [(msg, m.SerializeToString(), m) for msg, m in cs.valid()]
    for msg, data, m in valid:   # the canonical form holds what the reference reads back (the C struct mirrors it)
        assert cs.text(msg, cs.parse(msg, data)) == cs.text(msg, m)
    emit("vl_valid", valid)
    emit("vl_accept", [(msg, data, None) for _n, msg, data in cs.accept()])
    mal = [(msg, data, None) for _n, msg, data in cs.malformed()]
    for msg, data, _ in mal:
        assert cs.refused_by_reference(msg, data)
    emit("vl_malformed", mal)
    emit("vl_capacity", [(msg, data, None) for _n, msg, data in cs.capacity()])
    emit("vl_timed", [(msg, m.SerializeToString(), m) for msg, m in timed()])
    for name, rows in sets.items():
        out.append(f"const vl_case {name}[] = {{")
        out += rows
        out.append("};")
        out.append(f"const uint16_t {name.replace('vl_', 'vl_n_')} = {len(rows)};")
    # the read check: name = 1, its length 3 + VL_MARKER_LEN with 3 bytes present; the reference refuses it
    rc = cs.key(1, 2) + cs.v(3 + 8) + b"abc"
    assert cs.refused_by_reference(C, rc)
    out.append(f"static const uint8_t vl_readcheck_b[] = {cbytes(rc)};")
    out.append(f"const vl_case vl_readcheck = {{ {C}, {len(rc)}, vl_readcheck_b, 0,\n#ifndef VL_BOARD\n 0, 0\n#endif\n}};")
    out.append("const uint16_t vl_member_size[VL_NMSG] = { " + ", ".join(f"sizeof({t})" for t in CTYPE) + " };")
    with open(OUT, "w") as fh:
        fh.write("\n".join(out) + "\n")
    print(f"vectors: {len(sets['vl_valid'])} valid, {len(sets['vl_accept'])} accept, {len(sets['vl_malformed'])} "
          f"malformed, {len(sets['vl_capacity'])} capacity, {len(sets['vl_timed'])} timed, {OUT}")


if __name__ == "__main__":
    main()
