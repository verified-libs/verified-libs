"""The proof of map_sizes()'s change (kinds/crypto/bench/onecrypto.py, tools-v1.21.34): only the linked part of a link map is
counted (until then the sections --gc-sections discarded, which the map lists first in the same form, were counted too),
and neither the adapter's descriptor nor strings are, as in the pools, timers and protobuf kinds.

  tools-v1.21.34-sizes.py maps BUILT BEFORE AFTER   every link map of a built tree (kinds/crypto/build/one) through both forms (two
        onecrypto.py.tools); each counted section of the new form lies in an allocated section of the ELF, so none at
        address 0 or discarded, and none overlaps another; the values of all placements of a configuration
  tools-v1.21.34-sizes.py images BUILT OLD          the images and bundles of two built trees (kinds/crypto/build/v2) are the same
        bytes, and BUILT's manifests carry the new form's sizes
  tools-v1.21.34-sizes.py elf BUILT AFTER           in the toolchain container: placement 0's flash bytes against the symbols of the
        linked ELF that neither the harness's objects nor the C library define; what they do not cover, by its kind: "K" a
        table of that name (our reference has one too, so the name does not tell them apart), "unnamed" (Rust's constants
        without a symbol), "padding" in code sections; then what is not counted: the descriptor and the strings
  tools-v1.21.34-sizes.py others BUILT              placement 0: the linked sections of every other object (harness, reference, C library,
        libgcc) that not every image of the board has with the same bytes: code a library alone pulls in would show here
No board. Exit 1 when something is not as it says."""
import collections, glob, json, os, re, struct, subprocess, sys

LINE = re.compile(r"^ (\.(?:text|rodata|data|bss)\S*)(?:\s+(0x[0-9a-f]+)\s+(0x[0-9a-f]+)\s+(\S+))?\s*$")
REST = re.compile(r"^\s+(0x[0-9a-f]+)\s+(0x[0-9a-f]+)\s+(\S+)\s*$")
BOARDS = ("nrf5340", "rp2350", "samd20", "stm32g0b1", "stm32g474", "stm32h723")


def form(path):
    text = "".join(ln.split("\t", 1)[1] if "\t" in ln else ln for ln in open(path))
    ns = {"re": re}
    exec(text[text.index("def map_sizes("):].split("\n\n\n")[0], ns)
    return ns["map_sizes"]


def linked(mapfile):
    """[(address, size, section, object)] of the configuration's sections in the map's linked part, the descriptor and the
    strings among them"""
    lines, out = open(mapfile).read().split("Linker script and memory map", 1)[1].split("\n"), []
    for i, ln in enumerate(lines):
        m = LINE.match(ln)
        if not m:
            continue
        sec, a, z, obj = m.groups()
        if a is None:
            n = REST.match(lines[i + 1]) if i + 1 < len(lines) else None
            if not n:
                continue
            a, z, obj = n.groups()
        if int(z, 16) and (re.search(r"\((adapter_[^)]*|lib_[^)]*)\.o\)$", obj) or re.search(r"libvl_[^/]*\.a\(", obj)):
            out.append((int(a, 16), int(z, 16), sec, obj))
    return sorted(out)


def left_out(sec, ad):
    return "strings" if sec.startswith(".rodata.str") else "descriptor" if sec.rsplit(".", 1)[-1] == ad else ""


def allocated(elf):
    d = open(elf, "rb").read()
    so, n = struct.unpack_from("<I", d, 32)[0], struct.unpack_from("<H", d, 48)[0]
    return [(a, a + z) for _, _, f, a, _, z in (struct.unpack_from("<6I", d, so + 40 * i) for i in range(n)) if f & 2 and z and a]


