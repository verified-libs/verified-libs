"""The host tests of the Protocol Buffers kind (lab/plans/2026-11-29-protobuf-kind.md, section 4, step A), judged against
the reference: Python protobuf 7.36.1 (upb), with _pb2 modules made by the image's protoc. Runs in the toolchain image,
python3 -I, offline. For each library harness (host/harness.c built with its adapter):

  valid       every value set of every message the library claims: the reference's bytes decoded by the library give
              the reference's values (differential decode); the values encoded by the library and decoded by the
              reference give the same values (differential encode); the library's bytes decoded by the library give
              them again (round trip). Byte equality with the reference is judged only where a library claims it
              (--wire-identical), otherwise reported.
  accept      what the format requires every parser to accept (fields out of order, a singular field twice, also with
              the last value 0, packed and unpacked and mixed, unknown fields, an overlong varint, an embedded
              message twice): what the library
              decodes, against the reference's values for the same bytes
  malformed   inputs that are not valid protobuf (the reference refuses each; a truncation counts only where it cuts a
              field, as one at a field boundary is a shorter valid message): whether the library refused (ERR) or
              accepted (OK) each
  capacity    valid protobuf beyond the set's sizes (a 33-byte string, 17 levels, 5 points, 9 entries): what the
              library does, refused or accepted, judged against its own documentation (lab/plans, section 4)

Usage: python3 -I host/cases.py GEN_DIR HARNESS [--wire-identical] [--json OUT]
       python3 -I host/cases.py GEN_DIR --seeds DIR   (no harness: every input of the four sets into DIR/<message>/,
                                                     one file each, named by its sha256: the fuzzing seeds)
  GEN_DIR: where protoc --python_out put vl_pb2.py, vl_table_pb2.py and vl2_pb2.py
Prints one line per check and a summary; writes the results as JSON with --json. Exit 0 if no judged check failed.
"""
import json
import struct
import subprocess
import sys

GEN, HARNESS = sys.argv[1], sys.argv[2]
WIRE = "--wire-identical" in sys.argv
OUT = sys.argv[sys.argv.index("--json") + 1] if "--json" in sys.argv else None
SEEDS = sys.argv[sys.argv.index("--seeds") + 1] if "--seeds" in sys.argv else None
sys.path.insert(0, GEN)
import vl_pb2        # noqa: E402
import vl_table_pb2  # noqa: E402
import vl2_pb2       # noqa: E402

READING, CONFIG, NESTED, CHOICE, TABLE, READING2, CONFIG2 = range(7)
NAMES = ["reading", "config", "nested", "choice", "table", "reading2", "config2"]
CLS = [vl_pb2.Reading, vl_pb2.Config, vl_pb2.Nested, vl_pb2.Choice, vl_table_pb2.Table, vl2_pb2.Reading2, vl2_pb2.Config2]


# ---- the canonical text, as values.c writes it ----
def hx(b):
    return "<" + bytes(b).hex() + ">"


def text(msg, m):
    if msg == READING:
        g = struct.unpack("<I", struct.pack("<f", m.gain))[0]
        o = struct.unpack("<Q", struct.pack("<d", m.offset))[0]
        return (f"reading temp={m.temp} delta={m.delta} uptime={m.uptime} serial={m.serial} gain={g:08x} "
                f"offset={o:016x} ok={int(m.ok)} mode={int(m.mode)}")
    if msg == CONFIG:
        pts = ",".join(f"({p.x},{p.y})" for p in m.points)
        return (f"config name={hx(m.name.encode())} key={hx(m.key)} levels=[{','.join(str(x) for x in m.levels)}] "
                f"points=[{pts}]")
    if msg == NESTED:
        if not m.HasField("middle"):
            mid = "-"
        else:
            inner = (f"{{id={m.middle.inner.id} tag={hx(m.middle.inner.tag.encode())}}}" if m.middle.HasField("inner") else "-")
            mid = f"{{inner={inner} count={m.middle.count}}}"
        return f"nested middle={mid} stamp={m.stamp}"
    if msg == CHOICE:
        w = m.WhichOneof("value")
        if w == "number":
            return f"choice number={m.number}"
        if w == "text":
            return f"choice text={hx(m.text.encode())}"
        if w == "point":
            return f"choice point=({m.point.x},{m.point.y})"
        return "choice -"
    if msg == TABLE:
        return "table entries=[" + ",".join(f"{k}:{hx(m.entries[k].encode())}" for k in sorted(m.entries)) + "]"
    if msg == READING2:
        up = str(m.uptime) if m.HasField("uptime") else "-"
        return f"reading2 temp={m.temp} delta={m.delta} uptime={up} serial={m.serial} ok={int(m.ok)}"
    if msg == CONFIG2:
        key = hx(m.key) if m.HasField("key") else "-"
        return f"config2 name={hx(m.name.encode())} key={key} levels=[{','.join(str(x) for x in m.levels)}]"
    raise ValueError(msg)


