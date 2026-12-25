#!/usr/bin/env bash
# Rebuild the images of the Protocol Buffers kind's records and compare them with the checksums in the records: do the
# cycles come from the code their record names? No board is needed and none is touched. As the timers kind's
# costverify.sh, for this kind's records (lab/plans/2026-11-29-protobuf-kind.md, section 12).
#
# Usage: bash protoverify.sh RECORD.json [RECORD.json ...]
#   records of bench/pbrecords.py: records/protobuf/<board>/<adapter>.json (protobuf-bench/1)
#
# How: the records are taken board by board and commit by commit. The sources of the commit (bench_commit) are
# copied into a fresh directory: from git (git archive) when the repository has the commit, or from a tree without
# history (the public export) whose EXPORTED_FROM names it or whose SAME_SOURCES_PROTOBUF lists it (public-export.py).
# Its kinds/protobuf/bench/pbbuild.sh table builds every image of the board, in the toolchain image the records name,
# with the libraries at their pins: the C, C++ and pbview sources of libs.lock (fetch.sh), the generators' wheels of
# pywheels.lock (fetch-py.sh, each checked by its sha256), and the Rust crates of rust/Cargo.lock (cargo vendor, in
# the toolchain image; the build is --offline --locked, so cargo checks every crate against the lock's checksums).
# With VL_PROTOBUF_LIBS_FROM=DIR the libraries are copied from DIR instead and checked out again; a library with
# changed files is refused. Then, for each record:
#   - the toolchain (toolchain.json) and what is the configuration's own: its pins (libs_pinned: each in this tree's
#     libs.lock fetch or Cargo.lock) and its generated code (gen_sha256 over its gen_dirs' lines of gen.sha256, or its
#     Rust crate's rust_generated), the host reference's modules (gen_py_sha256), the board's inputs (vectors_sha256),
#     the fixed part and the boot stub must be the rebuilt ones (a record of before 2026-11-30: the whole build's);
#     so a tree without the held configurations (lab/plans/2026-11-29-protobuf-kind.md, section 12) verifies the
#     shown ones, built alone;
#   - each of its images (placement, address, flash bytes: image_sha256 decides) must be a rebuilt one; the ELF file
#     (fw_sha256) is reported if it differs (debug information can change without a changed byte in flash);
#   - the sizes copied into the record must be the rebuilt ones (sizes-p1.json).
# Environment: VL_REPO (the repository or exported tree; default: the one this script is in), VL_PROTOBUF_LIBS_FROM,
#   VL_TREE=1 (build this tree's HEAD, not the records' commit: to see whether the records still stand), VL_KEEP=1
#   (keep the build directory).
# Exit: 0 every record matched, 1 one did not, 2 one could not be checked.
set -uo pipefail
export LC_ALL=C
HERE=$(cd "$(dirname "$0")" && pwd)
REPO=${VL_REPO:-$(cd "$HERE/../../.." && pwd)}
[ $# -ge 1 ] || { sed -n '2,27p' "$0"; exit 2; }
# a library branch's checkout is joined first, a tree of no known form refused (lab/tools/ground.sh)
if [ -f "$REPO/lab/tools/ground.sh" ]; then . "$REPO/lab/tools/ground.sh"; ground_enter kinds/protobuf/bench/protoverify.sh "$@"; fi
command -v jq >/dev/null && command -v podman >/dev/null && command -v git >/dev/null || { echo "needs jq, git and podman" >&2; exit 2; }
TMPROOT=${TMPDIR:-/tmp}
worst=0
note() { [ "$1" -gt "$worst" ] && worst=$1; return 0; }
BOARDS=" nrf5340 stm32g0b1 stm32g474 stm32h723 samd20 rp2350 "

# group: "commit board image" -> records
declare -A group
for rec in "$@"; do
    base=$(basename "$(dirname "$rec")")/$(basename "$rec" .json)
    [ "$(jq -r '.schema // empty' "$rec" 2>/dev/null)" = protobuf-bench/1 ] \
        || { echo "$base: not a record of the Protocol Buffers kind (protobuf-bench/1)"; note 2; continue; }
    commit=$(jq -r '.bench_commit // empty' "$rec"); img=$(jq -r '.toolchain_image // empty' "$rec")
    board=$(jq -r '.build.board // empty' "$rec"); [ -n "$board" ] || board=$(basename "$(dirname "$rec")")   # <board>/<adapter>.json
    # a dated record placed under its configuration (configs/<id>/records/protobuf-<date>/<board>.json, option B's riders;
    # check-lib.sh checks them from the tools and the branch alone, the reviewer's ruling of 2026-12-14): its file's name
    case $board in protobuf-20[0-9][0-9]-[0-9][0-9]-[0-9][0-9]) board=$(basename "$rec" .json) ;; esac
    case "$commit" in ""|unknown|*+dirty) echo "$base: commit '$commit' cannot be rebuilt (unknown, or uncommitted changes)"; note 2; continue ;; esac
    case "$BOARDS" in *" $board "*) ;; *) echo "$base: no board of the kind ('$board')"; note 2; continue ;; esac
    [ -n "$img" ] || { echo "$base: no toolchain image"; note 2; continue; }
    group["$commit $board $img"]+="$rec"$'\n'
