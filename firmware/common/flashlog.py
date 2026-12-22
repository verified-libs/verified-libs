"""flashlog: each flash write's erase units, appended at write time to the board's wear store (the flash wear map, step 1:
measure, do not change how we write; the owner, 2026-12-17 and 2026-12-20; the reviewer's plan of 2026-12-20).

On the path where a write will happen (the runner's compare has failed), a runner makes a Write before the download and
calls done() after it:

    fw = flashlog.Write(board, pr, path, what, probe)    # reads the image's range once (differed per unit; no wear)
    out = must(["download"] + pr + fw.args() + [..., path])
    fw.done()                                            # parses probe-rs's log file, appends the rows

  board  the runners' board name (nrf5340, stm32h723, stm32g474, stm32g0b1, samd20, rp2350);
  pr     the probe-rs arguments (--chip, --probe VID:PID:SERIAL ...);
  path   the file written: an ELF (its loadable segments) or an Intel HEX file (the Pico 2's parts);
  probe  the runner's probe-rs call, probe(args, limit=...) -> (exit code, output); flashlog's own when None.

The store: one append-only file per board, $VL_WEAR_DIR/<board>.tsv (default ~/vl-wear), one row per erase unit the
file covers: date (UTC), tools (the tree's RELEASE tools tag, else git describe, else -), board, probe (its serial, else
-), what, unit (address), size, erased (yes|no), differed (yes|no|unknown: the unit's flash content against the file's
bytes, read before the write), source ("probe-rs log": the erased units from probe-rs's own log, --log-file; "load
ranges": every unit the file's load ranges cover, counted as erased, where no log names them: the SAM D20's OpenOCD,
a log without erase lines). Unit sizes are the chips' (UNITS: the datasheets; the G474's DBANK read 1 on 2026-12-20).
Nothing here may stop a runner: any failure prints one warning on stderr and the write goes on uncounted.
A write that wrote nothing (the log shows no erase and no programming) adds no row. A chip erase in the log: a row for
every unit of the chip.

From a shell script: python3 -I <tree>/firmware/common/flashlog.py download WHAT ARGS... runs probe-rs download ARGS
(the file last) with the log file added, its output (stdout and stderr together) and exit code as probe-rs's own, and
records the write (the board from --chip; differed unknown: --preverify decides inside probe-rs)."""
import datetime
import fcntl
import json
import os
import re
import struct
import subprocess
import sys
import tempfile

# the erase units per chip: (first address, end, unit size)
UNITS = {
    "nrf5340": [(0x00000000, 0x00100000, 4096), (0x01000000, 0x01040000, 2048)],   # app core 4 KB pages; net core 2 KB
    "stm32h723": [(0x08000000, 0x08100000, 128 * 1024)],                          # eight 128 KB sectors
    "stm32g474": [(0x08000000, 0x08080000, 2048)],                                 # dual bank (DBANK=1): 2 KB pages
    "stm32g0b1": [(0x08000000, 0x08080000, 2048)],                                 # 2 KB pages
    "samd20": [(0x00000000, 0x00040000, 256)],                                     # rows of four 64 B pages
    "rp2350": [(0x10000000, 0x11000000, 4096)],                                    # QSPI flash: 4 KB sectors
}
ERASE = re.compile(r"(?:Erasing sector at address|Erase sector addr:?)\s*(0x[0-9a-fA-F]+)")
CHIP = re.compile(r"Erasing entire chip|Doing chip erase")
PROGRAM = re.compile(r"Flashing page at address|Programming page")   # a page programmed (after the erase)


def board_of_chip(pr):
    """the runners' board name from probe-rs's --chip argument (uart_host.py knows only the chip)"""
    chip = next((pr[i + 1] for i, a in enumerate(pr[:-1]) if a == "--chip"), "").lower()
    for key, board in (("nrf5340", "nrf5340"), ("stm32h723", "stm32h723"), ("stm32g474", "stm32g474"),
                       ("stm32g0b1", "stm32g0b1"), ("samd20", "samd20"), ("rp235", "rp2350")):
        if key in chip:
            return board
    return chip or "unknown"


def warn(msg):
    print(f"flashlog: {msg} (this write is not in the wear store)", file=sys.stderr)


def store_dir():
    return os.environ.get("VL_WEAR_DIR") or os.path.join(os.path.expanduser("~"), "vl-wear")


