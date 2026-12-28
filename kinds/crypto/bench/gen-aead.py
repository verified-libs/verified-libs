#!/usr/bin/env python3
"""gen-aead.py [--nist PRIMITIVE] OUT: the known answers of the cryptographic-primitives kind's authenticated-encryption primitives, from
the published files (../vectors: Wycheproof's, RFC 8439) and from generated cases whose answers OpenSSL gives (the
toolchain image's libcrypto, called through ctypes). We have no AEAD reference of our own: before anything is written,
OpenSSL must agree with every valid published case (three nonces of Wycheproof's AES-GCM file are longer than it takes: there
gcm_wrap_vectors.py must). Writes, under OUT:

  aead_block.bin           the vector block, one per bundle on a board, outside the slots (kat_aead.c reads it): a
                           directory of AB_PARTS entries, then one part per primitive; at most AB_ROOM bytes. A later
                           primitive's part goes behind the others, so no earlier part moves.
  kat_aead_cases.h         the numbers of the board's sets (kat_aead.c)
  kat_aead_host.h          the host test's tables (test_aead.c): every published case, the generated cases' answers,
                           the block, and the board sets' folds
  kat_aead_expected.json   per primitive: its part's length, cases and SHA-256, and per board set its name, source,
                           cases and fold; the runner compares a board's answers with these

With --nist it writes one file alone, for the host test (its archive is fetched, "fetch.sh --vectors", and no board
build asks for it):

  kat_aead_nist.bin        the host test's cases of NIST's CAVP files for AES-GCM, too many for a table (test_aead.c reads
  kat_aead_nist_ccm.bin    it at its start), and those for AES-CCM: per case 0 encrypt, 1 decrypt, 2 decrypt and refuse, the lengths of key,
                           nonce and tag (a byte each), of additional data and message (16 bits each), key, nonce,
                           additional data, message (zeros where NIST gives none), ciphertext, tag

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
import zipfile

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
FAR = 16 * 65536 + 8            # AES-GCM's block count, 2 at a message's start with a 12-byte nonce, goes past 65,535
# id, name, OpenSSL's cipher, the key lengths of the generated cases, the nonce length of the generated cases
PRIMS = [
    {"id": 1, "name": "chacha20-poly1305", "tag": "CHACHA", "cipher": "ChaCha20-Poly1305", "keys": [32], "nonce": 12},
    {"id": 2, "name": "aes-gcm", "tag": "GCM", "cipher": "AES-{bits}-GCM", "keys": [16, 32], "nonce": 12},
    {"id": 3, "name": "aes-ccm", "tag": "CCM", "cipher": "AES-{bits}-CCM", "keys": [16, 32], "nonce": 13},
]
# AES-CCM (SP 800-38C). The nonces and tags it has; the length of the message lies in 15 - nonce bytes, that of the additional
# data in 2 bytes below 0xFF00 and in 6 from there on: the host's cases around both
CCM_NONCES, CCM_TAGS = range(7, 14), range(4, 17, 2)
CCM_LONG = [(13, 65519), (13, 65535), (12, 65535), (12, 65536), (12, 65537), (7, 65536)]   # nonce, message; 12 bytes of additional data
CCM_LONG_AAD = [0xFEFF, 0xFF00, 0xFF01, 65535, 65536, 65537]                                # additional data; 64 bytes of message
# the numbers in the images (kat_aead_cases.h), for all three primitives from the start: id: key lengths, nonce length. An
# image must not change when a later primitive's vectors come into the block (kat_aead.h).
NUMBERS = {1: ([32], 12), 2: ([16, 32], 12), 3: ([16, 32], 13)}
assert all(NUMBERS[p["id"]] == (p["keys"], p["nonce"]) for p in PRIMS)
bh = bytes.fromhex


def pat(n, start=0):
    return bytes(((i * 167 + 13) ^ (i >> 8)) & 0xFF for i in range(start, start + n))


def seal(ossl, p, key, nonce, aad, msg, tag_len=16):
    """OpenSSL's answer for a primitive; its AES ciphers are named by the key's length. In AES-CCM alone a tag of another length is
    another tag, not a part of the whole one"""
    return ossl.seal(p["cipher"].format(bits=8 * len(key)), key, nonce, aad, msg, tag_len)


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


def wrap_cases():
    """our own cases around the wrap of GCM's 32-bit counter (gcm_wrap_vectors.py, which has an AES and a GCM of its own): Wycheproof's cases with a wrap are 40 bytes
    long, these cross it with up to 8,208"""
    import importlib.util
    spec = importlib.util.spec_from_file_location("gcm_wrap_vectors", os.path.join(HERE, "gcm_wrap_vectors.py"))
    w = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(w)
    w.self_test()
    return w, [{k: bh(t[v]) for k, v in (("key", "key"), ("nonce", "iv"), ("aad", "aad"), ("msg", "msg"), ("ct", "ct"), ("tag", "tag"))}
               | {"id": t["tcId"], "valid": True, "flags": set(t["flags"])} for g in w.groups() for t in g["tests"]]


def published_chacha(ossl, p):
    """the published cases of ChaCha20-Poly1305 and the ones stored for the boards, each checked"""
    wp = wycheproof("chacha20_poly1305_test.json")
    rfc, ctr = rfc8439(), counter()
    taken = [c for c in wp if len(c["nonce"]) == 12]
    valid, changed = [c for c in taken if c["valid"]], [c for c in taken if not c["valid"]]
    other = [c for c in wp if len(c["nonce"]) != 12]
    assert (len(valid), len(changed), len(other), len(ctr)) == (256, 60, 9, 14), "the Wycheproof files' counts"
    assert all(not c["valid"] for c in other)
    edge = [c for c in valid if any(f.startswith("EdgeCase") for f in c["flags"])]      # the edge cases, whole
    assert len(edge) == 135
    return {"valid": valid, "changed": changed, "other": other, "more": rfc, "counter": ctr, "edge": edge, "check": valid + rfc,
            "edge_set": ("Wycheproof edge cases", "chacha20_poly1305_test.json (Wycheproof), its EdgeCase cases"),
            "said": f"{len(rfc)} of RFC 8439, {len(ctr)} counter cases"}


def published_gcm(ossl, p):
    """the same of AES-GCM. OpenSSL does not take the three nonces of 257 bytes; the second implementation (gcm_wrap_vectors.py) checks those, and every other
    valid case and every one of our wrap cases beside OpenSSL"""
    wp = wycheproof("aes_gcm_test.json")
    valid, other = [c for c in wp if c["valid"]], [c for c in wp if not c["nonce"]]
    changed = [c for c in wp if not c["valid"] and c["nonce"]]
    assert (len(valid), len(changed), len(other)) == (229, 81, 6), "the Wycheproof file's counts"
    assert sum(len(c["nonce"]) > 128 for c in valid) == 3 and all(c["flags"] == {"ZeroLengthIv"} for c in other)
    w, wrap = wrap_cases()
    crossing = sum(c["flags"] == {"CounterWrap"} for c in wrap)
    assert (len(wrap), crossing) == (279, 189)
    for c in valid + wrap:
        assert w.seal(c["key"], c["nonce"], c["aad"], c["msg"]) == (c["ct"], c["tag"]), ("the second implementation disagrees", c["id"])
    edge = [c for c in valid if len(c["key"]) != 24 and "Pseudorandom" not in c["flags"]]
    assert len(edge) == 75, len(edge)
    return {"valid": valid, "changed": changed, "other": other, "more": wrap, "counter": [], "edge": edge, "check": valid + wrap,
            "edge_set": ("Wycheproof special cases", "aes_gcm_test.json (Wycheproof), 128- and 256-bit keys, all but its Pseudorandom cases"),
            "said": f"{len(wrap)} of ours around the counter's wrap ({crossing} cross it)"}


def nist_gcm(ossl, p):
    """NIST's CAVP cases of AES-GCM (vectors/nist/gcmtestvectors.zip), as kat_aead_nist.bin has them; OpenSSL gives every
    answer again first, and for a case NIST marks FAIL another tag than the file's"""
    z, out, counts = zipfile.ZipFile(os.path.join(VEC, "nist", "gcmtestvectors.zip")), [], {}
    for n in sorted(z.namelist()):
        kind = "encrypt" if n.startswith("gcmEncryptExtIV") else "decrypt"
        for part in z.read(n).decode("ascii").replace("\r", "").split("\nCount = ")[1:]:
            f = dict(re.findall(r"^(Key|IV|PT|AAD|CT|Tag) = ?([0-9a-f]*)$", part, re.M))
            fail = re.search(r"^FAIL$", part, re.M) is not None
            assert set(f) == {"Key", "IV", "AAD", "CT", "Tag"} | (set() if fail else {"PT"}), (n, part[:80])
            key, nonce, aad, ct, tag = (bh(f[k]) for k in ("Key", "IV", "AAD", "CT", "Tag"))
            msg = bytes(len(ct)) if fail else bh(f["PT"])
            assert len(msg) == len(ct)
            if fail:    # the plaintext NIST does not give: the key stream, taken from a message of zeros
                stream = seal(ossl, p, key, nonce, b"", bytes(len(ct)))[0]
                r = seal(ossl, p, key, nonce, aad, bytes(a ^ b for a, b in zip(ct, stream)))
                assert r[0] == ct and r[1][:len(tag)] != tag, ("OpenSSL accepts a case NIST refuses", n, part[:80])
            else:
                r = seal(ossl, p, key, nonce, aad, msg)
                assert (r[0], r[1][:len(tag)]) == (ct, tag), ("OpenSSL disagrees with NIST", n, part[:80])
            out.append(struct.pack("<4B2H", 2 if fail else int(kind == "decrypt"), len(key), len(nonce), len(tag), len(aad), len(msg))
                       + key + nonce + aad + msg + ct + tag)
            counts[n] = counts.get(n, 0) + 1
    assert len(counts) == 6 and set(counts.values()) == {7875}, counts
    return b"".join(out), len(out), sum(c[0] == 2 for c in out)


