#!/usr/bin/env python3
"""crcsizecheck.py KIND_DIR OUT COPY.json...: inside the toolchain image, the configurations' copies of the CRC sizes
records (configs/<id>/records/crc-sizes/<core>.json, lab/tools/model/shared_copies.py) rebuilt one configuration at a
time, as cross.sh builds it (its flags, the empty program of the same build, -Os and -O2; a board's CRC unit at -O2 with
its board's flags), from the objects this joined tree has (bench/onecrc.py's lists: the tools' and the libraries'
present), and counted as sizes.py counts (code, table, ram, flash, symbols). A copy matches when its row is the
rebuilt one at every optimisation level it holds. Writes OUT/<n>.json per copy: {copy, rebuilt}. The pins are
compared by crcsizecheck.sh."""
import json, os, subprocess, sys

KIND, OUT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
COPIES = [os.path.abspath(x) for x in sys.argv[3:]]
os.chdir(KIND)   # cross.sh's own paths (relative to the kind, the libraries at LIBS), so that every byte is as it builds
sys.path.insert(0, KIND)
import sizes as S   # noqa: E402
LIBS = os.environ.get("LIBS", "/libs")
GEN = "build/gen/src"
INC = (f"-I. -I{LIBS}/etl/include -I{LIBS}/zlib -I{LIBS}/libcrc/include -Ishims/zephyr -I{LIBS}/zephyr/include "
       f"-Ishims/acecrc -I{LIBS}/acecrc/src -I{LIBS}/crcpp/inc -I{GEN}").split()
INC += [f"-I{LIBS}/crac/include"]   # CRaC (lib/crac)
FW = "../../firmware/common"
CPU = {"m0plus": ("cortex-m0plus", "thumbv6m-none-eabi"), "m4": ("cortex-m4", "thumbv7em-none-eabi"),
       "m7": ("cortex-m7", "thumbv7em-none-eabi"), "m33": ("cortex-m33", "thumbv8m.main-none-eabi")}


def sh(cmd, **kw):
    subprocess.run(cmd, check=True, **kw)


def lists():
    """onecrc.py's lists of this joined tree (the tools' files and the libraries' present), without the board unit"""
    src = open("bench/onecrc.py").read()
    env = {"LIBS": LIBS, "GEN": GEN}
    out = {}
    for name in ("OWN_C", "OWN_CXX", "LIB_C", "LIB_CXX"):
        i = src.index(f"\n{name} = [")
        j = src.index("]\n", i)
        out[name] = [eval(x.strip().rstrip(","), {}, env) for x in src[i + len(name) + 5:j].splitlines() if x.strip()
                     and not x.strip().startswith("#")]
    out["OWN_C"] = [f for f in out["OWN_C"] if f != "adapter_hw.c"]
    return out


def build(d, arch, opt, key, L, board_flags=None):
    os.makedirs(f"{d}/o", exist_ok=True)
    cf = arch + [opt, "-g", "-Wall", "-Wextra", "-Wno-unused-function", "-DNDEBUG", "-DCRC_ONESHOT_ONLY", "-ffreestanding",
                 "-ffunction-sections", "-fdata-sections"] + (board_flags or []) + INC
    objs = []
    if board_flags is None:
        for f in L["OWN_C"] + L["LIB_C"]:
            src = f
            o = f"{d}/o/" + src.strip("/").replace("/", "_") + ".o"
            sh(["arm-none-eabi-gcc"] + cf + ["-std=c11", "-w", "-c", src, "-o", o]); objs.append(o)
        for f in L["OWN_CXX"] + L["LIB_CXX"]:
            src = f
            o = f"{d}/o/" + src.strip("/").replace("/", "_") + ".o"
            sh(["arm-none-eabi-g++"] + [x for x in cf if x != "-ffreestanding"] +
               ["-std=c++20", "-fno-exceptions", "-fno-rtti", "-fno-threadsafe-statics", "-w", "-c", src, "-o", o]); objs.append(o)
    else:
        o = f"{d}/o/adapter_hw.o"
        sh(["arm-none-eabi-gcc"] + cf + ["-std=c11", "-w", "-c", "adapter_hw.c", "-o", o]); objs.append(o)
    extra = []
    if key == "rust_crc32_table1":
        cpu, rt = CPU[d.split("/")[-2]]
        d = os.path.abspath(d)
        env = dict(os.environ, CARGO_PROFILE_RELEASE_OPT_LEVEL=opt[2:], RUSTFLAGS=f"-C target-cpu={cpu}")
        sh(["cargo", "build", "-q", "--offline", "--locked", "--release", "--target", rt, "--target-dir", f"{d}/rust"],
           cwd="rust", env=env)
        extra = [f"{d}/rust/{rt}/release/libvl_crc_rust.a"]
    ld = ["arm-none-eabi-g++"] + arch + [opt, "--specs=nano.specs", "--specs=nosys.specs", "-Wl,--gc-sections"]
    sh(["arm-none-eabi-gcc"] + cf + ["-std=c11", "-c", "cross_main.c", "-o", f"{d}/o/main_none.o"])
    sh(ld + ["-o", f"{d}/none.elf", f"{d}/o/main_none.o"])
    one = key if board_flags is not None else "adapter_" + key
    sh(["arm-none-eabi-gcc"] + cf + ["-std=c11", f"-DONE={one}", "-c", "cross_main.c", "-o", f"{d}/o/main_one.o"])
    sh(ld + ["-o", f"{d}/one.elf", f"{d}/o/main_one.o"] + objs + extra)
    code, table, ram, names = S.counted(S.syms(f"{d}/none.elf"), S.syms(f"{d}/one.elf"))
    return {"code": code, "table": table, "ram": ram, "flash": S.flash(f"{d}/one.elf") - S.flash(f"{d}/none.elf"), "symbols": names}


L = lists()
os.makedirs(OUT, exist_ok=True)
for n, cp in enumerate(COPIES):
    rec = json.load(open(cp))
    core = rec["core"]
    cpu, _ = CPU[core]
    arch = [f"-mcpu={cpu}", "-mthumb", "-mfloat-abi=soft"]
    work = os.path.join("build/xcheck", str(n))
    rebuilt = {"rows": {}, "boards": {}}
    for key, row in rec["rows"].items():
        rebuilt["rows"][key] = {opt: build(f"{work}/{core}/{opt}", arch, "-" + opt, key, L) for opt in row}
    for b, units in rec.get("boards", {}).items():
        mk = open(f"{FW}/{b}/board.mk").read()
        barch = [l.split("=", 1)[1].split() for l in mk.splitlines() if l.replace(" ", "").startswith("ARCH=")][0]
        bf = ["-Wno-missing-field-initializers", "-Ibench", f"-I{FW}/{b}", f"-I{FW}"]
        for ad in units:
            rebuilt["boards"].setdefault(b, {})[ad] = build(f"{work}/board-{b}/O2", barch, "-O2", ad, L, bf)
    json.dump({"copy": cp, "rebuilt": rebuilt}, open(os.path.join(OUT, f"{n}.json"), "w"), indent=1, sort_keys=True)