done

for key in $(printf '%s\n' "${!group[@]}" | sort | tr ' ' '|'); do
    IFS='|' read -r commit board img <<<"$key"
    recs=${group["$commit $board $img"]}
    name() { echo "$(basename "$(dirname "$1")")/$(basename "$1" .json)"; }
    fail() { while read -r r; do [ -z "$r" ] || { echo "$(name "$r"): $1"; ! declare -F ground_note >/dev/null || ground_note "$r"; }; done <<<"$recs"; note 2; }
    podman image exists "$img" || { fail "toolchain image $img not present (see toolchain/README.md)"; continue; }
    tree=$(mktemp -d "$TMPROOT/vl-protoverify.XXXXXX")
    src=$commit
    if [ "${VL_TREE:-0}" = 1 ]; then
        if [ "$(git -C "$REPO" rev-parse --show-toplevel 2>/dev/null)" = "$REPO" ]; then
            git -C "$REPO" archive HEAD | tar -x -C "$tree"
            src="this tree at $(git -C "$REPO" rev-parse --short=12 HEAD), records made at $commit"
        else
            cp -a "$REPO/." "$tree/"; src="this tree, records made at $commit"
        fi
    elif git -C "$REPO" cat-file -e "$commit^{commit}" 2>/dev/null; then
        git -C "$REPO" archive "$commit" | tar -x -C "$tree"
    elif { [ -f "$REPO/EXPORTED_FROM" ] && [ "$(cut -c1-12 "$REPO/EXPORTED_FROM")" = "${commit:0:12}" ]; } \
         || { [ -f "$REPO/SAME_SOURCES_PROTOBUF" ] && grep -qx "${commit:0:12}" "$REPO/SAME_SOURCES_PROTOBUF"; }; then
        cp -a "$REPO/." "$tree/"
    elif [ ! -f "$REPO/EXPORTED_FROM" ] && declare -F ground_here >/dev/null && ground_here; then
        # repeat by the ledger: each record's ground printed (its ledger line, or the tools' proof), or it stops
        [ -n "$recs" ] || { rm -rf "${tree:?}"; continue; }
        ground_copy "$tree"; src="this tree, records made at $commit"
    else
        fail "commit $commit is not in $REPO"; rm -rf "${tree:?}"; continue
    fi
    kind=$tree/kinds/protobuf
    [ -f "$kind/bench/pbbuild.sh" ] && [ -f "$kind/fetch.sh" ] && [ -f "$kind/fetch-py.sh" ] \
        || { fail "the sources of $src have no kinds/protobuf/bench/pbbuild.sh, fetch.sh or fetch-py.sh"; rm -rf "${tree:?}"; continue; }
    # the toolchain image is the one pbbuild.sh names; a record of another image cannot be rebuilt by it
    grep -qx "IMG=$img" "$kind/bench/pbbuild.sh" || { fail "pbbuild.sh of $src builds in another image than $img"; rm -rf "${tree:?}"; continue; }
    rm -rf "${kind:?}/build"   # a tree without history may carry a build: never compare with that, only with this one
    libs=$tree/libs
    # a release-style tree has a libs/ of its own (the libraries' files, release.sh): the libraries' copies go beside it
    # (a copy into it would nest, and the fetch would go to the network; the reviewer, 2026-12-14)
    [ ! -e "$libs" ] || libs=$tree/vl-check-libs
    if [ -n "${VL_PROTOBUF_LIBS_FROM:-}" ] && [ -d "$VL_PROTOBUF_LIBS_FROM" ]; then cp -a "$VL_PROTOBUF_LIBS_FROM" "$libs"; fi
    mkdir -p "$libs"
    # fetch.sh checks out every pinned commit, fetch-py.sh checks every wheel's sha256; a copied library with changed
    # files is refused here
    dirty=""
    if LIBS=$libs bash "$kind/fetch.sh" > "$tree/libs.txt" 2>&1 && LIBS=$libs bash "$kind/fetch-py.sh" >> "$tree/libs.txt" 2>&1; then
        for d in "$libs"/*/; do
            [ -d "$d/.git" ] || continue
            [ -z "$(git -C "$d" status --porcelain 2>/dev/null)" ] || dirty="$dirty $(basename "$d")"
        done
    else
        fail "the libraries could not be fetched: $(tail -n 2 "$tree/libs.txt" | tr '\n' ' ')"; rm -rf "${tree:?}"; continue
    fi
    [ -z "$dirty" ] || { fail "libraries with changed files:$dirty"; rm -rf "${tree:?}"; continue; }
    if [ ! -d "$libs/vendor" ]; then   # the Rust crates of Cargo.lock, fetched by cargo in the toolchain image
        if ! podman run --rm -v "$kind/rust":/r:ro,Z -v "$libs":/libs:Z "$img" \
                sh -c 'CARGO_HOME=/tmp/ch cargo vendor --locked --manifest-path /r/Cargo.toml /libs/vendor' > "$tree/vendor.log" 2>&1; then
            fail "the Rust crates could not be vendored: $(tail -n 2 "$tree/vendor.log" | tr '\n' ' ')"; rm -rf "${tree:?}"; continue
        fi
    fi
    if ! (cd "$kind" && LIBS=$libs bash bench/pbbuild.sh table "$board") > "$tree/build.log" 2>&1; then
        fail "build failed ($src): $(tail -n 2 "$tree/build.log" | tr '\n' ' ')"; VL_KEEP=1; echo "  kept: $tree"; continue
    fi
    while read -r rec; do
        [ -n "$rec" ] || continue
        python3 -I - "$rec" "$kind/build/p1/$board" "$src, $img" "$kind" <<'EOF'
import glob, hashlib, json, os, re, sys
rec, built, src, kind = json.load(open(sys.argv[1])), sys.argv[2], sys.argv[3], sys.argv[4]
bj = json.load(open(os.path.join(built, "build.json")))
s = json.load(open(os.path.join(built, "sizes-p1.json")))
mans = [json.load(open(m)) for m in sorted(glob.glob(os.path.join(built, "bundle*.json")))]
gen = open(os.path.join(kind, "build", "gen", "gen.sha256")).read().splitlines()
base = os.path.basename(os.path.dirname(sys.argv[1])) + "/" + os.path.basename(sys.argv[1])[:-5]   # <board>/<adapter> or <series-date>/<board>
bad, note = [], ""
part = lambda dirs: hashlib.sha256("".join(ln + "\n" for ln in gen
                                           if any(ln.split("  ", 1)[1].startswith(d + "/") for d in dirs)).encode()).hexdigest()
# the toolchain, and what is the configuration's own: its pins (of libs.lock and of the Cargo.lock it builds with) and
# its generated code; a record of before 2026-11-30 carries the whole build's instead ("build")
if "build" in rec:
    if bj["toolchain"] != rec["build"]["toolchain"]:
        bad.append("the toolchain image is not the record's (toolchain.json)")
    if sorted(bj["libs_pinned"]) != sorted(rec["build"]["libs_pinned"]):
        bad.append("the libraries' pins are not the record's")
    if bj["gen_sha256"] != rec["gen_sha256"]:
        bad.append("the generated code differs (gen_sha256)")
else:
    if bj["toolchain"] != rec["toolchain"]:
        bad.append("the toolchain image is not the record's (toolchain.json)")
    have = set(bj["libs_pinned"])
    for lock in glob.glob(os.path.join(kind, "rust", "Cargo.lock")) + glob.glob(os.path.join(kind, "held", "rust", "Cargo.lock")):
        for b in open(lock).read().split("\n[[package]]\n")[1:]:
            f = dict(re.findall(r'^(name|version|source|checksum) = "([^"]*)"', b, re.M))
            have.add(" ".join(x for x in (f["name"], f["version"], f.get("source", "path"), f.get("checksum")) if x))
    missing = [p for p in rec["libs_pinned"] if p not in have]
    if missing:
        bad.append(f"pins not in this tree: {', '.join(missing[:4])}")
    if "rust_generated" in rec:
        rg = {k: v for m in mans for k, v in m["rust_generated"].items()}
        if not any(v == rec["rust_generated"] for v in rg.values()):
            bad.append("the Rust crate's generated code differs")
    elif rec["gen_dirs"] and part(rec["gen_dirs"]) != rec["gen_sha256"]:
        bad.append(f"the generated code of {', '.join(rec['gen_dirs'])} differs (gen_sha256)")
    if part(["py"]) != rec["gen_py_sha256"]:
        bad.append("the host reference's modules differ (gen_py_sha256)")
if s["vectors_sha256"] != rec["vectors_sha256"]:
    bad.append("the board's inputs differ (vectors_sha256)")
if s["fixed_sha256"] != rec["fixed_sha256"]:
    bad.append("the fixed part differs")
if {m["boot_image_sha256"] for m in mans} != {rec["boot_image_sha256"]}:
    bad.append("the boot stub differs")
ims = {(i["adapter"], i["place"]): i for m in mans for i in m["images"]}
for im in rec["images"]:
    r = ims.get((rec["adapter"], im["place"]))
    if r is None:
        bad.append(f"placement {im['place']}: no such image built")
    elif int(r["base"], 16) != int(im["image_base"], 16):
        bad.append(f"placement {im['place']}: the image is at {r['base']}, the record's at {im['image_base']}")
    elif r["image_sha256"] != im["image_sha256"]:
        bad.append(f"placement {im['place']}: flash bytes differ (record {im['image_sha256'][:16]}, "
                   f"rebuilt {r['image_sha256'][:16]})")
    elif r["sha256"] != im.get("fw_sha256"):
        note = "\n  note: the ELF file differs; the flash bytes are the same, and they decide"
# the sizes: every number and the images' flash bytes; an image's ELF file (sha256) is noted only, as above
elf = lambda z: dict(z, images=[{k: v for k, v in i.items() if k != "sha256"} for i in z.get("images", [])]) if z else z
c = s["configurations"].get(rec["adapter"])
if elf(c) != elf(rec["sizes"]):
    bad.append("the sizes copied into the record are not the rebuilt ones")
elif c != rec["sizes"]:
    note = "\n  note: the ELF file differs; the flash bytes are the same, and they decide"
if bad:
    print(f"{base}: DIFFERS\n" + "\n".join("  " + b for b in bad) + f"\n  ({src})")
    sys.exit(3)   # 3: differs; any other exit but 0 (an error of this program) is "could not be checked"
print(f"{base}: MATCH\n  {len(rec['images'])} images  ({src}){note}")
EOF
        case $? in 0) ;; 3) note 1 ;; *) echo "$(name "$rec"): could not be compared (error above)"; note 2 ;; esac
        ! declare -F ground_note >/dev/null || ground_note "$rec"
    done <<<"$recs"
    if [ "${VL_KEEP:-0}" = 1 ]; then echo "  kept: $tree"; else rm -rf "${tree:?}"; fi
done
exit "$worst"
