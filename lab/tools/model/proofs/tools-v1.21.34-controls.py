"""tools-v1.21.34: controls of onecrypto.py's rule for data behind the gap, on wolfCrypt's real G0B1 images: the real check(), fed the
real symbols with one change at a time"""
import copy, glob, importlib.util, json, os, re, sys
sys.path.insert(0, "/work/kinds/crypto/bench"); os.chdir("/work/kinds/crypto/bench")
sp = importlib.util.spec_from_file_location("m", "/work/kinds/crypto/bench/onecrypto.py"); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
AD, B = "adapter_wolfssl_sha256", "stm32g0b1"
board = m.Board(B); arch = [f"/old/build/one/{B}/o/{AD}/objs.a"]
slots = {int(f[1]): f for f in (l.split() for l in open("/work/kinds/crypto/slots.txt")) if f and f[0] == AD}
jobs = []
for p in sorted(slots):
    seg, off, n = (int(x, 0) for x in slots[p][2:5])
    jobs.append(({"adapter": AD, "place": p, "base": board.fbase + (seg % board.per_bundle) * m.SEG + off, "slot_bytes": n}, f"/old/build/v2/{B}/img/{AD}-p{p}/fw.elf"))
real_syms, real_data = m.ob.symbols, m.data_symbols
def run(name, change=None, at=4, aligns=None):
    """change(name, size, address) -> address (or None: as it is), applied to the image at placement `at`"""
    state = {}
    if aligns: state["aligns"] = {AD: aligns}
    last = None
    try:
        for j, elf in jobs:
            j = dict(j); syms = real_syms(elf); data = real_data(elf)
            if change and j["place"] == at:
                new, d2 = [], set(data)
                lo = next(a for a, _, _, n in syms if n == '_bench_near_start')   # never the fixed part's own symbols
                for a, s, t, n in syms:
                    b = change(n, s, a) if a >= lo else None
                    if b is not None and s:
                        s2 = b[1]; b = b[0]
                        if (n, a) in d2: d2.discard((n, a)); d2.add((n, b))
                        new.append((b, s2, t, n))
                    else: new.append((a, s, t, n))
                syms = new; m.data_symbols = lambda e, d=d2: d
            else: m.data_symbols = lambda e, d=data: d
            m.check(board, j, elf, syms, state, arch)
            last = max(last or (0, 0, 0), (j["data_slack"], j["data_align"], j["place_slack"]))
        print(f"{name}: PASSES, data_slack {last[0]}, data_align {last[1]}; place_slack {last[2]}")
    except SystemExit as e:
        print(f"{name}: REFUSED: {str(e).split('fw.elf: ')[-1][:190]}")
F, F2 = "wc_Sha256Update", "wc_Sha256Hash"
print("K in the objects:", m.data_aligns(arch).get(("K", 256)))
run("0 the real images")
run("1 code displaced by 8", lambda n, s, a: (a + 8, s) if n == F else None)
run("2 code displaced by 24, less than K's alignment", lambda n, s, a: (a + 24, s) if n == F2 else None)
run("3 K displaced by its own alignment more (on its boundary)", lambda n, s, a: (a + 32, s) if n == "K" else None)
run("4 K displaced by less, off its boundary", lambda n, s, a: (a - 8, s) if n == "K" else None)
run("5 data of alignment 8 displaced by 16 more", lambda n, s, a: (a + 16, s) if n == AD else None)
run("6 K of another size", lambda n, s, a: (a, s + 4) if n == "K" else None)
run("7 K off its boundary in the first image only", lambda n, s, a: (a + 4, s) if n == "K" else None, at=0)
run("8 two alignments known for K", None, aligns={("K", 256): {(32, 0), (4, 0)}})
run("9 the adapter's code displaced by 4 (before the gap: exact)", lambda n, s, a: (a + 4, s) if n == "update" else None)
