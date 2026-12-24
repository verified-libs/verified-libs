#!/usr/bin/env python3
"""test_use_modes.py: use_modes.py (tools-v1.6) on made-up use files: what an ISR or two-interrupt campaign runs is
taken from the configurations' use files only (interrupts, modes, cores, zero-copy), with the bundle of exactly them
and the control; what the use files do not declare is refused. Usage: python3 test_use_modes.py   exit 0: as expected"""
import json, os, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__))
Q = {"quote": "made up", "where": "README:1"}
fails = 0


def check(name, cond):
    global fails
    print(("ok   " if cond else "FAIL ") + name)
    fails += not cond


def tree(t, uses):
    for i, (config, modes, cores, zc, irq) in uses.items():
        d = os.path.join(t, "libs", "x", "rb", "x", "configs", i); os.makedirs(d, exist_ok=True)
        json.dump({"config": config, "interrupts": Q if irq else None, "concurrent_contexts": Q,
                   "modes": {m: Q for m in modes}, "cores": {c: Q for c in cores}, "zero_copy": Q if zc else None},
                  open(os.path.join(d, "use.json"), "w"))


def run(t, test, ids):
    r = subprocess.run(["python3", "-I", os.path.join(H, "use_modes.py"), test, t, ids], capture_output=True, text=True)
    return r.returncode, dict(l.split("=", 1) for l in r.stdout.split("\n") if "=" in l)


