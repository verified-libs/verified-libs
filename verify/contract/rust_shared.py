#!/usr/bin/env python3
"""rust_shared.py OUT ARCHIVE...: the symbols that more than one library's Rust crate archive defines, which the contract
binary may take once (tools-v1.19.2, the reviewer's rule of 2026-12-15). Each archive is one library's crate
(firmware/rust-adapters/<crate>, libvl_rust_<crate>.a); its members are its own crate's objects (named vl_rust_<crate>-...)
and those of the toolchain (core, compiler_builtins, ...) and its dependencies.

A symbol defined in more than one archive is weakened (written to OUT, for objcopy --weaken-symbols) only when
  - every definition of it lies in a member that is not the defining crate's own (the toolchain, a dependency), or
  - it is one of common/'s named symbols, which every crate compiles from the same source (common/head.rs: the panic
    handler; common/cs.rs: the critical-section pair).
A double definition in the crates' own members outside that list stops: printed, exit 1, so that no library's own adapter
code can be resolved to another library's. Prints the split (toolchain, dependencies, common's named ones, own)."""
import collections
import os
import re
import subprocess
import sys

COMMON = (re.compile(r"rust_begin_unwind$"), re.compile(r"^_critical_section_1_0_(acquire|release)$"))
TOOLCHAIN = {"core", "compiler_builtins", "alloc", "std", "panic_abort", "panic_unwind", "rustc_std_workspace_core"}

out, archives = sys.argv[1], sys.argv[2:]
defs = collections.defaultdict(list)          # symbol -> [(crate, member kind, member)]
for a in archives:
    crate = re.sub(r"^libvl_rust_|\.a$", "", os.path.basename(a))
    text = subprocess.run(["nm", "-A", "-g", "--defined-only", a], capture_output=True, text=True, check=True).stdout
    for line in text.splitlines():
        m = re.match(r"^(.*?):(.*?):\s*[0-9a-fA-F]*\s+([A-Za-z])\s+(\S+)$", line)
        if not m or m.group(3) not in "TDBRVW":
            continue
        member, sym = m.group(2), m.group(4)
        name = member.split("-", 1)[0]
        # members named by a hash only (e.g. 45c91108d938afe8-absvdi2.o) are compiler-rt's C intrinsics in compiler_builtins
        tool = name in TOOLCHAIN or re.fullmatch(r"[0-9a-f]{16}", name) is not None
        kind = "own" if name == f"vl_rust_{crate}" else "toolchain" if tool else "dependency"
        defs[sym].append((crate, kind, member))
weak, split, own = [], collections.Counter(), []
for sym, ds in sorted(defs.items()):
    if len({c for c, _, _ in ds}) < 2:
        continue
    kinds = {k for _, k, _ in ds}
    if any(p.search(sym) for p in COMMON):
        split["common's named"] += 1; weak.append(sym)
    elif "own" in kinds:
        own.append((sym, sorted({c for c, k, _ in ds if k == "own"})))
    else:
        split["toolchain" if kinds == {"toolchain"} else "dependencies"] += 1; weak.append(sym)
split["own"] = len(own)
print("rust_shared: " + ", ".join(f"{k} {split[k]}" for k in ("toolchain", "dependencies", "common's named", "own")))
if own:
    for sym, cs in own:
        print(f"rust_shared: STOP: {sym} defined by the own code of {', '.join(cs)}")
    sys.exit(1)
open(out, "w").write("".join(s + "\n" for s in weak))
