#!/bin/sh
# Run every generator of the Protocol Buffers kind on the message set (schema/), offline, in the toolchain image
# (verified-libs/toolchain:2026-11-29), with the libraries at /libs (fetch.sh, fetch-py.sh) and this directory at /k.
# Writes into OUT:
#   OUT/py/          protoc's Python modules (the host reference: Python protobuf 7.36.1)
#   OUT/nanopb/      nanopb's generator (gen/run_nanopb.py), options/nanopb.options
#   OUT/micropb_cpp/ MicroPB (C++)'s plugin (gen/protoc-gen-micropb), options per .proto
#   OUT/roo/out/     roo_pb's compiler (gen/run_roo_pbc.py), the schema and its sidecars (options/roo_pb) copied to
#                    OUT/roo/src
#   and, when ../held/gen.sh is there, the held configurations' generators (its outputs listed in OUT/held.dirs);
#   OUT/gen.sha256   sha256 of every generated file, sorted by path (the records carry each configuration's part).
# The Rust crates generate theirs in their build.rs (bench/onepb.py records the sha256 of each crate's output).
# Usage (in the image): sh /k/gen/gen-all.sh OUT
set -eu
out=${1:?usage: gen-all.sh OUT}
K=/k
rm -rf "$out/py" "$out/held.dirs" "$out/gen.sha256"
rm -rf "$out/nanopb"
rm -rf "$out/micropb_cpp"
rm -rf "$out/roo"
mkdir -p "$out/py"
mkdir -p "$out/nanopb"
mkdir -p "$out/micropb_cpp"
mkdir -p "$out/roo/src" "$out/roo/out"
cd "$K/schema"
protoc -I. --python_out="$out/py" vl.proto vl_table.proto vl2.proto
for f in vl.proto vl_table.proto vl2.proto; do
    python3 -I "$K/gen/run_nanopb.py" /libs/nanopb -I. -f "$K/options/nanopb.options" -D "$out/nanopb" "$f" | grep -v '^Writing' || true
done
protoc -I. --plugin=protoc-gen-micropb="$K/gen/protoc-gen-micropb" --micropb_out="$out/micropb_cpp" \
    --micropb_opt=options_dir="$K/options/micropb_cpp" vl.proto vl_table.proto
cp "$K"/schema/*.proto "$K"/options/roo_pb/*.toml "$out/roo/src/"
( cd "$out/roo" && python3 -I "$K/gen/run_roo_pbc.py" /libs/roo_pb -I src --out out vl.proto vl_table.proto vl2.proto )
held=""
if [ -f "$K/held/gen.sh" ]; then
    sh "$K/held/gen.sh" "$out"
    held=$(cat "$out/held.dirs")
fi
dirs="py"
dirs="$dirs nanopb"
dirs="$dirs micropb_cpp"
dirs="$dirs roo/out"
cd "$out"
find $dirs $held -type f ! -name '*.pyc' -print | LC_ALL=C sort | xargs sha256sum > gen.sha256
echo "gen-all: $(wc -l < gen.sha256) generated files, $out/gen.sha256"
