#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Erik N (pxq.dk), for the verified-libs project
"""AES-GCM test vectors around the wrap of the 32-bit block counter (NIST SP 800-38D, inc32).

Usage: python3 gcm_wrap_vectors.py > aes_gcm_wrap_test.json      (a few seconds; Python 3.9 or later, standard library only)

With a 12-byte IV the counter cannot wrap inside a message that GCM allows. With any other IV length the first counter block
J0 is a GHASH value, so its low 32 bits can lie anywhere, and a message may cross 2^32. This script chooses J0 first and then
solves GHASH for the 16-byte IV that gives it, so that every case starts where it is wanted: 1 to 256 blocks before the wrap for
most of them, some far from it, with the upper 96 bits all ones, mixed or zero, and messages of 0 to 8,208 bytes.

279 cases: 3 key sizes x 3 kinds of upper bits x 31 pairs of start and length. All are valid: sealing must give ct and tag, opening
must give msg. The output has the form of Wycheproof's aes_gcm_test.json (testvectors_v1), with "j0" added to each case.
The random parts come from a fixed seed (SHA-256 of a counter), so every run writes the same file.

AES and GHASH are written out below and use nothing else. Before anything is printed they are checked against the known answers of
FIPS 197 (appendix C) and of test cases 4 and 6 of the GCM specification (McGrew and Viega)."""
import hashlib
import json
import sys


# --- AES, encryption only -------------------------------------------------------------------------------------------------
def _xtime(a):
    return (a << 1) ^ (0x11B if a & 0x80 else 0)


def _make_sbox():
    exp, log, x = [0] * 256, [0] * 256, 1
    for i in range(255):
        exp[i], log[x] = x, i
        x ^= _xtime(x)          # times 3, a generator
    box = [0x63]
    for a in range(1, 256):
        b = exp[(255 - log[a]) % 255]
        r = b
        for _ in range(4):
            b = ((b << 1) | (b >> 7)) & 0xFF
            r ^= b
        box.append(r ^ 0x63)
    return box


SBOX = _make_sbox()
# one table per column of the state: SubBytes and MixColumns together
_T0 = [(_xtime(s) << 24) | (s << 16) | (s << 8) | (_xtime(s) ^ s) for s in SBOX]
_T = [[((t >> r) | (t << (32 - r))) & 0xFFFFFFFF for t in _T0] for r in (0, 8, 16, 24)]


class AES:
    def __init__(self, key):
        nk = len(key) // 4
        w = [int.from_bytes(key[4 * i:4 * i + 4], "big") for i in range(nk)]
        sub = lambda v: sum(SBOX[(v >> s) & 255] << s for s in (24, 16, 8, 0))
        rcon = 1
        for i in range(nk, 4 * (nk + 7)):
            t = w[-1]
            if i % nk == 0:
                t = sub(((t << 8) | (t >> 24)) & 0xFFFFFFFF) ^ (rcon << 24)
                rcon = _xtime(rcon)
            elif nk == 8 and i % nk == 4:
                t = sub(t)
            w.append(w[i - nk] ^ t)
        self.w = w

    def encrypt(self, block):
        w, n = self.w, len(self.w) // 4 - 1
        s = [int.from_bytes(block[4 * i:4 * i + 4], "big") ^ w[i] for i in range(4)]
        for r in range(1, n):
            s = [_T[0][s[i] >> 24] ^ _T[1][(s[(i + 1) % 4] >> 16) & 255] ^ _T[2][(s[(i + 2) % 4] >> 8) & 255]
                 ^ _T[3][s[(i + 3) % 4] & 255] ^ w[4 * r + i] for i in range(4)]
        out = b""
        for i in range(4):
            v = (SBOX[s[i] >> 24] << 24 | SBOX[(s[(i + 1) % 4] >> 16) & 255] << 16
                 | SBOX[(s[(i + 2) % 4] >> 8) & 255] << 8 | SBOX[s[(i + 3) % 4] & 255])
            out += (v ^ w[4 * n + i]).to_bytes(4, "big")
        return out


# --- GCM ------------------------------------------------------------------------------------------------------------------
ONE = 1 << 127                  # the field's 1 in GCM's bit order


def mul(x, y):
    z = 0
    for i in range(127, -1, -1):
        if y >> i & 1:
            z ^= x
        x = (x >> 1) ^ (0xE1 << 120 if x & 1 else 0)
    return z


def inverse(h):                 # h^(2^128 - 2)
    r, e = ONE, h
    for _ in range(127):
        e = mul(e, e)
        r = mul(r, e)
    return r


def ghash(h, data):
    y = 0
    for i in range(0, len(data), 16):
        y = mul(y ^ int.from_bytes(data[i:i + 16], "big"), h)
    return y.to_bytes(16, "big")


def pad(b):
    return b + bytes(-len(b) % 16)


def bits(n):
    return (8 * n).to_bytes(8, "big")


def first_block(aes, iv):
    if len(iv) == 12:
        return iv + b"\0\0\0\1"
    h = int.from_bytes(aes.encrypt(bytes(16)), "big")
    return ghash(h, pad(iv) + bytes(8) + bits(len(iv)))