with tempfile.TemporaryDirectory() as t:
    tree(t, {"a": ("lwrb (C)", ["SPSC"], ["1", "2"], True, True),
             "b": ("Zephyr ring_buf (C)", ["SPSC"], ["1"], True, True),
             "c": ("rigtorp SPSCQueue (C++)", ["SPSC"], ["1"], False, True),
             "d": ("ETL queue_mpmc_mutex (C++)", ["SPSC"], ["1"], False, False),
             "r": ("RIOT tsrb (C)", ["SPSC", "MPSC", "SPMC"], ["1"], False, True),
             "w": ("wizard97 + PRIMASK macros (C++)", ["SPSC"], ["1"], False, True),
             "m": ("pxq Topology::MPSC (C++)", ["MPSC"], ["1"], False, True),
             "s": ("pxq Topology::SPMC (C++)", ["SPMC"], ["1"], False, True),
             "o": ("pxq Topology::CrossCore MPSC, OneCoreLock (C++)", ["MPSC"], ["2"], False, True),
             "x": ("pxq Topology::CrossCore MPSC, LDREX/STREX lock (C++)", ["SPSC", "MPSC"], ["2"], False, True),
             "y": ("pxq Topology::CrossCore MPMC, SIO spinlock (C++)", ["SPSC", "MPSC", "SPMC", "MPMC"], ["2"], False, True),
             "p": ("DNedic lockfree spsc::BipartiteBuf (C++)", ["SPSC"], ["1"], True, True),
             "q": ("ETL bip_buffer_spsc_atomic (C++)", ["SPSC"], ["1"], True, True),
             "mi": ("micoring SPSC mode (C)", ["SPSC"], ["1"], True, True),
             "mp": ("micoring SPSC padded mode (C)", ["SPSC"], ["1"], True, True),
             "mh": ("micoring SPSC shadow mode (C)", ["SPSC"], ["1"], True, True),
             "mb": ("micoring SPSC padded + shadow mode (C)", ["SPSC"], ["1"], True, True),
             "z": ("pxq Topology::MPMC (C++)", ["MPSC", "SPMC", "MPMC"], ["1"], False, True),
             "zz": ("pxq Topology::MPMC (C++)", ["MPSC", "SPMC"], ["1"], False, True),
             "l": ("lwrb + PRIMASK lock (C)", ["SPSC", "MPSC", "SPMC", "MPMC"], ["1"], False, True)})
    rc, v = run(t, "isr", "a")
    check("isr: the bundle is the configuration and the control, its zero-copy and two-core modes declared",
          rc == 0 and v["LIBS"] == "'1'" and v["BUNDLE_LIBS"] == "'1,35'" and v["ISR_ZERO_COPY"] == "'1'" and v["ISR_TWO_CORES"] == "'1'")
    rc, v = run(t, "isr", "c")
    check("isr: no zero-copy, one core: neither runs", rc == 0 and v["ISR_ZERO_COPY"] == "'0'" and v["ISR_TWO_CORES"] == "'0'")
    check("isr: no interrupt use declared: refused", run(t, "isr", "d")[0] == 2)
    check("isr: zero-copy declared by one and not the other: refused", run(t, "isr", "b,c")[0] == 2)
    check("isr: different cores: refused", run(t, "isr", "a,b")[0] == 2)
    rc, v = run(t, "isr", "p,q")
    check("isr: the bipartite buffers (tools-v1.9): slots 45-46, BIP=1 derived, OWN=0, zero-copy",
          rc == 0 and v["LIBS"] == "'45,46'" and v["BUNDLE_LIBS"] == "'35,45,46'" and v["BIP"] == "'1'" and v["OWN"] == "'0'"
          and v["ISR_ZERO_COPY"] == "'1'")
    rc, v = run(t, "isr", "a")
    check("isr: an earlier slot: BIP=0", rc == 0 and v["BIP"] == "'0'")
    rc, v = run(t, "isr", "mb,mh,mi,mp")
    check("isr: micoring's four SPSC modes in one bundle: slots 9 and 48-50, MI=1 derived, DQ=0, zero-copy",
          rc == 0 and v["LIBS"] == "'9,48,49,50'" and v["BUNDLE_LIBS"] == "'9,35,48,49,50'" and v["MI"] == "'1'"
          and v["DQ"] == "'0'" and v["ISR_ZERO_COPY"] == "'1'")
    check("isr: micoring's SPSC mode alone: MI=0", run(t, "isr", "mi")[1]["MI"] == "'0'")
    rc, v = run(t, "mp", "r")
    check("mp: the modes declared (MPSC, SPMC); the control runs (LIBS) and is in the bundle", rc == 0 and v["MP_MODES"] == "'mpsc spmc'" and v["LIBS"] == "'2,7'" and v["BUNDLE_LIBS"] == "'2,7'")
    check("mp: no several producers or consumers declared: refused", run(t, "mp", "w")[0] == 2)
    rc, v = run(t, "mp", "m,s")
    check("mp: pxq MPSC and SPMC share a slot, each in its own mode", rc == 0 and v["MP_MODES"] == "'mpsc spmc'" and v["LIBS"] == "'0,7'")
    check("mp: a slot whose other mode's configuration is not named: refused", run(t, "mp", "r,m")[0] == 2)
    os.environ["CONFIGS_BUNDLE"] = "r,m,s"
    rc, v = run(t, "mp", "r")
    del os.environ["CONFIGS_BUNDLE"]
    check("mp: CONFIGS_BUNDLE: the bundle holds the others, the campaign runs its own",
          rc == 0 and v["LIBS"] == "'2,7'" and v["BUNDLE_LIBS"] == "'0,2,7'" and v["MP_MODES"] == "'mpsc spmc'")
    # tools-v1.10.3: with CONFIGS_BUNDLE the firmware's flags come from the bundle, so every campaign of one bundle
    # builds the same bundle (one flash write); the modes run stay each campaign's own
    os.environ["CONFIGS_BUNDLE"] = "z,l"
    rz, vz = run(t, "mp", "z")
    rl, vl = run(t, "mp", "l")
    del os.environ["CONFIGS_BUNDLE"]
    flags = ("OWN", "XLOCK", "MPMC", "BUNDLE_LIBS")
    check("mp: CONFIGS_BUNDLE with an own form (lwrb + PRIMASK lock, slot 9): both campaigns build the same bundle "
          "(OWN=1, MPMC=1 from the bundle), each runs its own (LIBS)",
          rz == 0 and rl == 0 and all(vz[k] == vl[k] for k in flags) and vz["OWN"] == "'1'" and vz["MPMC"] == "'1'"
          and vz["LIBS"] == "'1,7'" and vl["LIBS"] == "'7,9'")
    rc, v = run(t, "mp", "z")
    check("mp: without CONFIGS_BUNDLE the flags are the campaign's own, as before (pxq Topology::MPMC: OWN=0)",
          rc == 0 and v["OWN"] == "'0'" and v["MPMC"] == "'1'" and v["BUNDLE_LIBS"] == "'1,7'")
    rc, v = run(t, "mp", "o")
    check("mp: two cores only: the OneCoreLock layout", rc == 0 and v["MP_LAYOUT"] == "'oc'" and v["MP_MODES"] == "'mpsc'")
    check("mp: the OneCoreLock slot: OWN=1, XLOCK=0", rc == 0 and v["OWN"] == "'1'" and v["XLOCK"] == "'0'")
    rc, v = run(t, "mp", "x,y")
    check("mp: the cross-core-lock slots (tools-v1.9): roles on both cores, XLOCK=1 derived, OWN=0, both modes for MPMC",
          rc == 0 and v["MP_LAYOUT"] == "'smp'" and v["XLOCK"] == "'1'" and v["OWN"] == "'0'" and v["LIBS"] == "'7,12,17'"
          and v["MP_MODES"] == "'mpmc mpsc spmc'" and v["MPMC"] == "'1'")
    check("mp: a cross-core-lock configuration with a OneCoreLock one: refused (two layouts)", run(t, "mp", "o,x")[0] == 2)
    rc, v = run(t, "mp", "r")
    check("mp: a one-core configuration: layout one, no OWN, no XLOCK", rc == 0 and v["MP_LAYOUT"] == "'one'" and v["OWN"] == "'0'" and v["XLOCK"] == "'0'")
    check("mp: no MPMC declared: no mode 3, MPMC=0", rc == 0 and v["MPMC"] == "'0'" and "mpmc" not in v["MP_MODES"])
    rc, v = run(t, "mp", "z")
    check("mp: MPMC declared on one core (tools-v1.9): mode 3 too, MPMC=1 derived, the slot of its MPMC table",
          rc == 0 and v["MP_MODES"] == "'mpmc mpsc spmc'" and v["MPMC"] == "'1'" and v["LIBS"] == "'1,7'" and v["MP_LAYOUT"] == "'one'")
    rc, v = run(t, "mp", "zz")
    check("mp: the same slot without MPMC declared: modes 1 and 2 only", rc == 0 and v["MP_MODES"] == "'mpsc spmc'" and v["MPMC"] == "'0'")
print(f"{fails} cases not as expected")
sys.exit(1 if fails else 0)