def published_ccm(ossl, p):
    """the same of AES-CCM. The boards' stored cases: of each combination of key (128, 256 bits), nonce and tag length the first
    with the longest message"""
    wp = wycheproof("aes_ccm_test.json")
    has = lambda c: len(c["nonce"]) in CCM_NONCES and len(c["tag"]) in CCM_TAGS
    valid, other = [c for c in wp if c["valid"]], [c for c in wp if not has(c)]
    changed = [c for c in wp if not c["valid"] and has(c)]
    assert (len(valid), len(changed), len(other)) == (405, 81, 66) and all(has(c) for c in valid), "the Wycheproof file's counts"
    assert all(not c["valid"] and c["flags"] & {"InvalidNonceSize", "InvalidTagSize", "InsecureTagSize"} for c in other)
    edge = {}
    for c in valid:
        k = (len(c["key"]), len(c["nonce"]), len(c["tag"]))
        if k[0] != 24 and len(c["msg"]) < 64 and len(c["msg"]) > len(edge.get(k, {"msg": b""})["msg"]):
            edge[k] = c
    edge = [edge[k] for k in sorted(edge)]
    assert len(edge) == 26, len(edge)
    return {"valid": valid, "changed": changed, "other": other, "more": [], "counter": [], "edge": edge, "check": valid,
            "edge_set": ("Wycheproof lengths", "aes_ccm_test.json (Wycheproof), a case of each combination of key (128, 256 bits), nonce and tag length"),
            "said": f"{len(other)} with a nonce or tag length AES-CCM does not have"}