def seal(key, iv, aad, msg):
    aes = AES(key)
    h = int.from_bytes(aes.encrypt(bytes(16)), "big")
    j0 = first_block(aes, iv)
    n, ct = int.from_bytes(j0[12:], "big"), bytearray()
    for i in range(0, len(msg), 16):
        n = (n + 1) & 0xFFFFFFFF                          # inc32: the upper 96 bits stay
        ct += bytes(a ^ b for a, b in zip(msg[i:i + 16], aes.encrypt(j0[:12] + n.to_bytes(4, "big"))))
    s = ghash(h, pad(aad) + pad(bytes(ct)) + bits(len(aad)) + bits(len(ct)))
    return bytes(ct), bytes(a ^ b for a, b in zip(s, aes.encrypt(j0)))


def iv_for(key, j0):
    """the 16-byte IV with GHASH(IV || 0^64 || 128) = j0: ((IV * H) ^ L) * H = J0"""
    aes = AES(key)
    hi = inverse(int.from_bytes(aes.encrypt(bytes(16)), "big"))
    iv = mul(mul(int.from_bytes(j0, "big"), hi) ^ 128, hi).to_bytes(16, "big")
    assert first_block(aes, iv) == j0
    return iv


# --- known answers, before anything is written ----------------------------------------------------------------------------
def self_test():
    x = bytes.fromhex
    plain = x("00112233445566778899aabbccddeeff")
    for n, want in ((16, "69c4e0d86a7b0430d8cdb78070b4c55a"), (24, "dda97ca4864cdfe06eaf70a0ec0d7191"),
                    (32, "8ea2b7ca516745bfeafc49904b496089")):
        assert AES(bytes(range(n))).encrypt(plain) == x(want), "FIPS 197"
    key, aad = x("feffe9928665731c6d6a8f9467308308"), x("feedfacedeadbeeffeedfacedeadbeefabaddad2")
    msg = x("d9313225f88406e5a55909c5aff5269a86a7a9531534f7da2e4c303d8a318a721c3c0c95956809532fcf0e2449a6b525"
            "b16aedf5aa0de657ba637b39")
    assert seal(key, x("cafebabefacedbaddecaf888"), aad, msg)[1] == x("5bc94fbc3221a5db94fae95ae7121a47"), "GCM case 4"
    iv = x("9313225df88406e555909c5aff5269aa6a7a9538534f7da1e4c303d2a318a728c3c0c95156809539fcf0e2429a6b525416aedbf5a0de6a57"
           "a637b39b")
    assert seal(key, iv, aad, msg)[1] == x("619cc5aefffe0bfa462af43c1699d050"), "GCM case 6"


class Fixed:
    """a stream of bytes that is the same in every run"""
    def __init__(self, seed):
        self.seed, self.n, self.buf = seed, 0, b""

    def __call__(self, n):
        while len(self.buf) < n:
            self.buf += hashlib.sha256(self.seed + self.n.to_bytes(8, "big")).digest()
            self.n += 1
        out, self.buf = self.buf[:n], self.buf[n:]
        return out


STARTS = ((0xFFFFFFFF, (0, 1, 16, 17, 33, 4080, 4096, 4097, 8200)), (0xFFFFFFFE, (16, 17, 32, 33, 48)),
          (0xFFFFFF00, (4080, 4096, 4112, 4128, 8208)), (0xFFFFFF01, (4081, 8193)), (0xFFFFFFF0, (239, 240, 241, 256, 272)),
          (0x7FFFFFFF, (16, 40)), (0x00000000, (1, 4096, 4112)))


def groups():
    """the cases, as Wycheproof's file has its testGroups"""
    rnd, out, tc = Fixed(b"gcm-wrap-1"), [], 0
    for key_len in (16, 24, 32):
        tests = []
        for upper, name in ((b"\xff" * 12, "all ones"), (None, "mixed"), (bytes(12), "zero")):
            for low, lengths in STARTS:
                for i, n in enumerate(lengths):
                    key, j0 = rnd(key_len), (upper or rnd(12)) + low.to_bytes(4, "big")
                    iv, aad, msg = iv_for(key, j0), rnd((0, 13, 20)[i % 3]), rnd(n)
                    ct, tag = seal(key, iv, aad, msg)
                    tc += 1
                    to_wrap = 2 ** 32 - low
                    crosses = (n + 15) // 16 >= to_wrap
                    tests.append({"tcId": tc, "comment": f"J0 ends in {low:08x}, its upper 96 bits {name}: the counter "
                                  + ("wraps" if crosses else "does not wrap"), "flags": ["CounterWrap"] if crosses else [],
                                  "key": key.hex(), "iv": iv.hex(), "aad": aad.hex(), "msg": msg.hex(), "ct": ct.hex(),
                                  "tag": tag.hex(), "result": "valid", "j0": j0.hex()})
        out.append({"type": "AeadTest", "ivSize": 128, "keySize": 8 * key_len, "tagSize": 128, "tests": tests})
    return out


def main():
    self_test()
    g = groups()
    json.dump({"algorithm": "AES-GCM", "numberOfTests": sum(len(x["tests"]) for x in g), "testGroups": g}, sys.stdout, indent=1)
    print()


if __name__ == "__main__":
    main()