def parse(msg, data):
    m = CLS[msg]()
    m.ParseFromString(data)
    return m


# ---- the value sets (each within the set's sizes) ----
def valid():
    V = []
    R = vl_pb2.Reading
    for kw in ({}, dict(temp=-1), dict(temp=-2147483648, delta=-2147483648, uptime=2**64 - 1, serial=2**32 - 1,
                                         gain=-1.5, offset=1e300, ok=True, mode=2),
               dict(temp=2147483647, delta=2147483647, uptime=1, serial=1, gain=float("inf"), offset=-0.0, ok=True, mode=1),
               dict(temp=150, delta=-64, uptime=300, gain=3.25, offset=2.5),
               # float and double with the sign bit set and a zero value: written by the format (the proto3 guide's
               # default values), the only floating fields of the set (singular, in M1)
               dict(gain=-0.0), dict(offset=-0.0), dict(gain=-0.0, offset=-0.0)):
        V.append((READING, R(**kw)))
    C = vl_pb2.Config
    P = vl_pb2.Point
    V.append((CONFIG, C()))
    V.append((CONFIG, C(name="a", key=b"\x00", levels=[0], points=[P()])))
    V.append((CONFIG, C(name="x" * 32, key=bytes(range(32)), levels=list(range(2**32 - 16, 2**32)),
                        points=[P(x=-1, y=1), P(x=2**31 - 1, y=-2**31), P(), P(x=5)])))
    V.append((CONFIG, C(name="héllo €\U0001f600", levels=[1, 128, 16384])))
    N = vl_pb2.Nested
    M = vl_pb2.Middle
    I = vl_pb2.Inner
    V.append((NESTED, N()))
    V.append((NESTED, N(stamp=-1)))
    V.append((NESTED, N(middle=M())))
    V.append((NESTED, N(middle=M(inner=I()))))
    V.append((NESTED, N(middle=M(inner=I(id=7, tag="t" * 32), count=3), stamp=2**63 - 1)))
    V.append((NESTED, N(middle=M(count=1), stamp=-2**63)))
    Ch = vl_pb2.Choice
    V.append((CHOICE, Ch()))
    V.append((CHOICE, Ch(number=0)))
    V.append((CHOICE, Ch(number=2**32 - 1)))
    V.append((CHOICE, Ch(text="")))
    V.append((CHOICE, Ch(text="z" * 32)))
    V.append((CHOICE, Ch(point=P())))
    V.append((CHOICE, Ch(point=P(x=-3, y=4))))
    T = vl_table_pb2.Table
    V.append((TABLE, T()))
    t = T(); t.entries[0] = ""; V.append((TABLE, t))
    t = T()
    for k in (5, 1, 2**32 - 1, 300, 7, 8, 9, 10):
        t.entries[k] = f"v{k}"[:32]
    V.append((TABLE, t))
    t = T(); t.entries[42] = "w" * 32; V.append((TABLE, t))
    R2 = vl2_pb2.Reading2
    V.append((READING2, R2(temp=0, serial=0)))
    V.append((READING2, R2(temp=-5, delta=-7, uptime=0, serial=9, ok=False)))
    V.append((READING2, R2(temp=1, delta=3, serial=2, ok=True)))
    C2 = vl2_pb2.Config2
    V.append((CONFIG2, C2(name="")))
    V.append((CONFIG2, C2(name="n", key=b"", levels=[3, 2, 1])))
    return V


# ---- what every parser must accept: (name, msg, bytes); the expected values are the reference's for those bytes ----
def v(n):
    out = bytearray()
    while n >= 0x80:
        out.append(n & 0x7f | 0x80)
        n >>= 7
    out.append(n)
    return bytes(out)


def key(f, wt):
    return v(f << 3 | wt)


def ld(f, b):
    return key(f, 2) + v(len(b)) + b


