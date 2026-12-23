#!/usr/bin/env python3
"""gen-aead.py OUT: the known answers of the cryptographic-primitives kind's authenticated-encryption primitives, from
the published files (../vectors: Wycheproof's, RFC 8439) and from generated cases whose answers OpenSSL gives (the
toolchain image's libcrypto, called through ctypes). We have no AEAD reference of our own: before anything is written,
OpenSSL must agree with every valid published case. Writes, under OUT:

  aead_block.bin           the vector block, one per bundle on a board, outside the slots (kat_aead.c reads it): a
                           directory of AB_PARTS entries, then one part per primitive; at most AB_ROOM bytes. A later
                           primitive's part goes behind the others, so no earlier part moves.
  kat_aead_cases.h         the numbers of the board's sets (kat_aead.c)
  kat_aead_host.h          the host test's tables (test_aead.c): every published case, the generated cases' answers,
                           the block, and the board sets' folds
  kat_aead_expected.json   per primitive: its part's length, cases and SHA-256, and per board set its name, source,
                           cases and fold; the runner compares a board's answers with these

The block, little-endian: "VLAB", version, number of parts, total length (32 bits each); AB_PARTS times primitive,
offset, length, cases (32 bits each, 0 where unused); the parts. A case: the lengths of key and tag (a byte each), of
nonce, additional data and message (16 bits each), key, nonce, additional data, message.

The board sets (kat_aead.c runs exactly these, in this order; a change here is a change there):
  0  the stored cases, sealed, then opened
  1  message 0..AB_LENGTHS with 0 and 12 bytes of additional data, additional data 0..AB_LENGTHS with 0 and 64 bytes
     of message, then AB_LONGER bytes of message with 12, sealed, then opened
  2  the same in place, where the library takes both forms (set 1 is the in-place form where it takes only that)
  3  message 0..AB_LENGTHS with 12 bytes of additional data, sealed in equal pieces of each of AB_PIECES
  4  64 bytes of message, the tag with each one of its bits changed (refused), then the right tag (accepted)
A set's fold is the SHA-256 of its answers in order: per seal the status byte 0, ciphertext, tag; per open the status
byte 0 and the plaintext, or 1 alone for a refusal.

The timed operations (bench/main_aead.c, in this order; a change here is a change there): OPS, each for the cache off and
on. Per operation the message starts as the pattern; before call i its byte i is changed (xor i * 29 + 1) and the nonce is
the pattern at NONCE_AT + i. The fold of an operation is the SHA-256 of its calls' answers: seal and stream the status
byte 0, the tag, the ciphertext's first 16 bytes; open 0 and the plaintext's first 16; setup 0 and the tag of 64 bytes
sealed with it. An operation of message length 0 has no text bytes. Nothing here runs a library under test. Run with python3 -I."""
import ctypes
import hashlib
import json
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
VEC = os.path.join(HERE, "..", "vectors")

MAGIC, VERSION, PARTS, ROOM = 0x42414C56, 1, 8, 32768
LENGTHS, PIECES, LONGER = 80, [1, 15, 16, 17, 63, 64, 65], [256, 1024]
# name, what it does, message length, key length by primitive id (absent: not for it)
_K = {1: 32, 2: 16, 3: 16}
_K256 = {2: 32, 3: 32}
OPS = [("setup", "setup", 64, _K)] + [(f"seal:{n}", "seal", n, _K) for n in (0, 64, 1024, 4096)] \
    + [(f"open:{n}", "open", n, _K) for n in (0, 64, 1024, 4096)] + [("stream:4096/64", "stream", 4096, _K)] \
    + [("setup256", "setup", 64, _K256), ("seal256:4096", "seal", 4096, _K256), ("open256:4096", "open", 4096, _K256)]
CALLS_SHORT, CALLS_LONG = 32, 8     # up to 64 bytes, above


def calls(n):
    return CALLS_SHORT if n <= 64 else CALLS_LONG
KEY_AT, NONCE_AT, AAD_AT, MSG_AT = 1000, 2000, 5000, 7000
MAX, HALF = 96, 512
HOST_LENGTHS = 200
# id, name, OpenSSL's cipher, the key lengths of the generated cases, the nonce length of the generated cases
PRIMS = [
    {"id": 1, "name": "chacha20-poly1305", "tag": "CHACHA", "cipher": "ChaCha20-Poly1305", "keys": [32], "nonce": 12},
]
# the numbers in the images (kat_aead_cases.h), for all three primitives from the start: id: key lengths, nonce length. An
# image must not change when a later primitive's vectors come into the block (kat_aead.h).
NUMBERS = {1: ([32], 12), 2: ([16, 32], 12), 3: ([16, 32], 13)}
assert all(NUMBERS[p["id"]] == (p["keys"], p["nonce"]) for p in PRIMS)
bh = bytes.fromhex


