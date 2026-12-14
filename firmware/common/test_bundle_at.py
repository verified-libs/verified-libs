#!/usr/bin/env python3
"""test_bundle_at.py: bundle.py --at (the reviewer's ruling of 2026-12-14) on a made-up firmware of three libraries, in
the toolchain image (arm-none-eabi-gcc; no board): (1) the images built at the bases of bundle.py's own layout are the
same bytes, and with --at-whole the bundle (boot stub and images) is the same; (2) a part of the images without
--at-whole: those images, no bundle; (3) a library whose source is not in the tree is named absent, the others the
same, no bundle put together; (4) another build failure still stops; (5) no image at all stops.
Usage: python3 -I test_bundle_at.py   (IMG: the toolchain image, default verified-libs/toolchain:2026-11-13)  exit 0: as expected"""
import json, os, shutil, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__))
IMG = os.environ.get("IMG", "verified-libs/toolchain:2026-11-13")
fails = 0
MAKEFILE = r"""BOARD = madeup
ARCH = -mcpu=cortex-m4 -mthumb
LDSCRIPT = board.ld
.DEFAULT_GOAL := all
print-%: ; @echo $($*)
all: build/lib$(ONLY)/fw.elf
build/lib%/fw.elf: lib%.c
	mkdir -p build/lib$*
	printf 'MEMORY { FLASH (rx) : ORIGIN = %s, LENGTH = %s\n RAM (rwx) : ORIGIN = 0x20000000, LENGTH = 16K }\nSECTIONS { .text : { *(.text*) *(.rodata*) } > FLASH .bss (NOLOAD) : { *(.bss*) *(COMMON) } > RAM }\n' $(SLOT_BASE) $(SLOT_LEN) > build/lib$*/slot.ld
	arm-none-eabi-gcc $(ARCH) -O2 -nostdlib -ffreestanding -Wl,-n -T build/lib$*/slot.ld -e start $< -o $@
"""


def check(name, cond):
    global fails
    print(("ok   " if cond else "FAIL ") + name)
    fails += not cond


def firmware(d, drop=(), broken=()):
    os.makedirs(d)
    open(os.path.join(d, "Makefile"), "w").write(MAKEFILE)
    open(os.path.join(d, "board.ld"), "w").write(
        "MEMORY {\n  FLASH (rx) : ORIGIN = 0x08000000, LENGTH = 64K\n  RAM (rwx) : ORIGIN = 0x20000000, LENGTH = 16K\n}\n")
    for n in range(3):
        if n in drop:
            continue
        src = ("volatile unsigned vl_select[8];\n"
               f"void start(void) {{ unsigned s = {n}; for (int i = 0; i < {n * 40 + 10}; i++) {{ s = s * 1103515245u + {n}; "
               "vl_select[i & 7] = s; } for (;;) ; }\n")
        if n in broken:
            src += "this is not C\n"
        open(os.path.join(d, f"lib{n}.c"), "w").write(src)
    return d


def bundle(d, *args):
    r = subprocess.run(["podman", "run", "--rm", "--network", "none", "-v", f"{d}:/w:Z", "-v", f"{H}:/common:ro,Z", "-w", "/w",
                        IMG, "python3", "-I", "/common/bundle.py", "--sel-symbol", "vl_select", "--sel-from-end", "16"]
                       + list(args), capture_output=True, text=True)
    j = os.path.join(d, "build", "bundle.json")
    return r.returncode, r.stdout + r.stderr, (json.load(open(j)) if os.path.isfile(j) else None)


def same(a, b, libs):
    return all(a["libs"][l][k] == b["libs"][l][k] for l in libs for k in ("base", "bytes", "image_sha256", "bundle"))


t = tempfile.mkdtemp(dir=os.environ.get("TMPDIR"))
try:
    rc, out, n = bundle(firmware(os.path.join(t, "n")), "--libs", "0-2")
    check("the layout of bundle.py itself is built", rc == 0 and n and len(n["libs"]) == 3)
    if not n:
        print(out[-1500:]); sys.exit(1)
    at = ",".join(f"{l}={x['base']}:{x['bundle']}" for l, x in sorted(n["libs"].items()))
    rc, out, w = bundle(firmware(os.path.join(t, "w")), "--libs", "0-2", "--at", at, "--at-whole")
    check("(1) at the layout's bases: the same images", rc == 0 and same(n, w, ["0", "1", "2"]))
    check("(1) with --at-whole: the same bundle (boot stub and images)",
          rc == 0 and w["bundles"][0]["sha256"] == n["bundles"][0]["sha256"] and w["bundles"][0]["boot_sha256"] == n["bundles"][0]["boot_sha256"])
    part = ",".join(x for x in at.split(",") if not x.startswith("1="))
    rc, out, p = bundle(firmware(os.path.join(t, "p")), "--libs", "0,2", "--at", part)
    check("(2) a part without --at-whole: its images the same, no bundle", rc == 0 and same(n, p, ["0", "2"]) and p["bundles"] == [])
    rc, out, a = bundle(firmware(os.path.join(t, "a"), drop=(1,)), "--libs", "0-2", "--at", at, "--at-whole")
    check("(3) a library not in the tree: named absent, the others the same, no bundle",
          rc == 0 and a["at"]["absent"] == [1] and same(n, a, ["0", "2"]) and a["bundles"] == [] and "1" not in a["libs"])
    rc, out, f = bundle(firmware(os.path.join(t, "f"), broken=(2,)), "--libs", "0-2", "--at", at, "--at-whole")
    check("(4) another build failure stops (not named absent)", rc != 0 and "failed: make" in out)
    rc, out, z = bundle(firmware(os.path.join(t, "z"), drop=(0, 1, 2)), "--libs", "0-2", "--at", at)
    check("(5) no image at all stops", rc != 0 and "no image built" in out)
finally:
    shutil.rmtree(t, ignore_errors=True)
print(f"test_bundle_at: {fails} cases not as expected")
sys.exit(1 if fails else 0)