def accept():
    A = []
    A.append(("fields out of order", READING, key(8, 0) + v(1) + key(1, 0) + v(5) + key(3, 0) + v(9)))
    A.append(("a singular field twice: the last wins", READING, key(1, 0) + v(5) + key(1, 0) + v(6)))
    # added 2026-11-30, after step A's first run (the reviewer): the last value 0, for each scalar wire form of M1.
    # protobuf.dev/programming-guides/encoding/, "Last One Wins": "For numeric types and strings, if the same field
    # appears multiple times, the parser accepts the last value it sees."
    A.append(("int32 twice, the last 0: the last wins", READING, key(1, 0) + v(5) + key(1, 0) + v(0)))
    A.append(("sint32 twice, the last 0: the last wins", READING, key(2, 0) + v(10) + key(2, 0) + v(0)))
    A.append(("uint64 twice, the last 0: the last wins", READING, key(3, 0) + v(7) + key(3, 0) + v(0)))
    A.append(("fixed32 twice, the last 0: the last wins", READING, key(4, 5) + struct.pack("<I", 7) + key(4, 5) + struct.pack("<I", 0)))
    A.append(("float twice, the last 0: the last wins", READING, key(5, 5) + struct.pack("<f", 1.0) + key(5, 5) + struct.pack("<f", 0.0)))
    A.append(("double twice, the last 0: the last wins", READING, key(6, 1) + struct.pack("<d", 2.0) + key(6, 1) + struct.pack("<d", 0.0)))
    A.append(("a repeated scalar unpacked", CONFIG, key(3, 0) + v(1) + key(3, 0) + v(2)))
    A.append(("a repeated scalar packed and unpacked, mixed", CONFIG, ld(3, v(1) + v(2)) + key(3, 0) + v(3) + ld(3, v(4))))
    A.append(("an unknown varint field", READING, key(9, 0) + v(77) + key(1, 0) + v(2)))
    A.append(("an unknown fixed64 field", READING, key(15, 1) + b"\x01" * 8 + key(1, 0) + v(2)))
    A.append(("an unknown length-delimited field", READING, ld(20, b"abc") + key(1, 0) + v(2)))
    A.append(("an unknown fixed32 field", READING, key(1000, 5) + b"\x02" * 4 + key(1, 0) + v(2)))
    A.append(("an overlong varint (10 bytes, value 1)", READING, key(3, 0) + b"\x81" + b"\x80" * 8 + b"\x00"))
    A.append(("an embedded message twice: merged", NESTED, ld(1, key(2, 0) + v(3)) + ld(1, ld(1, key(1, 0) + v(4)))))
    A.append(("a oneof member twice: the last wins", CHOICE, key(1, 0) + v(5) + ld(2, b"x")))
    A.append(("a map key twice: the last wins", TABLE, ld(1, key(1, 0) + v(3) + ld(2, b"a")) + ld(1, key(1, 0) + v(3) + ld(2, b"b"))))
    A.append(("an empty input", READING, b""))
    A.append(("a negative int32 as 5 bytes (truncated sign extension)", READING, key(1, 0) + b"\xff\xff\xff\xff\x0f"))
    return A


def refused_by_reference(msg, data):
    try:
        parse(msg, data)
    except Exception:
        return True
    return False


# ---- inputs that are not valid protobuf: (name, msg, bytes); each one the reference refuses ----
def malformed():
    X = []
    for msg, m in ((READING, CLS[READING](temp=-2, uptime=2**40, serial=7, gain=1.0, offset=2.0, ok=True, mode=1)),
                   (CONFIG, CLS[CONFIG](name="abc", key=b"k", levels=[1, 300], points=[vl_pb2.Point(x=1, y=2)])),
                   (NESTED, CLS[NESTED](middle=vl_pb2.Middle(inner=vl_pb2.Inner(id=7, tag="t"), count=3), stamp=5))):
        whole = m.SerializeToString()
        for k in range(1, len(whole)):
            if refused_by_reference(msg, whole[:k]):   # a cut inside a field; one at a boundary is a valid message
                X.append((f"{NAMES[msg]} truncated to {k} of {len(whole)} bytes", msg, whole[:k]))
    X.append(("a length past the input", CONFIG, key(1, 2) + v(40) + b"abcdefgh"))
    X.append(("an 11-byte varint", READING, key(3, 0) + b"\x80" * 10 + b"\x01"))
    X.append(("field number 0", READING, key(0, 0) + v(1)))
    X.append(("field number 2^29 (above the largest)", READING, v((2**29) << 3 | 0) + v(1)))
    X.append(("wire type 6", READING, key(1, 6) + v(1)))
    X.append(("wire type 7", READING, key(1, 7) + v(1)))
    X.append(("invalid UTF-8 in a proto3 string", CONFIG, ld(1, b"\xff\xfe")))
    X.append(("a lone surrogate in a proto3 string (UTF-8 of U+D800)", CONFIG, ld(1, b"\xed\xa0\x80")))
    X.append(("a truncated nested message", NESTED, key(1, 2) + v(5) + key(2, 0)))
    X.append(("a group start (wire type 3)", READING, key(1, 3)))
    for name, msg, data in X:
        assert refused_by_reference(msg, data), f"not malformed for the reference: {name}"
    return X


