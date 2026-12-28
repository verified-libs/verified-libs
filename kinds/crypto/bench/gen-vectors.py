#!/usr/bin/env python3
"""gen-vectors.py OUT: the cryptographic-primitives kind's known answers for SHA-256, from the NIST CAVP files
(../vectors/*.rsp) and our generated lengths, with every expected digest from Python's hashlib (the toolchain image's
OpenSSL), cross-checked against the CAVP files' own digests. Writes, under OUT:

  kat_cases.h     the board sets' tables (bench/kat.c, in every bench image and in the host test): the CAVP short
                  messages, the Monte seed, the lengths, chunk sizes, splits and offsets
  kat_host.h      the host-only data (test_crypto.c): every CAVP message and digest, the 100 Monte checkpoints, the
                  host lengths and their digests
  kat_expected.json  per board set: its name, source, the number of cases and the expected fold (the SHA-256 of the
                  concatenated digests of its cases, in order); the runner compares a board's folds with these

The board sets (bench/kat.c runs exactly these, in this order; a change here is a change there):
  short     CAVP SHA256ShortMsg, 65 messages, one-shot
  monte     CAVP SHA256Monte, the first BOARD_MONTE checkpoints (SHAVS 6.4), one-shot of 96 bytes
  lengths   the pattern at BOARD_LENGTHS one-shot, and BOARD_STREAMED in 256-byte updates
  stream    the pattern at 0..STREAM_MAX in equal pieces of each STREAM_CHUNKS size; then every two-piece split of
            each SPLIT_LENGTHS length
  edge      EDGE: (NULL, 0) one-shot and update; an empty update between pieces; a used context initialised again;
            a second message after final (init first unless the library documents re-use); the input at offsets
            1..3 one-shot and in 64-byte pieces at UNALIGNED_LENGTHS; the digest written to offsets 1..3
Nothing here runs a library: it writes data. Run with python3 -I."""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
VEC = os.path.join(HERE, "..", "vectors")

BOARD_MONTE = 10
BOARD_LENGTHS = list(range(0, 201)) + [1000, 4096]
BOARD_STREAMED = [65536]
STREAM_MAX = 130
STREAM_CHUNKS = [1, 55, 56, 63, 64, 65]
SPLIT_LENGTHS = [55, 56, 64, 119, 120, 128]
UNALIGNED_LENGTHS = [0, 1, 55, 56, 63, 64, 65, 127, 128, 200]
HOST_LENGTHS = list(range(0, 1025)) + [4096, 65536, 1 << 20]


def pat(n, start=0):
    return bytes(((i * 167 + 13) ^ (i >> 8)) & 0xFF for i in range(start, start + n))


def H(b):
    return hashlib.sha256(b).digest()


def rsp(name):
    out, cur = [], {}
    for ln in open(os.path.join(VEC, name)):
        ln = ln.strip()
        if " = " in ln:
            k, v = ln.split(" = ", 1)
            cur[k] = v
            if k == "MD":
                out.append(cur)
                cur = {k2: v2 for k2, v2 in cur.items() if k2 == "Seed"}
    return out


def monte(seed, n):
    out, s = [], seed
    for _ in range(n):
        md = [s, s, s]
        for _ in range(3, 1003):
            md.append(H(md[-3] + md[-2] + md[-1]))
        s = md[-1]
        out.append(s)
    return out


def carr(name, data, per=16):
    rows = [", ".join(f"0x{b:02x}" for b in data[i:i + per]) for i in range(0, len(data), per)]
    return f"static const uint8_t {name}[{max(len(data), 1)}] = {{\n    " + (",\n    ".join(rows) or "0") + "\n};\n"


def iarr(name, vals, t="uint32_t"):
    return f"static const {t} {name}[{len(vals)}] = {{ " + ", ".join(str(v) for v in vals) + " };\n"