def nist_ccm(ossl, p):
    """NIST's CAVP cases of AES-CCM (vectors/nist/ccmtestvectors.zip), as nist_gcm(). Its files leave out what a group of cases
    shares, and write a length of 0 as one byte 00"""
    z, out, counts = zipfile.ZipFile(os.path.join(VEC, "nist", "ccmtestvectors.zip")), [], {}
    for n in sorted(x for x in z.namelist() if x.endswith(".rsp")):
        opened, f = n.startswith("DVPT"), {}
        for ln in z.read(n).decode("ascii").replace("\r", "").split("\n") + [""]:
            if not ln.strip() and "CT" in f:       # a case ends with its blank line
                key, nonce, aad, ct = bh(f["Key"]), bh(f["Nonce"]), bh(f["Adata"]) if int(f["Alen"]) else b"", bh(f["CT"])
                pl, tl, fail = int(f["Plen"]), int(f["Tlen"]), f.get("Result") == "Fail"
                assert (len(nonce), len(aad), len(ct)) == (int(f["Nlen"]), int(f["Alen"]), pl + tl) and opened == ("Result" in f), (n, f)
                ct, tag = ct[:pl], ct[pl:]
                if fail:
                    msg = bytes(pl)
                    stream = seal(ossl, p, key, nonce, b"", bytes(pl), tl)[0]
                    r = seal(ossl, p, key, nonce, aad, bytes(a ^ b for a, b in zip(ct, stream)), tl)
                    assert r[0] == ct and r[1] != tag, ("OpenSSL accepts a case NIST refuses", n, f)
                else:
                    msg = bh(f["Payload"]) if pl else b""
                    assert seal(ossl, p, key, nonce, aad, msg, tl) == (ct, tag), ("OpenSSL disagrees with NIST", n, f)
                out.append(struct.pack("<4B2H", 2 if fail else int(opened), len(key), len(nonce), tl, len(aad), pl) + key + nonce + aad + msg + ct + tag)
                counts[n] = counts.get(n, 0) + 1
                for k in ("CT", "Result", "Payload"):
                    f.pop(k, None)
            for k, v in re.findall(r"\b(\w+) = ?(\w*)", ln):
                f[k] = v
    assert len(counts) == 15, counts
    return b"".join(out), len(out), sum(c[0] == 2 for c in out)


