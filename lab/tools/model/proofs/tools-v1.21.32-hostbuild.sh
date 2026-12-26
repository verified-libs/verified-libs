#!/bin/bash
# tools-v1.21.32 proof: does the starter's position of CRaC's extern line in kinds/crc/adapters.h (after crc-rs's,
# where today it is before it) change any CRC image? CRaC's measuring commit (refs/measure/2026-12-18-crac-2883217a-a1)
# in two clones: A as it is, B with the two lines in the starter's order (the joined adapters.h of the starter's
# keys). Both build every board's bench images (bench/onebuild.sh table) from the same library checkouts (a copy of
# ~/vl-next/kind-crc, CRaC from the library mirror at its pin). Then every image's ELF sha256 and image sha256 compared.
# Host only: no board, no probe. Under the host lock.
set -u
export LC_ALL=C
SRC=$HOME/vl-dev/newmodel; M=d5166de0987f16e8e5c7b3830e23cf124c496c89;   # refs/measure/2026-12-18-crac-2883217a-a1
 B0=$HOME/vl-scratch/starter/hb
mkdir -p "$B0" || exit 2
[ -d "$B0/libs" ] || { cp -a "$HOME/vl-next/kind-crc" "$B0/libs" || exit 2; }
if [ "$(git -C "$B0/libs/crac" rev-parse HEAD 2>/dev/null)" != 2883217a993904140ec7a991ab601bab34b4a5a7 ]; then
    git init -q "$B0/libs/crac" && git -C "$B0/libs/crac" remote add origin "$HOME/vl-scratch/lib-mirror/196785b5b305-CRaC.git" \
        && git -C "$B0/libs/crac" sparse-checkout set --no-cone /include/ /LICENSE /README.md \
        && git -C "$B0/libs/crac" fetch -q --depth 1 origin 2883217a993904140ec7a991ab601bab34b4a5a7 \
        && git -C "$B0/libs/crac" checkout -q FETCH_HEAD || exit 2
fi
for v in A B; do
    [ -d "$B0/$v" ] || git clone -q --no-checkout --shared "$SRC" "$B0/$v" || exit 2
    [ "$(git -C "$B0/$v" rev-parse HEAD 2>/dev/null)" = "$M" ] || git -C "$B0/$v" checkout -q --detach "$M" || exit 2
done
H=$B0/B/kinds/crc/adapters.h
python3 -I - "$H" <<'PY' || exit 2
import sys
p = sys.argv[1]; ls = open(p).read().split("\n")
i = next(i for i, l in enumerate(ls) if l.startswith("extern const crc_adapter adapter_crac_"))
assert ls[i + 1] == "extern const crc_adapter adapter_rust_crc32_table1;", ls[i + 1]
ls[i], ls[i + 1] = ls[i + 1], ls[i]
open(p, "w").write("\n".join(ls))
PY
git -C "$B0/B" diff --stat
for v in A B; do
    echo "== $v: bench images, every board"
    ( cd "$B0/$v/kinds/crc" && LIBS="$B0/libs" timeout 5400 bash bench/onebuild.sh table ) > "$B0/$v.log" 2>&1 || { echo "$v: build failed ($B0/$v.log)"; tail -n 5 "$B0/$v.log"; exit 1; }
done
python3 -I - "$B0" <<'PY'
import glob, json, os, sys
b0 = sys.argv[1]
def imgs(v):
    out = {}
    for f in sorted(glob.glob(f"{b0}/{v}/kinds/crc/build/v2/*/bundle*.json")):
        b = json.load(open(f)); board = f.split("/")[-2]
        for im in b.get("images", []):
            out[(board, im.get("adapter"), im.get("place"))] = (im.get("sha256"), im.get("image_sha256"))
        out[(board, os.path.basename(f), "bundle")] = (b.get("fixed_sha256"), b.get("boot_image_sha256"))
    return out
a, b = imgs("A"), imgs("B")
same = sum(1 for k in a if b.get(k) == a[k])
print(f"images and bundles: {len(a)} in A, {len(b)} in B, {same} equal (ELF sha256 and image sha256)")
for k in sorted(set(a) | set(b)):
    if a.get(k) != b.get(k): print(f"  DIFFERS {k}: {a.get(k)} -> {b.get(k)}")
PY