def tools_tag(start=None):
    """the tools tag of the tree this file runs from: its RELEASE file (a measuring or joined tree; a frozen copy), else
    git describe, else -"""
    d = os.path.dirname(os.path.abspath(start or __file__))
    for _ in range(8):
        r = os.path.join(d, "RELEASE")
        if os.path.isfile(r):
            for line in open(r):
                m = re.search(r"\b(tools-v[0-9.]+)\b", line)
                if m:
                    return m.group(1)
        d = os.path.dirname(d)
    try:
        r = subprocess.run(["git", "-C", os.path.dirname(os.path.abspath(start or __file__)), "describe", "--tags",
                            "--match", "tools-v*"], capture_output=True, text=True, timeout=10)
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        pass
    return "-"


def segments(path):
    """[(address, bytes)] of the file: an ELF's PT_LOAD segments with file bytes (by physical address), or an Intel HEX
    file's data records"""
    d = open(path, "rb").read()
    if d[:4] == b"\x7fELF":
        phoff, = struct.unpack_from("<I", d, 28)
        phentsize, phnum = struct.unpack_from("<HH", d, 42)
        out = []
        for i in range(phnum):
            t, off, va, pa, fsz, msz = struct.unpack_from("<IIIIII", d, phoff + i * phentsize)
            if t == 1 and fsz:
                out.append((pa, d[off:off + fsz]))
        return sorted(out)
    out, base = [], 0
    for line in d.decode("ascii", "replace").splitlines():
        if not line.startswith(":"):
            continue
        b = bytes.fromhex(line[1:].strip())
        n, a, kind = b[0], b[1] << 8 | b[2], b[3]
        if kind == 0:
            out.append((base + a, b[4:4 + n]))
        elif kind == 4:
            base = (b[4] << 8 | b[5]) << 16
        elif kind == 2:
            base = (b[4] << 8 | b[5]) << 4
    return sorted(out)


def unit_of(board, addr):
    for lo, hi, size in UNITS[board]:
        if lo <= addr < hi:
            return addr - (addr - lo) % size, size
    return None


def covered(board, segs):
    """{unit address: size} of every unit the segments touch (an address outside the chip's table is left out)"""
    units = {}
    for a, b in segs:
        k = 0
        while k < len(b):
            u = unit_of(board, a + k)
            if u is None:
                k += 1
                continue
            units[u[0]] = u[1]
            k = u[0] + u[1] - a
    return units


def default_probe(args, limit=60):
    try:
        r = subprocess.run(["probe-rs"] + args, capture_output=True, text=True, timeout=limit)
        return r.returncode, r.stdout + r.stderr
    except (OSError, subprocess.SubprocessError) as e:
        return None, str(e)


def read_words(out):
    """probe-rs read b32's output ("ADDR: w0 w1 ...") as bytes, little-endian, in address order"""
    rows = []
    for line in re.sub(r"\x1b\[[0-9;]*m", "", out).splitlines():
        m = re.match(r"\s*([0-9a-fA-F]+):\s*((?:[0-9a-fA-F]{8}\s*)+)$", line)
        if m:
            rows.append((int(m.group(1), 16), b"".join(struct.pack("<I", int(w, 16)) for w in m.group(2).split())))
    rows.sort()
    return rows


