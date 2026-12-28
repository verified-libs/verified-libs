"""Sizes of the cross builds (cross.sh), as a table separated by tabs.

For every core and optimisation level under the directory given (build/x),
every configuration's ELF is compared with the empty program of the same
build (none.elf) by symbol (`arm-none-eabi-readelf -s`): a symbol the
configuration adds is counted by its ELF type and the section it lies in:
  code   FUNC symbols (in flash)
  table  OBJECT symbols in .rodata or .text (constant data in flash)
  ram    OBJECT symbols in .data or .bss (tables built at run time, state)
Weak and unique symbols (Zephyr's __weak functions, ETL's template tables)
count like the others. The adapter's own descriptor (adapter_*, a constant
struct of ours), main() and its buffer (buf) are not counted. "flash" is the growth of text + data of `size`
against none.elf: what the configuration adds to an image in flash.
Columns: core opt config code table ram flash symbols(name:type:size,...)
With --records OUTDIR PROV (tools-v1.13): the same counts as one record per core, records/crc/sizes/<core>.json,
and the board's CRC unit per board (cross.sh's build/x/board-<board>/O2/).
With --per-config ADAPTERS after them (a comma list; tools-v1.21.24, a library's update): instead one record per
configuration and core, written from the start: OUTDIR/<core>/<adapter>.json, the core's record with the
configuration's one row (a variant with its table in RAM: the row of its base, use-read.tsv's "base", as
write_configs_crc.py's size_values reads it), no board's CRC unit (the tools' own), and the configuration's own pins
(lab/tools/ownpins.py: the lock lines of its unit's repository); an adapter without a row stops it.
"""
import json
import os
import subprocess
import sys


def syms(elf):
    """{(name, kind): size}, kind = "t" code, "r" flash data, "d" RAM data."""
    sec = {}
    for line in subprocess.run(["arm-none-eabi-readelf", "-SW", elf], check=True,
                               capture_output=True, text=True).stdout.splitlines():
        line = line.replace("[ ", "[")
        parts = line.split()
        if parts and parts[0].startswith("[") and parts[0].endswith("]") and parts[0][1:-1].isdigit():
            sec[parts[0][1:-1]] = parts[1]
    res = {}
    for line in subprocess.run(["arm-none-eabi-readelf", "-sW", elf], check=True,
                               capture_output=True, text=True).stdout.splitlines():
        parts = line.split()
        if len(parts) < 8 or not parts[0].endswith(":"):
            continue
        _num, _value, size, typ, _bind, _vis, ndx, name = parts[:8]
        if typ == "FUNC":
            kind = "t"
        elif typ == "OBJECT":
            sname = sec.get(ndx, "")
            if sname.startswith((".rodata", ".text")):
                kind = "r"
            elif sname.startswith((".data", ".bss")):
                kind = "d"
            else:
                continue
        else:
            continue
        key = (name, kind)
        res[key] = max(res.get(key, 0), int(size, 0))
    return res


def flash(elf):
    out = subprocess.run(["arm-none-eabi-size", "-A", "-d", elf], check=True,
                         capture_output=True, text=True).stdout
    total = 0
    for line in out.splitlines():
        parts = line.split()
        if len(parts) == 3 and parts[0] in (".text", ".rodata", ".data", ".ARM.exidx", ".init_array", ".fini_array"):
            total += int(parts[1])
    return total


def counted(base, s):
    """(code, table, ram, [name:type:size]) of the symbols an ELF adds to its empty program's"""
    code = table = ram = 0
    names = []
    for (name, typ), size in sorted(s.items()):
        if (name, typ) in base or name.startswith("adapter_") or name in ("main", "buf") or size == 0:
            continue
        if typ == "t":
            code += size
        elif typ == "r":
            table += size
        else:
            ram += size
        names.append(f"{name}:{typ}:{size}")
    return code, table, ram, names


CPU = {"m0plus": "cortex-m0plus", "m4": "cortex-m4", "m7": "cortex-m7", "m33": "cortex-m33"}