# ---- valid protobuf beyond the set's sizes: (name, msg, bytes); the reference accepts each ----
def capacity():
    X = [("a string past its capacity (33 bytes)", CONFIG, ld(1, b"s" * 33)),
         ("bytes past their capacity (33)", CONFIG, ld(2, b"\x01" * 33)),
         ("17 levels (capacity 16)", CONFIG, ld(3, b"".join(v(i) for i in range(17)))),
         ("5 points (capacity 4)", CONFIG, b"".join(ld(4, key(1, 0) + v(i)) for i in range(5))),
         ("9 map entries (capacity 8)", TABLE, b"".join(ld(1, key(1, 0) + v(i) + ld(2, b"v")) for i in range(9))),
         ("a nested tag past its capacity (33 bytes)", NESTED, ld(1, ld(1, ld(2, b"t" * 33))))]
    for name, msg, data in X:
        assert not refused_by_reference(msg, data), f"refused by the reference: {name}"
    return X


def run(mode, cases):
    inp = "".join(f"{msg} {data.hex()}\n" for msg, data in cases)
    p = subprocess.run([HARNESS, mode], input=inp, capture_output=True, text=True, timeout=600)
    out = p.stdout.splitlines()
    if p.returncode or len(out) != len(cases):
        return None, (p.returncode, p.stderr)
    return out, None


def stopped(results, part, err, cases, done):
    """The harness stopped before the end of a part (a sanitizer's report, a crash): recorded, with the case it stopped
    at (the first without an answer) and the report's first line. For a control this is its catch; for a library it is
    a finding for lab/drafts and the reviewer first."""
    code, tail = err
    report = next((ln.strip() for ln in tail.splitlines() if "ERROR:" in ln or "runtime error" in ln), tail.strip()[-200:])
    at = cases[done][0] if done < len(cases) else "(after the last case)"
    results["stopped"].append({"part": part, "exit": code, "at_case": at, "report": report})
    print(f"STOPPED in {part} at {at!r}: {report}")


def write_seeds(d):
    import hashlib
    import os
    n = 0
    for msg, data in ([(m, x.SerializeToString()) for m, x in valid()] + [(m, x) for _, m, x in accept()]
                      + [(m, x) for _, m, x in malformed()] + [(m, x) for _, m, x in capacity()]):
        sub = os.path.join(d, NAMES[msg])
        os.makedirs(sub, exist_ok=True)
        with open(os.path.join(sub, hashlib.sha256(data).hexdigest()), "wb") as fh:
            fh.write(data)
        n += 1
    print(f"{n} inputs written to {d} (one directory per message)")
    return 0