class Write:
    def __init__(self, board, pr, path, what, probe=None, compare=True):
        """compare False: no read before the write, differed unknown (uart_host.py: --preverify decides inside
        probe-rs whether it writes, so a read there would come before every check download, not only before writes)"""
        self.ok, self.board, self.what, self.rows, self.hits = False, board, what, [], set()
        self.log = None
        try:
            if board not in UNITS:
                raise ValueError(f"no erase units known for board {board!r}")
            self.probe_serial = next((a.split(":")[2] for a in pr if a.count(":") >= 2), "-")
            self.segs = segments(path)
            self.units = covered(board, self.segs)
            self.differed = self.compare(pr, probe or default_probe) if compare else {u: "unknown" for u in self.units}
            if board != "samd20":   # the SAM D20's stand-in is OpenOCD: no probe-rs log
                fd, self.log = tempfile.mkstemp(prefix="flashlog-", suffix=".jsonl")
                os.close(fd)
            self.ok = True
        except Exception as e:  # noqa: BLE001 (never stop a runner)
            warn(f"{what}: {e!r}")

    def compare(self, pr, probe):
        """{unit: yes|no|unknown}: the flash read once over each run of the file's units (no write, no wear)"""
        res = {u: "unknown" for u in self.units}
        try:
            spans, cur = [], None
            for u in sorted(self.units):
                if cur and cur[1] == u:
                    cur[1] = u + self.units[u]
                else:
                    cur = [u, u + self.units[u]]
                    spans.append(cur)
            reads = []   # (first address, bytes) of each span, as read
            for lo, hi in spans:
                rc, out = probe(["read"] + list(pr) + ["b32", f"{lo:#x}", str((hi - lo) // 4)], limit=600)
                if rc != 0:
                    return res
                buf = b"".join(b for _, b in read_words(out))
                if len(buf) != hi - lo:
                    return res
                reads.append((lo, buf))
            for u, size in self.units.items():
                lo, buf = next((lo, buf) for lo, buf in reads if lo <= u < lo + len(buf))
                diff = False
                for a, b in self.segs:   # the file's bytes in this unit against the flash's
                    s, e = max(a, u), min(a + len(b), u + size)
                    if s < e and b[s - a:e - a] != buf[s - lo:e - lo]:
                        diff = True
                        break
                res[u] = "yes" if diff else "no"
        except Exception as e:  # noqa: BLE001
            warn(f"{self.what}: the read before the write: {e!r}; differed unknown")
        return res

    def args(self):
        return ["--log-file", self.log] if self.ok and self.log else []

    def done(self, wrote_by_caller=None):
        """after the download: the rows appended to the store; returns whether the log shows a write (None: no log).
        Without a log (the SAM D20) the caller's word decides: False (its tool skipped the write) adds no row."""
        if not self.ok:
            return None
        if not self.log and wrote_by_caller is False:
            return False
        wrote = None
        try:
            erased, source = set(self.units), "load ranges"
            if self.log:
                text = open(self.log, errors="replace").read()
                msgs = []
                for line in text.splitlines():
                    try:
                        msgs.append(json.loads(line).get("fields", {}).get("message", ""))
                    except ValueError:
                        msgs.append(line)
                hits = self.hits = {int(m.group(1), 16) for s in msgs for m in [ERASE.search(s)] if m}
                chip = any(CHIP.search(s) for s in msgs)
                prog = any(PROGRAM.search(s) for s in msgs)
                wrote = bool(hits or chip or prog)
                if not wrote:
                    return False   # nothing written: no row
                if chip:   # every unit of the chip, the file's or not (differed unknown outside the file)
                    for lo, hi, size in UNITS[self.board]:
                        for u in range(lo, hi, size):
                            self.units.setdefault(u, size)
                    erased, source = set(self.units), "probe-rs log"
                elif hits:
                    # probe-rs's sector may span several of the table's units: its size from the logged addresses'
                    # spacing (the smallest gap), else the table's unit
                    hs = sorted(hits)
                    step = min((b - a for a, b in zip(hs, hs[1:])), default=0)
                    step = step if step <= 128 * 1024 else 0   # far-apart sectors say nothing of the size
                    erased = {u for u in self.units
                              if any(u <= h < u + self.units[u] or (step and h <= u < h + step) for h in hs)}
                    source = "probe-rs log"
            date = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            tag = tools_tag()
            self.rows = [(date, tag, self.board, self.probe_serial, self.what, f"{u:#010x}", str(self.units[u]),
                          "yes" if u in erased else "no", self.differed.get(u, "unknown"), source)
                         for u in sorted(self.units)]
            d = store_dir()
            os.makedirs(d, exist_ok=True)
            with open(os.path.join(d, f"{self.board}.tsv"), "a") as fh:
                fcntl.flock(fh, fcntl.LOCK_EX)
                fh.write("".join("\t".join(r) + "\n" for r in self.rows))
        except Exception as e:  # noqa: BLE001
            warn(f"{self.what}: {e!r}")
        finally:
            if self.log:
                try:
                    os.remove(self.log)
                except OSError:
                    pass
        return wrote


def main(argv):
    if len(argv) < 3 or argv[0] != "download":
        print("usage: flashlog.py download WHAT PROBE-RS-DOWNLOAD-ARGS... (the file last)", file=sys.stderr)
        return 2
    what, args = argv[1], argv[2:]
    fw = Write(board_of_chip(args), args[:-1], args[-1], what, compare=False)
    r = subprocess.run(["probe-rs", "download"] + args[:-1] + fw.args() + [args[-1]],
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    sys.stdout.write(r.stdout)
    sys.stdout.flush()
    fw.done(wrote_by_caller="Programming Started" in r.stdout)   # also after a failure: what it erased is in its log
    return r.returncode


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