def maps(built, before, after):
    old, new, tab, bad, n = form(before), form(after), collections.defaultdict(set), 0, 0
    for m in sorted(glob.glob(f"{built}/kinds/crypto/build/one/*/one/*/fw.map")):
        n += 1
        b, ad = m.split("/build/one/")[1].split("/")[0], re.sub(r"-p\d+-.*", "", os.path.basename(os.path.dirname(m)))
        o, w, al = old(m), new(m, ad), allocated(os.path.join(os.path.dirname(m), "fw.elf"))
        secs = [x for x in linked(m) if not left_out(x[2], ad)]
        ok = (all(any(x <= a and a + z <= y for x, y in al) for a, z, _, _ in secs) and all(p[0] + p[1] <= q[0] for p, q in zip(secs, secs[1:]))
              and w["flash_bytes"] == sum(z for _, z, s, _ in secs if not s.startswith(".bss"))
              and w["ram_bytes"] == sum(z for _, z, s, _ in secs if s.startswith((".bss", ".data"))))
        if not ok:
            bad += 1
            print("BAD", m)
        tab[ad[8:], b].add((o["flash_bytes"], w["flash_bytes"], o["ram_bytes"], w["ram_bytes"]))
    print("configuration\t" + "\t".join(BOARDS) + "\t(flash before -> after; ram before -> after where not 0)")
    for ad in sorted({a for a, _ in tab}):
        print(ad + "\t" + "\t".join(" / ".join(f"{o} -> {w}" + (f" (ram {p} -> {q})" if p or q else "") for o, w, p, q in sorted(tab.get((ad, b), ()))) or "-"
                                    for b in BOARDS))
    print(f"{n} maps, {bad} not as the ELF; one value per configuration and board: {all(len(v) == 1 for v in tab.values())}")
    return bad


def images(built, old):
    tot = bad = 0
    for b in BOARDS:
        man = [{os.path.basename(f): json.load(open(f)) for f in glob.glob(f"{t}/kinds/crypto/build/v2/{b}/bundle*.json")} for t in (built, old)]
        n, o = ({(i["adapter"], i["place"]): i for m in x.values() for i in m["images"]} for x in man)
        same = sum(n[k]["image_sha256"] == o[k]["image_sha256"] and n[k]["sha256"] == o[k]["sha256"] for k in n)
        bund = sum(man[0][f]["bundle_sha256"] == man[1][f]["bundle_sha256"] for f in man[0])
        size = 0
        for (ad, p), i in n.items():
            m, = glob.glob(f"{built}/kinds/crypto/build/one/{b}/one/{ad}-p{p}-*/fw.map")
            size += i["sizes"]["flash_bytes"] == sum(z for _, z, s, _ in linked(m) if not s.startswith(".bss") and not left_out(s, ad))
        tot += len(n)
        bad += n.keys() != o.keys() or not same == size == len(n) or bund != len(man[1])
        print(f"{b}: {same} of {len(o)} images (bytes and ELF) and {bund} of {len(man[1])} bundles the same; {size} manifests with the linked size")
    print(f"{tot} images, {bad} boards not as said")
    return bad


