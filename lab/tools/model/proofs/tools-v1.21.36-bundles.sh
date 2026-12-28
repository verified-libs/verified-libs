#!/bin/bash
# proof (tools-v1.21.36): every kind but this one's whole bundle table on six boards in release-43's tree, each bundle built by
# tools-v1.21.35's bundle() and by the new one at the same paths and compared (tools-v1.21.36-bundles.in, appended to the new
# onebundle.py there): 202 bundles, all the same bytes and manifests. No board. Usage: tools-v1.21.36-bundles.sh COMMIT
set -u
W=$(cd "$(dirname "$0")" && pwd)/tools-v1.21.36-bundles.in; D=$HOME/vl-scratch/proof36; R=$HOME/vl-dev/newmodel; T=$D/tree; N=${1:?the new tools commit}
eval "$(git -C "$R" show refs/heads/lab:lab/model/host-env.sh | grep '^export')"
[ ! -e "$T" ] || { echo "$T exists"; exit 2; }
cp -a "$HOME/vl-scratch/releases/release-43/pre/tree" "$T"; B=$T/firmware/nrf5340-rb-bench
git -C "$R" show tools-v1.21.35:firmware/nrf5340-rb-bench/onebundle.py > "$B/onebundle_old.py"
git -C "$R" show "$N:firmware/nrf5340-rb-bench/onebundle.py" > "$D/new.py"
python3 -I - "$D/new.py" "$W" "$B/onebundle.py" <<'P'
import sys
s = open(sys.argv[1]).read(); m = '\nif __name__ == "__main__":\n'; assert s.count(m) == 1
open(sys.argv[3], "w").write(s[:s.index(m)] + open(sys.argv[2]).read())
P
printf 'build/\n__pycache__/\nproof36.txt\n' >> "$T/.gitignore"
git -C "$T" init -q && git -C "$T" add -A > /dev/null && git -C "$T" -c user.name=verified-libs -c user.email=contact@verified-libs.org -c core.hooksPath=/dev/null commit -q -m proof || exit 2
ME=$(python3 -I "$T/lab/tools/lib-mirror.py" env "$VL_LIB_MIRROR") || { echo "mirror"; exit 2; }; eval "$ME"
J() { flock "$VL_HOST_LOCK" systemd-run --user --scope -q -p MemoryMax=8G -p TasksMax=600 choom -n 800 -- nice -n 19 timeout 7200 "$@"; }
n=0; BO="samd20 stm32g0b1 stm32g474 stm32h723 nrf5340 rp2350"; KP=$T/lab/tools/model/kinds.py
one() { local k=$1 b=$2 d=$3; shift 3; echo "$(date -u +%T) $k $b: exit $( (cd "$d" && J "$@") > "$D/log-$k-$b.txt" 2>&1; echo $?)"; }
for k in crc pools timers protobuf; do
    v=$(python3 -I "$KP" get "$T" $k libs_from); var=${v%%$'\t'*}; def=${v#*$'\t'}; def=${def/#\~/$HOME}
    cp -a "${!var:-$def}" "$D/libs-$k"; export LIBS=$D/libs-$k
    while IFS= read -r c; do (cd "$T/kinds/$k" && bash -c "$c") >> "$D/fetch-$k.txt" 2>&1 < /dev/null || { echo "$k: fetch"; exit 1; }; done < <(python3 -I "$KP" get "$T" $k fetch)
    for b in $BO; do while IFS= read -r c; do n=$((n + 1)); one $k-$n $b "$T/kinds/$k" bash -c "${c//\{FB\}/$b}" < /dev/null; done < <(python3 -I "$KP" get "$T" $k build); done
done
unset LIBS; (cd "$B" && bash fetch-libs.sh) > "$D/fetch-rb.txt" 2>&1 || { echo "rb: fetch"; exit 1; }
for b in $BO; do one rb $b "$B" bash onebuild.sh table $b; done
python3 -I - "$B/proof36.txt" "$T/libs" <<'P'
import collections, glob, json, os, re, sys
c = collections.Counter(); im = {}
for l in open(sys.argv[1]):
    f = l.split()
    if f[0] == "image": im[(f[1], f[2], f[3])] = f[4]
    else: c[(f[0], re.sub(r"^.*?/(kinds/[^/]+|firmware)/.*", r"\1", f[2]))] += 1
print("bundles, old function against new:", dict(c))
known = set()
for r, _, fs in os.walk(sys.argv[2]):
    if "/records" in r:
        for f in fs:
            if f.endswith(".json"): known |= set(re.findall(r'"image_sha256": "([0-9a-f]{64})"', open(os.path.join(r, f)).read()))
print("images built:", len(im), "with the bytes of a published record's image:", sum(v in known for v in im.values()))
P
echo "$(date -u +%T) end"