def main():
    if SEEDS:
        return write_seeds(SEEDS)
    results = {"valid": [], "accept": [], "malformed": [], "stopped": [], "summary": {}}
    fails = 0
    V = valid()
    dec, err = run("decode", [(m, x.SerializeToString()) for m, x in V])
    if dec is None:
        print("the harness stopped (decode):", err)
        return 2
    enc, err = run("encode", [(m, x.SerializeToString()) for m, x in V])
    if enc is None:
        print("the harness stopped (encode):", err)
        return 2
    own = [(m, bytes.fromhex(e[3:])) for (m, _), e in zip(V, enc) if e.startswith("OK ")]
    rt, err = run("decode", own) if own else ([], None)
    if rt is None:
        print("the harness stopped (round trip):", err)
        return 2
    rti = iter(rt)
    for (msg, ref), d, e in zip(V, dec, enc):
        want = text(msg, ref)
        r = {"msg": NAMES[msg], "values": want}
        if d == "SKIP":
            r["result"] = "not claimed"
            results["valid"].append(r)
            continue
        r["decode"] = "same" if d == "OK " + want else d
        if e.startswith("OK "):
            mine = bytes.fromhex(e[3:])
            try:
                back = text(msg, parse(msg, mine))
            except Exception as ex:   # the reference cannot parse the library's bytes
                back = f"reference refused: {ex}"
            r["encode"] = "same" if back == want else back
            r["bytes"] = "identical" if mine == ref.SerializeToString() else f"differ ({len(mine)} vs {len(ref.SerializeToString())} bytes)"
            r2 = next(rti)
            r["round_trip"] = "same" if r2 == "OK " + want else r2
        else:
            r["encode"] = e
        bad = [k for k in ("decode", "encode", "round_trip") if r.get(k, "same") != "same"]
        if WIRE and r.get("bytes", "identical") != "identical":
            bad.append("bytes")
        r["result"] = "FAIL: " + ", ".join(bad) if bad else "pass"
        fails += bool(bad)
        results["valid"].append(r)
        print(f"valid {NAMES[msg]:8} {r['result']:20} {want[:90]}")
    A = accept()
    acc, err = run("decode", [(m, x) for _, m, x in A])
    if acc is None:
        p = subprocess.run([HARNESS, "decode"], input="".join(f"{m} {x.hex()}\n" for _, m, x in A),
                           capture_output=True, text=True, timeout=600)
        acc = p.stdout.splitlines()
        stopped(results, "accept", err, A, len(acc))
    for (name, msg, data), d in zip(A, acc or []):
        want = "OK " + text(msg, parse(msg, data))
        r = {"case": name, "msg": NAMES[msg], "reference": want[3:], "library": d,
             "result": "not claimed" if d == "SKIP" else ("same" if d == want else "differs")}
        results["accept"].append(r)
        print(f"accept {r['result']:11} {name}")
    X = malformed()
    mal, err = run("decode", [(m, x) for _, m, x in X])
    if mal is None:
        p = subprocess.run([HARNESS, "decode"], input="".join(f"{m} {x.hex()}\n" for _, m, x in X),
                           capture_output=True, text=True, timeout=600)
        mal = p.stdout.splitlines()
        stopped(results, "malformed", err, X, len(mal))
    for (name, msg, data), d in zip(X, mal or []):
        r = {"case": name, "msg": NAMES[msg], "library": d,
             "result": "not claimed" if d == "SKIP" else ("refused" if d.startswith("ERR") else "accepted")}
        results["malformed"].append(r)
        print(f"malformed {r['result']:11} {name}")
    results["capacity"] = []
    C = capacity()
    cap, err = run("decode", [(m, x) for _, m, x in C])
    if cap is None:
        p = subprocess.run([HARNESS, "decode"], input="".join(f"{m} {x.hex()}\n" for _, m, x in C),
                           capture_output=True, text=True, timeout=600)
        cap = p.stdout.splitlines()
        stopped(results, "capacity", err, C, len(cap))
    for (name, msg, data), d in zip(C, cap or []):
        r = {"case": name, "msg": NAMES[msg], "library": d,
             "result": "not claimed" if d == "SKIP" else ("refused" if d.startswith("ERR") else "accepted")}
        results["capacity"].append(r)
        print(f"capacity {r['result']:11} {name}")
    s = results["summary"]
    s["valid_fail"] = fails
    s["valid_pass"] = sum(r["result"] == "pass" for r in results["valid"])
    s["accept_differs"] = sum(r["result"] == "differs" for r in results["accept"])
    s["malformed_accepted"] = sum(r["result"] == "accepted" for r in results["malformed"])
    s["malformed_refused"] = sum(r["result"] == "refused" for r in results["malformed"])
    s["capacity_accepted"] = sum(r["result"] == "accepted" for r in results["capacity"])
    s["capacity_refused"] = sum(r["result"] == "refused" for r in results["capacity"])
    s["stopped"] = len(results["stopped"])
    print("summary:", json.dumps(s))
    if OUT:
        json.dump(results, open(OUT, "w"), indent=1)
    return 3 if results["stopped"] else (1 if fails else 0)


if __name__ == "__main__":
    sys.exit(main())