def elf(built, after):
    def nm(*a):
        return [ln.split() for ln in subprocess.run(["arm-none-eabi-nm", *a], capture_output=True, text=True).stdout.splitlines()]
    new, bad = form(after), 0
    for d in sorted(glob.glob(f"{built}/kinds/crypto/build/one/*/one/*-p0-*")):
        up, ad = os.path.dirname(os.path.dirname(d)), re.sub(r"-p\d+-.*", "", os.path.basename(d))[8:]
        text = open(d + "/fw.map").read().split("Linker script and memory map", 1)[1]
        har = set()
        for o in [f"{up}/{x}.o" for x in ("kat", "ref_sha256", "startup")] + [d + "/main.o"] + sorted(set(re.findall(r"^LOAD (/usr/\S+)", text, re.M))):
            har |= {f[-1] for f in nm("--defined-only", o) if len(f) >= 3}
        cov = set()
        for f in nm("-S", "--defined-only", d + "/fw.elf"):
            if len(f) == 4 and f[2] in "tTrRdDwWvV" and f[3] not in har:
                a = int(f[0], 16) & (~1 if f[2] in "tTwW" else ~0)
                cov.update(range(a, a + int(f[1], 16)))
        left, inside, out = collections.Counter(), set(), collections.Counter()
        for a, z, s, _ in linked(d + "/fw.map"):
            why = left_out(s, "adapter_" + ad)
            if why:
                out[why] += z
                cov.difference_update(range(a, a + z))
            elif not s.startswith(".bss"):
                inside.update(range(a, a + z))
                left["padding" if s.startswith(".text") else "K" if re.search(r"\.K(\.\d+)?$", s) else "unnamed"] += sum(
                    x not in cov for x in range(a, a + z))
        w = new(d + "/fw.map", "adapter_" + ad)["flash_bytes"]
        ok = not cov - inside and len(cov) + sum(left.values()) == w and out["descriptor"] == 40
        bad += not ok
        print(f"{'ok ' if ok else 'BAD'} {os.path.basename(up)}\t{ad}\tflash {w} = {len(cov)} with a symbol" + "".join(f" + {v} {k}" for k, v in sorted(left.items()) if v)
              + "\tnot counted: " + ", ".join(f"{k} {v}" for k, v in sorted(out.items())))
    print(f"{bad} not as the ELF")
    return bad


def others(built):
    line = re.compile(r"^ (\.\S*)(?:\s+(0x[0-9a-f]+)\s+(0x[0-9a-f]+)\s+(\S.*))?\s*$")
    rest, bad = re.compile(r"^\s+(0x[0-9a-f]+)\s+(0x[0-9a-f]+)\s+(\S.*)$"), 0
    for b in BOARDS:
        per = {}
        for m in sorted(glob.glob(f"{built}/kinds/crypto/build/one/{b}/one/*-p0-*/fw.map")):
            t, got = open(m).read().split("Linker script and memory map", 1)[1].split("\n"), collections.Counter()
            for i, ln in enumerate(t):
                k = line.match(ln)
                if not k:
                    continue
                s, a, z, o = k.groups()
                if a is None:
                    n = rest.match(t[i + 1]) if i + 1 < len(t) else None
                    if not n:
                        continue
                    a, z, o = n.groups()
                if (not int(z, 16) or o.startswith("load address") or re.match(r"\.(debug|comment|ARM\.attributes|note)", s)
                        or re.search(r"\((adapter_[^)]*|lib_[^)]*)\.o\)$", o) or re.search(r"libvl_[^/]*\.a\(", o)):
                    continue
                got[o.rsplit("/", 1)[-1], s] += int(z, 16)
            per[os.path.basename(os.path.dirname(m)).split("-p0-")[0][8:]] = got
        same = set.intersection(*(set(x.items()) for x in per.values()))
        diff = {ad: sorted((o, s, z) for (o, s), z in x.items() if ((o, s), z) not in same) for ad, x in per.items()}
        code = {ad: [x for x in v if not x[1].startswith(".rodata.str")] for ad, v in diff.items()}
        bad += any(code.values())
        libc = sorted({o for (o, s), _ in same if ".a(" in o})
        print(f"{b}: {len(per)} images; {len(same)} sections of other objects in every image, {sum(z for _, z in same)} bytes (of the "
              f"C library and libgcc: {', '.join(libc)}); in some only: {sorted({(o, s) for v in diff.values() for o, s, _ in v})}, "
              f"{min(z for v in diff.values() for _, _, z in v)} to {max(z for v in diff.values() for _, _, z in v)} bytes; code or constants: "
              f"{ {k: v for k, v in code.items() if v} or 'none'}")
    return bad


if __name__ == "__main__":
    f = {"maps": maps, "images": images, "elf": elf, "others": others}
    if len(sys.argv) < 3 or sys.argv[1] not in f:
        sys.exit(__doc__)
    sys.exit(1 if f[sys.argv[1]](*sys.argv[2:]) else 0)