def records(root, outdir, prov, per=None):
    """tools-v1.13: one sizes record per core (records/crc/sizes/<core>.json, schema crc-sizes/1, the form of the timers
    kind's sizes records): every configuration at -Os and -O2 (rows), and the board's CRC unit of each board of that
    core (boards: board-<board>/O2/ of cross.sh), with what each counts (code, table, ram, flash, symbols); PROV: a JSON
    file of what built them (toolchain image, library pins, the sources' commit, the time)."""
    boards = {}
    for d in sorted(os.listdir(root)):
        if d.startswith("board-"):
            mk = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../firmware/common",
                                   d[6:], "board.mk")).read()
            cpu = [w.split("=")[1] for w in mk.split() if w.startswith("-mcpu=")][0]
            boards.setdefault(cpu, []).append(d[6:])
    pv = json.load(open(prov))
    os.makedirs(outdir, exist_ok=True)
    for core, cpu in CPU.items():
        rec = dict({"schema": "crc-sizes/1", "kind": "crc", "core": core, "cpu": cpu,
                    "what": "the bytes each configuration adds to the empty program of the same build (cross.sh, "
                            "sizes.py): code (functions), table (constant objects in flash), ram (objects in .data or "
                            ".bss), flash (text + data of size, against the empty program)"}, **pv)
        rows = {}
        for opt in ("Os", "O2"):
            d = os.path.join(root, core, opt)
            base, bf = syms(os.path.join(d, "none.elf")), flash(os.path.join(d, "none.elf"))
            for f in sorted(os.listdir(d)):
                if f.endswith(".elf") and f != "none.elf":
                    code, table, ram, names = counted(base, syms(os.path.join(d, f)))
                    rows.setdefault(f[:-4], {})[opt] = {"code": code, "table": table, "ram": ram,
                                                        "flash": flash(os.path.join(d, f)) - bf, "symbols": names}
        rec["rows"] = rows
        rec["boards"] = {}
        for b in boards.get(cpu, []):
            d = os.path.join(root, "board-" + b, "O2")
            base, bf = syms(os.path.join(d, "none.elf")), flash(os.path.join(d, "none.elf"))
            for f in sorted(os.listdir(d)):
                if f.endswith(".elf") and f != "none.elf":
                    code, table, ram, names = counted(base, syms(os.path.join(d, f)))
                    rec["boards"].setdefault(b, {})["adapter_" + f[:-4]] = {
                        "code": code, "table": table, "ram": ram, "flash": flash(os.path.join(d, f)) - bf, "symbols": names}
        if per is not None:
            for a, r in per_config(rec, per).items():
                os.makedirs(os.path.join(outdir, core), exist_ok=True)
                with open(os.path.join(outdir, core, a + ".json"), "w") as fh:
                    json.dump(r, fh, indent=1, sort_keys=True)
                    fh.write("\n")
            continue
        with open(os.path.join(outdir, core + ".json"), "w") as fh:
            json.dump(rec, fh, indent=1, sort_keys=True)
            fh.write("\n")


def per_config(rec, ads):
    """{adapter: its own record}: the core's record with the configuration's one row, no board unit, its own pins"""
    tree = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
    sys.path.insert(0, os.path.join(tree, "lab", "tools"))
    import glob
    import ownpins
    base = {}
    for f in glob.glob(os.path.join(tree, "libs", "*", "crc", "*", "use-read.tsv")):
        for ln in open(f):
            w = ln.rstrip("\n").split("\t")
            if len(w) >= 3 and w[1] == "base":
                base[w[0]] = w[2]
    out = {}
    for a in ads:
        key = base.get(a, a).replace("adapter_", "")
        if key not in rec["rows"]:
            sys.exit(f"sizes.py: {a}: no row {key} in the {rec['core']} build")
        own = ownpins.own([tree], "crc", a, [os.path.join(tree, "kinds", "crc", "libs.lock")]) or set()
        r = dict(rec, rows={key: rec["rows"][key]}, boards={})
        r["libs_pinned"] = [p for p in rec["libs_pinned"] if p.split()[:1] and p.split()[0] in own]
        out[a] = r
    return out


def main():
    if len(sys.argv) == 5 and sys.argv[2] == "--records":   # sizes.py ROOT --records OUTDIR PROV
        return records(sys.argv[1], sys.argv[3], sys.argv[4])
    if len(sys.argv) == 7 and sys.argv[2] == "--records" and sys.argv[5] == "--per-config":   # ... --per-config ADAPTERS
        return records(sys.argv[1], sys.argv[3], sys.argv[4], [a for a in sys.argv[6].split(",") if a])
    root = sys.argv[1]
    print("core\topt\tconfig\tcode\ttable\tram\tflash\tsymbols")
    for core in ("m0plus", "m4", "m7", "m33"):
        for opt in ("Os", "O2"):
            d = os.path.join(root, core, opt)
            base = syms(os.path.join(d, "none.elf"))
            base_flash = flash(os.path.join(d, "none.elf"))
            for f in sorted(os.listdir(d)):
                if not f.endswith(".elf") or f == "none.elf":
                    continue
                cfg = f[:-4]
                s = syms(os.path.join(d, f))
                code = table = ram = 0
                names = []
                for (name, typ), size in sorted(s.items()):
                    if (name, typ) in base or name.startswith("adapter_") or name in ("main", "buf") or size == 0:
                        continue
                    if typ == "t":
                        code += size
                    elif typ == "r":
                        table += size
                    else:
                        ram += size
                    names.append(f"{name}:{typ}:{size}")
                print(f"{core}\t{opt}\t{cfg}\t{code}\t{table}\t{ram}\t{flash(os.path.join(d, f)) - base_flash}\t{','.join(names)}")


if __name__ == "__main__":
    main()
