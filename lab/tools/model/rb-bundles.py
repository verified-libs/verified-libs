#!/usr/bin/env python3
"""rb-bundles.py ADS: per board, the bench v2 bundles that hold the library's images (ADS, a comma list): "<fwboard>
<bundle>,<bundle>..." (segment / the board's segments per bundle). Run in firmware/nrf5340-rb-bench of the measuring
tree (onebundle.py). The ring buffers' "bundles" host field (kinds/rb/update.tsv; tools-v1.21.25, moved verbatim from
update.sh's host stage). make clean before each board: onebundle.py's Board asks make for each board's flash, and make
refuses while build/ holds another board's objects."""
import sys; sys.path.insert(0, "."); import onebundle as ob
ads = set(sys.argv[1].split(","))
segs = {s for a, p, s, o, n in ob.read_slots() if a in ads}
import subprocess
for b in ("nrf5340", "stm32g0b1", "stm32g474", "stm32h723", "samd20", "rp2350"):
    # make marks build/ for the board of any call, a print too (Makefile: build/.board): clean before each board
    subprocess.run(["make", "-s", "clean"], check=True, capture_output=True)
    per = ob.Board([f"BOARD={b}"]).per_bundle
    print(b, ",".join(str(x) for x in sorted({s // per for s in segs})))
subprocess.run(["make", "-s", "clean"], check=True, capture_output=True)