def pat(n, start=0):
    return bytes(((i * 167 + 13) ^ (i >> 8)) & 0xFF for i in range(start, start + n))


class OpenSSL:
    """seal through EVP; the reference for every generated case"""
    def __init__(self):
        self.L = L = ctypes.CDLL("libcrypto.so.3")
        L.OpenSSL_version.restype = ctypes.c_char_p
        L.EVP_CIPHER_CTX_new.restype = L.EVP_CIPHER_fetch.restype = ctypes.c_void_p
        self.version = L.OpenSSL_version(0).decode()
        self.ciphers = {}

    def cipher(self, name):
        if name not in self.ciphers:
            c = self.L.EVP_CIPHER_fetch(None, name.encode(), None)
            if not c:
                sys.exit(f"gen-aead: OpenSSL has no {name}")
            self.ciphers[name] = ctypes.c_void_p(c)
        return self.ciphers[name]

    def seal(self, name, key, nonce, aad, msg, tag_len=16):
        """(ciphertext, tag), or None where OpenSSL does not take the lengths"""
        L, o = self.L, ctypes.c_int()
        c = ctypes.c_void_p(L.EVP_CIPHER_CTX_new())
        out, tag, ccm = ctypes.create_string_buffer(len(msg) + 32), ctypes.create_string_buffer(16), "CCM" in name
        ok = L.EVP_EncryptInit_ex(c, self.cipher(name), None, None, None) == 1 \
            and L.EVP_CIPHER_CTX_ctrl(c, 9, len(nonce), None) == 1            # EVP_CTRL_AEAD_SET_IVLEN
        if ccm:
            ok = ok and L.EVP_CIPHER_CTX_ctrl(c, 17, tag_len, None) == 1      # EVP_CTRL_AEAD_SET_TAG
        ok = ok and L.EVP_EncryptInit_ex(c, None, None, key, nonce) == 1
        if ccm:
            ok = ok and L.EVP_EncryptUpdate(c, None, ctypes.byref(o), None, len(msg)) == 1
        if aad:
            ok = ok and L.EVP_EncryptUpdate(c, None, ctypes.byref(o), aad, len(aad)) == 1
        ok = ok and L.EVP_EncryptUpdate(c, out, ctypes.byref(o), msg or b"\0", len(msg)) == 1
        ok = ok and L.EVP_EncryptFinal_ex(c, ctypes.create_string_buffer(32), ctypes.byref(o)) == 1 \
            and L.EVP_CIPHER_CTX_ctrl(c, 16, tag_len, tag) == 1               # EVP_CTRL_AEAD_GET_TAG
        L.EVP_CIPHER_CTX_free(c)
        return (out.raw[:len(msg)], tag.raw[:tag_len]) if ok else None


def rfc8439():
    """the document's two AEAD examples: 2.8.2 (encryption) and A.5 (decryption), read out of its text"""
    text = open(os.path.join(VEC, "rfc8439.txt")).read()

    def dump(part, label):
        part, out = part[part.index(label) + len(label):], ""
        for ln in part.split("\n"):
            m = re.match(r"^ {2,3}\d{3}  ((?:[0-9a-f]{2} ?)+)(?:  .*)?$", ln)
            if m:
                out += m.group(1).replace(" ", "")
            elif out and ln.strip() and not re.match(r"^(Nir & Langley|RFC 8439) ", ln):
                break
        return bh(out)
    a = text[text.rindex("2.8.2.  Example and Test Vector for AEAD_CHACHA20_POLY1305"):]
    b = text[text.rindex("A.5.  ChaCha20-Poly1305 AEAD Decryption"):]
    tag = bh(re.search(r"Tag:\n\s+((?:[0-9a-f]{2}:){15}[0-9a-f]{2})", a).group(1).replace(":", ""))
    one = {"id": "2.8.2", "key": dump(a, "Key:\n"), "aad": dump(a, "AAD:\n"), "msg": dump(a, "Plaintext:\n"),
           "nonce": dump(a, "32-bit fixed-common part:\n") + dump(a, "IV:\n"), "ct": dump(a, "Ciphertext:\n"), "tag": tag}
    two = {"id": "A.5", "key": dump(b, "The ChaCha20 Key\n"), "aad": dump(b, "The AAD:\n"),
           "nonce": dump(b, "The nonce:\n"), "msg": dump(b, "Plaintext::\n"), "ct": dump(b, "Ciphertext:\n"),
           "tag": dump(b, "Received Tag:\n")}
    want = {"2.8.2": (32, 12, 12, 114, 114, 16), "A.5": (32, 12, 12, 265, 265, 16)}
    for v in (one, two):
        got = tuple(len(v[k]) for k in ("key", "nonce", "aad", "msg", "ct", "tag"))
        assert got == want[v["id"]], ("rfc8439.txt read wrongly", v["id"], got)
        v["valid"] = True
    return [one, two]