PUBLISHED = {1: published_chacha, 2: published_gcm, 3: published_ccm}
NIST = {"aes-gcm": (nist_gcm, "kat_aead_nist.bin"), "aes-ccm": (nist_ccm, "kat_aead_nist_ccm.bin")}


def ccm_tables(ossl, p):
    """AES-CCM's own host cases: every nonce length with every tag length (0 and 64 bytes of message, 12 of additional data),
    messages and additional data around their length fields' steps (the SHA-256 of ciphertext and tag)"""
    aad, out = pat(12, AAD_AT), b""
    for k in p["keys"]:
        for n in CCM_NONCES:
            for t in CCM_TAGS:
                for m in (0, 64):
                    ct, tag = seal(ossl, p, pat(k, KEY_AT), pat(n, NONCE_AT), aad, pat(m, MSG_AT), t)
                    out += ct + tag
    sha = lambda r: hashlib.sha256(r[0] + r[1]).digest()
    msgs = [sha(seal(ossl, p, pat(k, KEY_AT), pat(n, NONCE_AT), aad, pat(m, MSG_AT))) for k in p["keys"] for n, m in CCM_LONG]
    aads = [sha(seal(ossl, p, pat(k, KEY_AT), pat(p["nonce"], NONCE_AT), pat(a, AAD_AT), pat(64, MSG_AT))) for k in p["keys"] for a in CCM_LONG_AAD]
    assert seal(ossl, p, pat(16, KEY_AT), pat(13, NONCE_AT), b"", bytes(65536)) is None, "a message longer than its nonce allows"
    return ["/* every nonce length with every tag length: per key, nonce, tag and message length ciphertext and tag */", carr("CCM_LENS", out),
            "/* per key length: the SHA-256 of ciphertext and tag. {nonce, message} with 12 bytes of additional data; additional data with 64 of message */",
            "static const uint32_t CCM_LONG_OF[][2] = { " + ", ".join(f"{{ {n}, {m} }}" for n, m in CCM_LONG) + " };", carr("CCM_LONG_SHA256", b"".join(msgs)),
            "static const uint32_t CCM_AAD_OF[] = { " + ", ".join(map(str, CCM_LONG_AAD)) + " };", carr("CCM_AAD_SHA256", b"".join(aads))]


def subsets(p):
    """the key lengths a library may take of a primitive's: every set of them but the empty one, the whole set first"""
    k = p["keys"]
    return [k] + [[x] for x in k if len(k) > 1]


def board_sets(ossl, p, keys):
    """the board's sets 1 to 4 for a library that takes these key lengths: (name, source, answers)"""
    ours, s3 = "generated (ours), answers from OpenSSL", []
    s1 = [b"\0" + ct + tag + b"\0" + msg for _, _, _, msg, ct, tag in generated(ossl, p, LENGTHS, keys)]
    for kl in keys:
        for n in range(LENGTHS + 1):
            ct, tag = seal(ossl, p, pat(kl, KEY_AT), pat(p["nonce"], NONCE_AT + n), pat(12, AAD_AT), pat(n, MSG_AT))
            s3 += [b"\0" + ct + tag] * len(PIECES)
    s4 = ([b"\1"] * 128 + [b"\0" + pat(64, MSG_AT)]) * len(keys)
    return [("generated lengths", ours, s1), ("in place", ours, s1), ("streamed", ours, s3), ("refused tags", "generated (ours)", s4)]


