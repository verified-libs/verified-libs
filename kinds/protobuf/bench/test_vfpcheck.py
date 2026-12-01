"""A test of onepb.py's vfp_check() (soft float everywhere: no image may hold a floating-point instruction), in the
toolchain image: the same C file built for the Cortex-M4 with the FPU (-mfloat-abi=softfp -mfpu=fpv4-sp-d16) must be
refused, and built as the images are (-mfloat-abi=soft) must pass; rust_flags() gives -fpregs to the cores with an FPU
only. Usage (in the toolchain image, the repository at /work): python3 -I bench/test_vfpcheck.py   exit 0: as expected
"""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import onepb   # noqa: E402

SRC = "float scale(float a, float b) { return a * b + 1.5f; }\ndouble twice(double x) { return x * 2.0; }\n"
fails = 0
with tempfile.TemporaryDirectory() as t:
    open(f"{t}/plant.c", "w").write(SRC)
    for name, flags, want in (("with the FPU", ["-mfloat-abi=softfp", "-mfpu=fpv4-sp-d16"], True),
                              ("soft float", ["-mfloat-abi=soft"], False)):
        o = f"{t}/plant-{want}.o"
        subprocess.run(["arm-none-eabi-gcc", "-mcpu=cortex-m4", "-mthumb", "-O2", *flags, "-c", f"{t}/plant.c", "-o", o],
                       check=True)
        try:
            onepb.vfp_check([o])
            refused = False
        except SystemExit:
            refused = True
        ok = refused == want
        fails += not ok
        print(("ok   " if ok else "FAIL ") + f"a planted object built {name}: {'refused' if refused else 'passed'}")
flags = {c: onepb.rust_flags(c) for c in ("cortex-m0plus", "cortex-m4", "cortex-m7", "cortex-m33")}
ok = all(("-fpregs" in f) == (c != "cortex-m0plus") for c, f in flags.items())
fails += not ok
print(("ok   " if ok else "FAIL ") + f"rust_flags: {flags}")
print(f"{fails} failed" if fails else "all as expected")
sys.exit(1 if fails else 0)