def wycheproof(name):
    """(cases, notes): every case of an AEAD file"""
    d = json.load(open(os.path.join(VEC, "wycheproof", name)))
    out = []
    for g in d["testGroups"]:
        for t in g["tests"]:
            out.append({"id": t["tcId"], "key": bh(t["key"]), "nonce": bh(t["iv"]), "aad": bh(t["aad"]), "msg": bh(t["msg"]),
                        "ct": bh(t["ct"]), "tag": bh(t["tag"]), "valid": t["result"] == "valid", "flags": set(t["flags"])})
    assert len(out) == d["numberOfTests"], name
    return out


def counter():
    """Wycheproof's cases of the bare cipher with the 96-bit nonce, at the end of the 32-bit block counter"""
    out = []
    for g in json.load(open(os.path.join(VEC, "wycheproof", "chacha20_counter_test.json")))["testGroups"]:
        if g["algorithm"] == "ChaCha20-IETF":
            for t in g["tests"]:
                out.append({"key": bh(t["key"]), "nonce": bh(t["iv"]), "counter": int.from_bytes(bh(t["initialCounter"]), "little"),
                            "msg": bh(t["msg"]), "valid": t["result"] == "valid",
                            "ct": bh(t["ct"]) if "ct" in t else bytes(len(bh(t["msg"])))})   # a refusal has none
    return out


def generated(ossl, p, upto):
    """the cases of board set 1 (upto LENGTHS) or of the host's lengths, in kat_aead.c's order: per key length
    (key, nonce, aad, msg, ct, tag)"""
    out = []
    for kl in p["keys"]:
        key = pat(kl, KEY_AT)
        for i in range(4 * (upto + 1)):
            n, q = i % (upto + 1), i // (upto + 1)
            m, a = (n, 0) if q == 0 else (n, 12) if q == 1 else (0, n) if q == 2 else (64, n)
            nonce, aad, msg = pat(p["nonce"], NONCE_AT + i), pat(a, AAD_AT), pat(m, MSG_AT)
            out.append((key, nonce, aad, msg) + ossl.seal(p["cipher"], key, nonce, aad, msg))
        if upto == LENGTHS:
            for i, n in enumerate(LONGER):
                nonce, aad, msg = pat(p["nonce"], NONCE_AT + 4 * (LENGTHS + 1) + i), pat(12, AAD_AT), pat(n, MSG_AT)
                out.append((key, nonce, aad, msg) + ossl.seal(p["cipher"], key, nonce, aad, msg))
    return out


def timed(ossl, p):
    """{operation: {calls, bytes, key_bytes, fold}} of the primitive's timed operations"""
    out = {}
    for name, what, n, keys in OPS:
        if p["id"] not in keys:
            continue
        key, msg, rows = pat(keys[p["id"]], KEY_AT), bytearray(pat(4096, MSG_AT)), []
        for i in range(calls(n)):
            msg[i] ^= (i * 29 + 1) & 0xFF
            ct, tag = ossl.seal(p["cipher"], key, pat(p["nonce"], NONCE_AT + i), pat(12, AAD_AT), bytes(msg[:n]))
            rows.append(b"\0" + (tag if what == "setup" else bytes(msg[:min(n, 16)]) if what == "open" else tag + ct[:16]))
        out[name] = {"calls": calls(n), "bytes": n, "key_bytes": keys[p["id"]], "fold": fold(rows)}
    return out


def fold(rows):
    return hashlib.sha256(b"".join(rows)).hexdigest()