def generated(ossl, p, upto, keys):
    """the cases of board set 1 (upto LENGTHS) or of the host's lengths, in kat_aead.c's order: per key length
    (key, nonce, aad, msg, ct, tag)"""
    out = []
    for kl in keys:
        key = pat(kl, KEY_AT)
        for i in range(4 * (upto + 1)):
            n, q = i % (upto + 1), i // (upto + 1)
            m, a = (n, 0) if q == 0 else (n, 12) if q == 1 else (0, n) if q == 2 else (64, n)
            nonce, aad, msg = pat(p["nonce"], NONCE_AT + i), pat(a, AAD_AT), pat(m, MSG_AT)
            out.append((key, nonce, aad, msg) + seal(ossl, p, key, nonce, aad, msg))
        if upto == LENGTHS:
            for i, n in enumerate(LONGER):
                nonce, aad, msg = pat(p["nonce"], NONCE_AT + 4 * (LENGTHS + 1) + i), pat(12, AAD_AT), pat(n, MSG_AT)
                out.append((key, nonce, aad, msg) + seal(ossl, p, key, nonce, aad, msg))
    return out


def timed(ossl, p):
    """{operation: {calls, bytes, key_bytes, fold}} of the primitive's timed operations; for the primitives of AES also
    fold_of_2, where main_aead.c may make two calls in the place of eight (its AEAD_LONG)"""
    out = {}
    for name, what, n, keys in OPS:
        if p["id"] not in keys:
            continue
        key, msg, rows = pat(keys[p["id"]], KEY_AT), bytearray(pat(4096, MSG_AT)), []
        for i in range(calls(n)):
            msg[i] ^= (i * 29 + 1) & 0xFF
            ct, tag = seal(ossl, p, key, pat(p["nonce"], NONCE_AT + i), pat(12, AAD_AT), bytes(msg[:n]))
            rows.append(b"\0" + (tag if what == "setup" else bytes(msg[:min(n, 16)]) if what == "open" else tag + ct[:16]))
        out[name] = {"calls": calls(n), "bytes": n, "key_bytes": keys[p["id"]], "fold": fold(rows)}
        if n > 64 and p["name"].startswith("aes-"):
            out[name]["fold_of_2"] = fold(rows[:2])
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
        pub = PUBLISHED[p["id"]](ossl, p)
        valid, changed, other, edge = pub["valid"], pub["changed"], pub["other"], pub["edge"]
        assert all(c["flags"] == {"ModifiedTag"} for c in changed)
        for c in pub["check"]:
            r = seal(ossl, p, c["key"], c["nonce"], c["aad"], c["msg"], len(c["tag"]))
            assert r == (c["ct"], c["tag"]) or (r is None and p["id"] == 2 and len(c["nonce"]) > 128), ("OpenSSL disagrees with a published case", p["name"], c["id"])
        for c in changed:      # the case is what its file says: the right ciphertext, another tag
            r = seal(ossl, p, c["key"], c["nonce"], c["aad"], c["msg"], len(c["tag"]))
            assert r[0] == c["ct"] and r[1] != c["tag"], ("a changed tag that is the right one", c["id"])
        # the boards' stored cases
        data = b"".join(struct.pack("<BBHHH", len(c["key"]), len(c["tag"]), len(c["nonce"]), len(c["aad"]), len(c["msg"]))
                        + c["key"] + c["nonce"] + c["aad"] + c["msg"] for c in edge)
        parts.append((p["id"], data, len(edge)))
        sets = []
        s0 = [b"\0" + c["ct"] + c["tag"] + b"\0" + c["msg"] for c in edge]
        sets.append(pub["edge_set"] + (s0,))
        sets += board_sets(ossl, p, p["keys"])
        expected.append({"primitive": p["name"], "id": p["id"], "vectors_bytes": len(data), "vectors_cases": len(edge),
                         "vectors_sha256": hashlib.sha256(data).hexdigest(),
                         "timed": timed(ossl, p),
                         "sets": [{"name": n, "source": s, "vectors": len(r), "fold": fold(r)} for n, s, r in sets]})
        subs = subsets(p)
        by_keys = [[{"vectors": len(r), "fold": fold(r)} for _, _, r in board_sets(ossl, p, k)] for k in subs]
        if len(subs) > 1:       # a library may take fewer lengths (aeadsets.py): the other sets by its key lengths, the stored cases one by one
            expected[-1]["by_keys"] = [{"key_lens": k, "sets": x} for k, x in zip(subs, by_keys)]
            expected[-1]["stored"] = [{"key_len": len(c["key"]), "nonce_len": len(c["nonce"]), "answer": a.hex()}
                                      | ({"tag_len": len(c["tag"])} if p["id"] == 3 else {}) for c, a in zip(edge, s0)]
        # the host's tables
        g = generated(ossl, p, HOST_LENGTHS, p["keys"])
        key, nonce, aad, msg = pat(p["keys"][0], KEY_AT), pat(p["nonce"], NONCE_AT), pat(12, AAD_AT), pat(4096, MSG_AT)
        big = seal(ossl, p, key, nonce, aad, msg)
        T = p["tag"]
        host += [f"/* {p['name']} */", table(T + "_VALID", valid), table(T + "_CHANGED", changed), *([table(T + "_MORE", pub["more"])] if pub["more"] else []),
                 table(T + "_EDGE", edge), *([table(T + "_COUNTER", [dict(c, aad=b"", tag=b"") for c in pub["counter"]])] if pub["counter"] else []),
                 carr(T + "_GEN", b"".join(ct + tag for *_, ct, tag in g)), carr(T + "_LONG", big[0] + big[1]),
                 f"/* board sets 1 to 4 per set of key lengths a library may take: {', '.join('+'.join(map(str, k)) for k in subs)} bytes */",
                 f"static const struct aead_sets {T}_SETS[] = {{\n" + ",\n".join(
                     f"{{ {sum(1 << (k // 8) for k in ks)}u, {{ " + ", ".join(str(x["vectors"]) for x in xs) + " }, { " + ", ".join(
                         "{ " + ",".join(str(b) for b in bh(x["fold"])) + " }" for x in xs) + " } }" for ks, xs in zip(subs, by_keys)) + "\n};",
                 f"#define {T}_OTHER_NONCE {len(other)}u", carr(T + "_PART_SHA256", bh(expected[-1]["vectors_sha256"]))]
        if p["id"] == 2:
            host.append(f"#define {T}_FAR {FAR}u\n/* per key length: the SHA-256 of the ciphertext and the tag of a message of that length */\n"
                        + carr(T + "_FAR_SHA256", b"".join(hashlib.sha256(b"".join(seal(ossl, p, pat(k, KEY_AT), nonce, aad, pat(FAR, MSG_AT)))).digest()
                                                           for k in p["keys"])))
        if p["id"] == 3:
            host += ccm_tables(ossl, p)
        said.append(f"{p['name']}: {len(valid)} valid, {len(changed)} changed tags, {pub['said']}; {len(edge)} stored cases, {len(data)} bytes; board sets {', '.join(str(len(r)) for _, _, r in sets)}")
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
        "/* the board sets 1 to 4 for one set of key lengths (AEAD_KEY()): the number of cases and the fold of each */",
        "struct aead_sets { uint32_t key_lens, counts[4]; uint8_t folds[4][32]; };", f"#define HOST_AEAD_LENGTHS {HOST_LENGTHS}u", carr("AEAD_BLOCK", block)] + host) + "\n")
    json.dump({"openssl": ossl.version, "block_bytes": len(block), "block_sha256": hashlib.sha256(block).hexdigest(),
               "primitives": expected}, open(os.path.join(out, "kat_aead_expected.json"), "w"), indent=1)
    print(f"gen-aead: {ossl.version} agrees with every valid published case it takes; the block has {len(block)} bytes; " + "; ".join(said))


def main_nist(name, out):
    os.makedirs(out, exist_ok=True)
    ossl = OpenSSL()
    nist, n, refused = NIST[name][0](ossl, next(p for p in PRIMS if p["name"] == name))
    open(os.path.join(out, NIST[name][1]), "wb").write(nist)
    print(f"gen-aead: {ossl.version} agrees with NIST's CAVP files for {name.upper()}: {n} cases, {refused} to be refused")


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) != (3 if a[:1] == ["--nist"] else 1) or (len(a) == 3 and a[1] not in NIST):
        sys.exit(__doc__)
    main_nist(a[1], a[2]) if a[0] == "--nist" else main(a[0])