def main(out):
    os.makedirs(out, exist_ok=True)
    short = rsp("SHA256ShortMsg.rsp")
    long_ = rsp("SHA256LongMsg.rsp")
    mrsp = rsp("SHA256Monte.rsp")
    # the CAVP files against hashlib: the oracle is checked before it is used
    for v in short + long_:
        m = bytes.fromhex(v["Msg"])[: int(v["Len"]) // 8]
        assert H(m).hex() == v["MD"], ("hashlib disagrees with the CAVP file", v["Len"])
    seed = bytes.fromhex(open(os.path.join(VEC, "SHA256Monte.rsp")).read().split("Seed = ")[1].split()[0])
    mc = monte(seed, 100)
    assert [d.hex() for d in mc] == [v["MD"] for v in mrsp], "the Monte checkpoints differ from the CAVP file"
    assert len(short) == 65 and len(long_) == 64 and len(mrsp) == 100

    sets = []
    # short
    smsg = [bytes.fromhex(v["Msg"])[: int(v["Len"]) // 8] for v in short]
    sets.append(("CAVP SHA256ShortMsg", "SHA256ShortMsg.rsp (NIST CAVP)", [H(m) for m in smsg]))
    # monte
    sets.append(("CAVP SHA256Monte", "SHA256Monte.rsp (NIST CAVP), the first %d checkpoints" % BOARD_MONTE, mc[:BOARD_MONTE]))
    # lengths
    sets.append(("generated lengths", "generated (ours)", [H(pat(n)) for n in BOARD_LENGTHS + BOARD_STREAMED]))
    # stream
    st = []
    for n in range(STREAM_MAX + 1):
        for _ in STREAM_CHUNKS:
            st.append(H(pat(n)))
    for n in SPLIT_LENGTHS:
        for _ in range(n + 1):
            st.append(H(pat(n)))
    sets.append(("streaming splits", "generated (ours)", st))
    # edge
    e = [H(b""), H(b""), H(pat(100)), H(pat(77)), H(pat(120)), H(pat(50)), H(pat(90))]
    for _ in (1, 2, 3):
        for n in UNALIGNED_LENGTHS:
            e += [H(pat(n)), H(pat(n))]
    e += [H(pat(64))] * 3
    sets.append(("edge cases", "generated (ours)", e))
    exp = [{"name": n, "source": s, "vectors": len(d), "fold": H(b"".join(d)).hex()} for n, s, d in sets]
    json.dump({"sets": exp}, open(os.path.join(out, "kat_expected.json"), "w"), indent=1)

    h = ["/* bench/gen-vectors.py wrote this file: the board sets' tables (bench/kat.c). */",
         "#pragma once", "#include <stdint.h>"]
    h.append(f"#define BOARD_MONTE {BOARD_MONTE}u")
    h.append(f"#define STREAM_MAX {STREAM_MAX}u")
    h.append(f"#define KAT_SETS {len(sets)}u")
    h.append("#define KAT_COUNTS { " + ", ".join(str(x["vectors"]) for x in exp) + " }")
    offs, acc = [], 0
    for m in smsg:
        offs.append(acc)
        acc += len(m)
    h.append(carr("SHORT_MSG", b"".join(smsg)))
    h.append(iarr("SHORT_OFF", offs))
    h.append(iarr("SHORT_LEN", [len(m) for m in smsg]))
    h.append(carr("MONTE_SEED", seed))
    h.append(iarr("BOARD_LENGTHS", BOARD_LENGTHS))
    h.append(iarr("BOARD_STREAMED", BOARD_STREAMED))
    h.append(iarr("STREAM_CHUNKS", STREAM_CHUNKS))
    h.append(iarr("SPLIT_LENGTHS", SPLIT_LENGTHS))
    h.append(iarr("UNALIGNED_LENGTHS", UNALIGNED_LENGTHS))
    open(os.path.join(out, "kat_cases.h"), "w").write("\n".join(h) + "\n")

    k = ["/* bench/gen-vectors.py wrote this file: the host-only known answers (test_crypto.c). */",
         "#pragma once", "#include <stdint.h>", "#include <stddef.h>",
         "struct kat_vec { const uint8_t *msg; size_t len; const uint8_t *md; };"]
    for tag, vs in (("CAVP_SHORT", short), ("CAVP_LONG", long_)):
        msgs = [bytes.fromhex(v["Msg"])[: int(v["Len"]) // 8] for v in vs]
        for i, m in enumerate(msgs):
            k.append(carr(f"{tag}_M{i}", m))
            k.append(carr(f"{tag}_D{i}", bytes.fromhex(vs[i]["MD"])))
        k.append(f"static const struct kat_vec {tag}[{len(vs)}] = {{ " + ", ".join(
            f"{{ {tag}_M{i}, {len(m)}, {tag}_D{i} }}" for i, m in enumerate(msgs)) + " };")
    k.append(carr("KAT_FOLDS", b"".join(bytes.fromhex(x["fold"]) for x in exp)))
    k.append(iarr("KAT_FOLD_COUNTS", [x["vectors"] for x in exp]))
    k.append("static const char *const KAT_SET_NAMES[] = { " + ", ".join(json.dumps(x["name"]) for x in exp) + " };")
    k.append(carr("HOST_MONTE_SEED", seed))
    k.append(carr("MONTE_MD", b"".join(mc)))
    k.append(iarr("HOST_LENGTHS", HOST_LENGTHS))
    k.append(carr("HOST_LENGTH_MD", b"".join(H(pat(n)) for n in HOST_LENGTHS)))
    open(os.path.join(out, "kat_host.h"), "w").write("\n".join(k) + "\n")
    print(f"gen-vectors: {len(exp)} board sets ({', '.join(str(x['vectors']) for x in exp)} cases); host: 65 short, "
          f"64 long, 100 Monte, {len(HOST_LENGTHS)} lengths; hashlib agrees with every CAVP digest")


LARGE = [1 << 29, (1 << 32) - 1, 1 << 32, (1 << 32) + 1, (1 << 32) + 55, (1 << 32) + 56, (1 << 32) + 64, 5 << 30]


def large(out):
    """gen-vectors.py large OUT: build/gen/large.h for test_large.c, the digests of LARGE zero bytes (hashlib, 64 MiB
    at a time; about a minute)."""
    os.makedirs(out, exist_ok=True)
    z = bytes(1 << 26)
    mds = []
    for n in LARGE:
        h = hashlib.sha256()
        for _ in range(n // len(z)):
            h.update(z)
        h.update(z[: n % len(z)])
        mds.append(h.digest())
    open(os.path.join(out, "large.h"), "w").write(
        "/* bench/gen-vectors.py large wrote this file: test_large.c's lengths and hashlib's digests of that many zero"
        " bytes. */\n#pragma once\n#include <stddef.h>\n#include <stdint.h>\n"
        f"#define LARGE_N {len(LARGE)}u\nstatic const size_t LARGE_LEN[LARGE_N] = {{ "
        + ", ".join(f"{n}u" for n in LARGE) + " };\n" + carr("LARGE_MD", b"".join(mds)))
    print(f"gen-vectors large: {len(LARGE)} lengths, {LARGE[0]} to {LARGE[-1]} bytes")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "large":
        large(sys.argv[2])
    elif len(sys.argv) == 2:
        main(sys.argv[1])
    else:
        sys.exit(__doc__)