def carr(name, data, per=24):
    rows = [",".join(str(b) for b in data[i:i + per]) for i in range(0, len(data), per)]
    return f"static const uint8_t {name}[{max(len(data), 1)}] = {{\n" + (",\n".join(rows) or "0") + "\n};\n"


def table(name, cases):
    """a blob of key, nonce, aad, msg, ct, tag per case, and a table of where each case lies"""
    blob, rows = b"", []
    for c in cases:
        rows.append(f"{{{len(blob)},{len(c['key'])},{len(c['nonce'])},{len(c['aad'])},{len(c['msg'])},{len(c['tag'])},"
                    f"{c.get('counter', 0)}u,{int(c['valid'])},{json.dumps(str(c.get('id', '')))}}}")
        blob += c["key"] + c["nonce"] + c["aad"] + c["msg"] + c["ct"] + c["tag"]
    return carr(name + "_BLOB", blob) + f"static const struct aead_vec {name}[] = {{\n" + ",\n".join(rows) + "\n};\n"


def main(out):
    os.makedirs(out, exist_ok=True)
    ossl = OpenSSL()
    parts, expected, host, said = [], [], [], []
    for p in PRIMS:
        wp = wycheproof("chacha20_poly1305_test.json")
        rfc, ctr = rfc8439(), counter()
        taken = [c for c in wp if len(c["nonce"]) == 12]
        valid, changed = [c for c in taken if c["valid"]], [c for c in taken if not c["valid"]]
        other = [c for c in wp if len(c["nonce"]) != 12]
        assert (len(valid), len(changed), len(other), len(ctr)) == (256, 60, 9, 14), "the Wycheproof files' counts"
        assert all(not c["valid"] for c in other) and all(c["flags"] == {"ModifiedTag"} for c in changed)
        for c in valid + rfc:
            r = ossl.seal(p["cipher"], c["key"], c["nonce"], c["aad"], c["msg"])
            assert r == (c["ct"], c["tag"]), ("OpenSSL disagrees with a published case", p["name"], c["id"])
        for c in changed:      # the case is what its file says: the right ciphertext, another tag
            r = ossl.seal(p["cipher"], c["key"], c["nonce"], c["aad"], c["msg"])
            assert r[0] == c["ct"] and r[1] != c["tag"], ("a changed tag that is the right one", c["id"])
        # the boards' stored cases: the edge cases, whole
        edge = [c for c in valid if any(f.startswith("EdgeCase") for f in c["flags"])]
        assert len(edge) == 135
        data = b"".join(struct.pack("<BBHHH", len(c["key"]), len(c["tag"]), len(c["nonce"]), len(c["aad"]), len(c["msg"]))
                        + c["key"] + c["nonce"] + c["aad"] + c["msg"] for c in edge)
        parts.append((p["id"], data, len(edge)))
        sets = []
        s0 = [b"\0" + c["ct"] + c["tag"] + b"\0" + c["msg"] for c in edge]
        sets.append(("Wycheproof edge cases", "chacha20_poly1305_test.json (Wycheproof), its EdgeCase cases", s0))
        gen = generated(ossl, p, LENGTHS)
        s1 = [b"\0" + ct + tag + b"\0" + msg for _, _, _, msg, ct, tag in gen]
        sets.append(("generated lengths", "generated (ours), answers from OpenSSL", s1))
        sets.append(("in place", "generated (ours), answers from OpenSSL", s1))
        s3 = []
        for kl in p["keys"]:
            for n in range(LENGTHS + 1):
                ct, tag = ossl.seal(p["cipher"], pat(kl, KEY_AT), pat(p["nonce"], NONCE_AT + n), pat(12, AAD_AT), pat(n, MSG_AT))
                s3 += [b"\0" + ct + tag] * len(PIECES)
        sets.append(("streamed", "generated (ours), answers from OpenSSL", s3))
        s4 = ([b"\1"] * 128 + [b"\0" + pat(64, MSG_AT)]) * len(p["keys"])
        sets.append(("refused tags", "generated (ours)", s4))
        expected.append({"primitive": p["name"], "id": p["id"], "vectors_bytes": len(data), "vectors_cases": len(edge),
                         "vectors_sha256": hashlib.sha256(data).hexdigest(),
                         "timed": timed(ossl, p),
                         "sets": [{"name": n, "source": s, "vectors": len(r), "fold": fold(r)} for n, s, r in sets]})
        # the host's tables
        g = generated(ossl, p, HOST_LENGTHS)
        key, nonce, aad, msg = pat(p["keys"][0], KEY_AT), pat(p["nonce"], NONCE_AT), pat(12, AAD_AT), pat(4096, MSG_AT)
        big = ossl.seal(p["cipher"], key, nonce, aad, msg)
        T = p["tag"]
        host += [f"/* {p['name']} */", table(T + "_VALID", valid), table(T + "_CHANGED", changed), table(T + "_RFC", rfc),
                 table(T + "_COUNTER", [dict(c, aad=b"", tag=b"") for c in ctr]),
                 carr(T + "_GEN", b"".join(ct + tag for *_, ct, tag in g)), carr(T + "_LONG", big[0] + big[1]),
                 carr(T + "_FOLDS", b"".join(bh(s["fold"]) for s in expected[-1]["sets"])),
                 f"static const uint32_t {T}_FOLD_COUNTS[] = {{ " + ", ".join(str(s["vectors"]) for s in expected[-1]["sets"]) + " };",
                 f"#define {T}_OTHER_NONCE {len(other)}u", carr(T + "_PART_SHA256", bh(expected[-1]["vectors_sha256"]))]
        said.append(f"{p['name']}: {len(valid)} valid, {len(changed)} changed tags, {len(rfc)} of RFC 8439, {len(ctr)} counter "
                    f"cases; {len(edge)} stored cases, {len(data)} bytes; board sets {', '.join(str(len(r)) for _, _, r in sets)}")
    at, dire, body = 16 + 16 * PARTS, b"", b""
    for i, d, n in parts:
        dire += struct.pack("<4I", i, at + len(body), len(d), n)
        body += d + bytes(-len(d) % 16)
    block = struct.pack("<4I", MAGIC, VERSION, len(parts), at + len(body)) + dire.ljust(16 * PARTS, b"\0") + body
    if len(block) > ROOM:
        sys.exit(f"gen-aead: the vector block has {len(block)} bytes, more than {ROOM}")
    open(os.path.join(out, "aead_block.bin"), "wb").write(block)
    num = [NUMBERS.get(i, ([], 0)) for i in range(4)]
    kl = ["{ " + ", ".join(str(v) for v in (k + [0, 0])[:2]) + " }" for k, _ in num]
    open(os.path.join(out, "kat_aead_cases.h"), "w").write("\n".join([
        "/* bench/gen-aead.py wrote this file: the numbers of the AEAD board sets (kat_aead.c). */", "#pragma once",
        f"#define AB_MAGIC {MAGIC:#x}u", f"#define AB_VERSION {VERSION}u", f"#define AB_PARTS {PARTS}u", f"#define AB_ROOM {ROOM}u",
        f"#define AB_LENGTHS {LENGTHS}u", f"#define AB_MAX {MAX}u", f"#define AB_HALF {HALF}u",
        f"#define AB_KEY_AT {KEY_AT}u", f"#define AB_NONCE_AT {NONCE_AT}u", f"#define AB_AAD_AT {AAD_AT}u", f"#define AB_MSG_AT {MSG_AT}u",
        "#define AB_KEY_LENS { " + ", ".join(kl) + " }",
        "#define AB_NONCE_LEN { " + ", ".join(str(n) for _, n in num) + " }",
        "#define AB_LONGER { " + ", ".join(map(str, LONGER)) + " }",
        "#define AB_PIECES { " + ", ".join(map(str, PIECES)) + " }"]) + "\n")
    open(os.path.join(out, "kat_aead_host.h"), "w").write("\n".join([
        "/* bench/gen-aead.py wrote this file: the AEAD host test's tables (test_aead.c). */", "#pragma once", "#include <stdint.h>",
        "/* where a case's key, nonce, additional data, message, ciphertext and tag begin in its blob, and their lengths */",
        "struct aead_vec { uint32_t at; uint16_t key_len, nonce_len, aad_len, len, tag_len; uint32_t counter; uint8_t valid; const char *id; };",
        f"#define HOST_AEAD_LENGTHS {HOST_LENGTHS}u", carr("AEAD_BLOCK", block)] + host) + "\n")
    json.dump({"openssl": ossl.version, "block_bytes": len(block), "block_sha256": hashlib.sha256(block).hexdigest(),
               "primitives": expected}, open(os.path.join(out, "kat_aead_expected.json"), "w"), indent=1)
    print(f"gen-aead: {ossl.version} agrees with every valid published case; the block has {len(block)} bytes; " + "; ".join(said))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
