#!/usr/bin/python3 -I
"""probe-rs for a test without a board: SI (environment) holds the state: held-<board>, sel-<board>, calls. A fault: SI/fail
holds "<board> <Nth read>" and that read gives errors 1 once."""
import hashlib, json, os, re, sys
S = os.environ["SI"]; B = os.environ["SI_BOARD"]; a = sys.argv[1:]
def rd(n, d=""):
    try: return open(os.path.join(S, n)).read()
    except OSError: return d
def wr(n, s): open(os.path.join(S, n), "w").write(s)
open(os.path.join(S, "calls-" + B), "a").write(" ".join(a)[:200] + "\n")
c = a[0]
def imgs(f):  # what a file holds: an ELF by its hash; the parts of the Pico 2 collect
    return hashlib.sha256(open(f, "rb").read()).hexdigest()
if c == "--version": print("probe-rs 0.0.0 (stand-in, no board)")
elif c == "verify":
    ok = rd("held-" + B) == imgs(a[-1]) or (B == "rp2350" and rd("parts-" + B).count("\n") and rd("elf-" + B) == a[-1] and rd("parts-" + B).count("\n") >= 3)
    if B == "rp2350": wr("elf-" + B, a[-1])
    if ok and B == "rp2350": wr("held-" + B, imgs(a[-1]))
    print("Verification successful" if ok else "Verification failed: contents differ")
elif c == "download":
    if "--preverify" not in a: open(os.path.join(S, "parts-" + B), "a").write(a[-1] + "\n")
    else: wr("held-" + B, imgs(a[-1]))
    print("Erase sector addr 0x0", file=sys.stderr); print("Finished in 0.01s")
elif c == "write":
    w = a[a.index("b32") + 1:]
    if len(w) > 2 and int(w[1], 16) == 0x564C4253: wr("sel-" + B, w[2] + " " + w[4])
elif c == "reset": pass
elif c == "read":
    n = int(a[-1])
    if n < 100: w = [0] * n
    else:
        base, nonce = (int(x, 16) for x in rd("sel-" + B).split())
        k = int(rd("reads-" + B, "0")) + 1; wr("reads-" + B, str(k))
        f = rd("fail").split(); err = 1 if f and f[0] == B and k == int(f[1]) else 0
        bid = ["nrf5340", "stm32g0b1", "stm32g474", "stm32h723", "samd20", "rp2350"].index(B) + 1
        w = [0x564C4235, 7, 1, 64000000, 1024, 2, 7]
        for l in range(2): w += [101, 121, 101 * 1024 + 20, 121, 1024] * 28 + [err if l else 0]
        w += [0, bid, 1, 10, base, nonce]
        assert len(w) == n, (len(w), n)
    print("20000000: " + " ".join(f"{x:08x}" for x in w))
else: sys.exit(f"stand-in: {c}?")
