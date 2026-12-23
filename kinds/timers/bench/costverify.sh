#!/usr/bin/env bash
# Rebuild the images of the timers kind's one-context records and compare them with the checksums in the records:
# do the cycles and the bytes come from the code their record names? No board is needed and none is touched. As
# timersverify.sh (the concurrency series), for this series' records (lab/plans/2026-11-28-timers-cost.md, section 6).
#
# Usage: bash costverify.sh RECORD.json [RECORD.json ...]
#   records of bench/costrecords.py: records/timers/<board>/<adapter>.json (timers-bench/1) and
#   records/timers/sizes/<board>.json (timers-sizes/1)
#
# How: the records are taken board by board and commit by commit. The sources of the commit (bench_commit) are
# copied into a fresh directory: from git (git archive) when the repository has the commit, or from a tree without
# history (the public export) whose EXPORTED_FROM names it or whose SAME_SOURCES_TIMERS lists it (public-export.py).
# Its kinds/timers/bench/costbuild.sh table builds every image of the board, in the toolchain image the records
# name, with the libraries at the pins of kinds/timers/libs.lock (fetched, or copied from VL_TIMERS_LIBS_FROM and
# checked out again; a library with changed files is refused). Then:
#   - a cycle record: each of its images (placement, address, flash bytes: image_sha256 decides), the fixed part,
#     the boot stub and the toolchain must be the rebuilt ones, and the configuration's own pins (lab/tools/ownpins.py:
#     the lock lines of its unit's repository) must be the record's (the reviewer's ruling of 2026-12-14, as
#     protoverify.sh; every other pin is reported, not deciding); the ELF file (fw_sha256) is
#     reported if it differs (debug information can change without a changed byte in flash);
#   - a sizes record: every configuration's images and numbers (bytes, the counted sections, what was counted
#     apart), the reference's, the null image, the fixed part, the toolchain and the pins must be the rebuilt ones.
# Environment: VL_REPO, VL_TIMERS_LIBS_FROM, VL_TREE=1, VL_KEEP=1 as timersverify.sh.
# Exit: 0 every record matched, 1 one did not, 2 one could not be checked.
set -uo pipefail
export LC_ALL=C
HERE=$(cd "$(dirname "$0")" && pwd)
REPO=${VL_REPO:-$(cd "$HERE/../../.." && pwd)}
[ $# -ge 1 ] || { sed -n '2,23p' "$0"; exit 2; }
# a library branch's checkout is joined first, a tree of no known form refused (lab/tools/ground.sh)
if [ -f "$REPO/lab/tools/ground.sh" ]; then . "$REPO/lab/tools/ground.sh"; ground_enter kinds/timers/bench/costverify.sh "$@"; fi
command -v jq >/dev/null && command -v podman >/dev/null && command -v git >/dev/null || { echo "needs jq, git and podman" >&2; exit 2; }
TMPROOT=${TMPDIR:-/tmp}
worst=0
note() { [ "$1" -gt "$worst" ] && worst=$1; return 0; }
BOARDS=" nrf5340 stm32g0b1 stm32g474 stm32h723 samd20 rp2350 "

# group: "commit board image" -> records
declare -A group
for rec in "$@"; do
    case "$(jq -r '.schema // empty' "$rec" 2>/dev/null)" in
        timers-bench/1) base=$(basename "$(dirname "$rec")")/$(basename "$rec" .json) ;;
        timers-sizes/1) base=sizes/$(basename "$rec" .json) ;;
        *) echo "$(basename "$rec" .json): not a record of the timers cost series (timers-bench/1, timers-sizes/1)"; note 2; continue ;;
    esac
    commit=$(jq -r '.bench_commit // empty' "$rec"); img=$(jq -r '.toolchain_image // empty' "$rec")
    board=$(jq -r 'if .schema == "timers-sizes/1" then .board else ({"1":"nrf5340","2":"stm32g0b1","3":"stm32g474","4":"stm32h723","5":"samd20","6":"rp2350"}[.board_id | tostring]) end // empty' "$rec")
    case "$commit" in ""|unknown|*+dirty) echo "$base: commit '$commit' cannot be rebuilt (unknown, or uncommitted changes)"; note 2; continue ;; esac
    case "$BOARDS" in *" $board "*) ;; *) echo "$base: no board of the series ('$board')"; note 2; continue ;; esac
    [ -n "$img" ] || { echo "$base: no toolchain image"; note 2; continue; }
    group["$commit $board $img"]+="$rec"$'\n'
done

for key in $(printf '%s\n' "${!group[@]}" | sort | tr ' ' '|'); do
    IFS='|' read -r commit board img <<<"$key"
    recs=${group["$commit $board $img"]}
    name() { if [ "$(jq -r .schema "$1")" = timers-sizes/1 ]; then echo "sizes/$(basename "$1" .json)"; else echo "$(basename "$(dirname "$1")")/$(basename "$1" .json)"; fi; }
    fail() { while read -r r; do [ -z "$r" ] || { echo "$(name "$r"): $1"; ! declare -F ground_note >/dev/null || ground_note "$r"; }; done <<<"$recs"; note 2; }
    podman image exists "$img" || { fail "toolchain image $img not present (see toolchain/README.md)"; continue; }
    tree=$(mktemp -d "$TMPROOT/vl-costverify.XXXXXX")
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
         || { [ -f "$REPO/SAME_SOURCES_TIMERS" ] && grep -qx "${commit:0:12}" "$REPO/SAME_SOURCES_TIMERS"; }; then
        cp -a "$REPO/." "$tree/"
    elif [ ! -f "$REPO/EXPORTED_FROM" ] && declare -F ground_here >/dev/null && ground_here; then
        # repeat by the ledger: each record's ground printed (its ledger line, or the tools' proof), or it stops
        [ -n "$recs" ] || { rm -rf "${tree:?}"; continue; }
        ground_copy "$tree"; src="this tree, records made at $commit"
    else
        fail "commit $commit is not in $REPO"; rm -rf "${tree:?}"; continue
    fi
    kind=$tree/kinds/timers
    [ -f "$kind/bench/costbuild.sh" ] && [ -f "$kind/fetch.sh" ] || { fail "the sources of $src have no kinds/timers/bench/costbuild.sh or kinds/timers/fetch.sh"; rm -rf "${tree:?}"; continue; }
    # the toolchain image is the one costbuild.sh names; a record of another image cannot be rebuilt by it
    grep -qx "IMG=$img" "$kind/bench/costbuild.sh" || { fail "costbuild.sh of $src builds in another image than $img"; rm -rf "${tree:?}"; continue; }
    rm -rf "${kind:?}/build"   # a tree without history may carry a build: never compare with that, only with this one
    libs=$tree/libs
    # a release-style tree has a libs/ of its own (the libraries' files, release.sh): the libraries' copies go beside it
    # (a copy into it would nest, and the fetch would go to the network; the reviewer, 2026-12-14)
    [ ! -e "$libs" ] || libs=$tree/vl-check-libs
    if [ -n "${VL_TIMERS_LIBS_FROM:-}" ] && [ -d "$VL_TIMERS_LIBS_FROM" ]; then cp -a "$VL_TIMERS_LIBS_FROM" "$libs"; fi
    # tools-v1.1: a copied library that this tree does not pin is taken out, so the build reads pinned libraries only
    # (a record's own pin missing from the tree stops its check: the build cannot find its library)
    for d in "$libs"/*/; do [ -d "$d" ] || continue; n=$(basename "$d"); grep -qE "^$n[[:space:]]" "$tree/kinds/timers/libs.lock" || rm -rf "${d:?}"; done
    # fetch.sh checks out every pinned commit; a copied library with changed files is refused here
    dirty=""
    if LIBS=$libs bash "$kind/fetch.sh" > "$tree/libs.txt" 2>&1; then
        for d in "$libs"/*/; do
            [ -z "$(git -C "$d" status --porcelain 2>/dev/null)" ] || dirty="$dirty $(basename "$d")"
        done
    else
        fail "the libraries could not be fetched: $(tail -n 2 "$tree/libs.txt" | tr '\n' ' ')"; rm -rf "${tree:?}"; continue
    fi
    [ -z "$dirty" ] || { fail "libraries with changed files:$dirty"; rm -rf "${tree:?}"; continue; }
    if ! (cd "$kind" && LIBS=$libs bash bench/costbuild.sh table "$board") > "$tree/build.log" 2>&1; then
        fail "build failed ($src): $(tail -n 2 "$tree/build.log" | tr '\n' ' ')"; VL_KEEP=1; echo "  kept: $tree"; continue
    fi
    while read -r rec; do
        [ -n "$rec" ] || continue
        python3 -I - "$rec" "$kind/build/c1/$board" "$src, $img" "$tree" "$HERE/../../../lab/tools" "${VL_UNITS:-}" <<'EOF'
import glob, json, os, sys
rec, built, src = json.load(open(sys.argv[1])), sys.argv[2], sys.argv[3]
bj = json.load(open(os.path.join(built, "build.json")))
s = json.load(open(os.path.join(built, "sizes-c1.json")))
mans = [json.load(open(m)) for m in sorted(glob.glob(os.path.join(built, "bundle*.json")))]
bad, note = [], ""
if bj["toolchain"] != rec["toolchain"]:
    bad.append("the toolchain image is not the record's (toolchain.json)")
have, want = set(bj["libs_pinned"]) - {""}, set(rec["libs_pinned"]) - {""}
copy = "member_copy" in rec   # a configuration's copy of a sizes record (lab/tools/model/shared_copies.py)
# (tools-v1.21.26) a configuration's own sizes record, written per configuration from the start (step 2:
# configs/<id>/records/timers-sizes-<date>/<board>.json; one row, its own pins, no reference): checked as a copy is,
# its reference not (it has none)
own_rec = (not copy and rec.get("schema") == "timers-sizes/1" and "reference" not in rec and len(rec.get("rows") or {}) == 1
           and "/configs/" in sys.argv[1])
copy = copy or own_rec
if "adapter" not in rec and not copy:
    # a sizes record (every configuration's numbers in one record): every pin this tree builds with must be one of the
    # record's (tools-v1.1, the owner's yes of 2026-12-07), the record's other pins reported
    if have - want:
        bad.append(f"pins of this tree that are not the record's: {', '.join(sorted(have - want)[:4])}")
    elif want - have:
        note += f"; {len(want - have)} of the record's pins not in this tree (other libraries), reported"
else:
    # the configuration's own pins decide (the reviewer's ruling of 2026-12-14, as protoverify.sh): those of the lock lines
    # whose repository is its unit's (lab/tools/ownpins.py, the units' unit.tsv in this tree's libs/ or VL_UNITS); every
    # other pin of the tree or of the record (other libraries, the tools' dependencies) is reported, not deciding. A row
    # of the tools' own (no unit declares it) has no pin of its own.
    # A configuration's copy of a sizes record: its one row's configuration (the reference's copy: none, the tools').
    sys.path.insert(0, sys.argv[5])
    import ownpins
    ad = rec["adapter"] if "adapter" in rec else next(iter(rec["rows"]), None)
    own = ownpins.own([sys.argv[4]] + [x for x in sys.argv[6].split(":") if x], "timers", ad,
                      [os.path.join(sys.argv[4], "kinds/timers/libs.lock")]) if ad else None
    b_, n_ = ownpins.decide(have, want, own)
    bad += b_
    note += "".join("\n  note: " + x for x in n_)
if s["fixed_sha256"] != rec["fixed_sha256"]:
    bad.append("the fixed part differs")
NUM = ("flash_bytes", "code_bytes", "const_bytes", "ram_static_bytes", "ram_per_alarm_bytes", "adapter_per_alarm_bytes",
       "stub_code_bytes", "stub_ram_bytes", "timer_n")
if rec["schema"] == "timers-sizes/1":
    base = "sizes/" + rec["board"]
    what = f"{len(rec['rows'])} configurations and the reference"
    if copy:
        base = sys.argv[1].split("/configs/")[1].split("/")[0] + "/" + base
        what = (f"its configuration ({', '.join(rec['rows'])})" if rec["rows"] else "the reference") + " (a configuration's copy)"
    if s["null"]["sha256"] != rec["null"]["sha256"]:
        if copy:   # the null image is built with the board's whole table: another library's presence moves its ELF
            note += "; the null image's ELF differs (built with this tree's table of configurations), reported"
        else:
            bad.append("the null image differs")
    ref = s["null"]["ref"]
    if own_rec:   # named by its own directory, so that a copy of the same configuration and board is not its line
        base = sys.argv[1].split("/configs/")[1].split("/")[0] + "/" + os.path.basename(os.path.dirname(sys.argv[1])) + "/" + rec["board"]
        what = f"its configuration ({', '.join(rec['rows'])}) (its own record)"
    elif any(ref[k] != rec["reference"][k] for k in NUM) or ref["sections"] != rec["reference"]["sections"]:
        bad.append("the reference's sizes differ")
    if copy and set(rec["rows"]) - set(s["configurations"]):
        bad.append("its configuration was not built in this tree")
    elif not copy and set(s["configurations"]) != set(rec["rows"]):
        bad.append("not the same configurations")
    for a, row in sorted(rec["rows"].items()):
        c = s["configurations"].get(a)
        if c is None:
            continue
        key = lambda ims: [(i["place"], i["base"], i["image_sha256"]) for i in ims]
        if key(c["images"]) != key(row["images"]):
            bad.append(f"{a}: its images' flash bytes or addresses differ")
        elif [i["sha256"] for i in c["images"]] != [i["sha256"] for i in row["images"]]:
            note += "" if "ELF" in note else "; ELF files differ (flash bytes the same)"
        if (any(c[k] != row[k] for k in NUM) or c["sections"] != row["sections"]
                or c.get("apart_not_linked", []) != row["apart_not_linked"]):
            bad.append(f"{a}: its sizes differ")
else:
    # its directory and its file's name (as name() above): "<board>/<adapter>" of a record at records/timers/<board>/
    # <adapter>.json; "timers-<date>/<board>" of a dated one (tools-v1.21.26: before, "<dir>/<adapter>", which no
    # dated record's line could be told by)
    base = os.path.basename(os.path.dirname(sys.argv[1])) + "/" + os.path.basename(sys.argv[1])[:-5]
    what = f"{len(rec['images'])} images"
    ims = {(i["adapter"], i["place"]): i for m in mans for i in m["images"]}
    if {m["boot_image_sha256"] for m in mans} != {rec["boot_image_sha256"]}:
        bad.append("the boot stub differs")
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
            note += "" if "ELF" in note else "\n  note: the ELF file differs; the flash bytes are the same, and they decide"
    c = s["configurations"].get(rec["adapter"])
    if c is None or any(c[k] != rec["sizes"][k] for k in NUM):
        bad.append("the sizes copied into the record are not the rebuilt ones")
if bad:
    print(f"{base}: DIFFERS\n" + "\n".join("  " + b for b in bad) + f"\n  ({src})")
    sys.exit(3)   # 3: differs; any other exit but 0 (an error of this program) is "could not be checked"
print(f"{base}: MATCH\n  {what}  ({src}){note}")
EOF
        case $? in 0) ;; 3) note 1 ;; *) echo "$(name "$rec"): could not be compared (error above)"; note 2 ;; esac
        ! declare -F ground_note >/dev/null || ground_note "$rec"
    done <<<"$recs"
    if [ "${VL_KEEP:-0}" = 1 ]; then echo "  kept: $tree"; else rm -rf "${tree:?}"; fi
done
exit "$worst"
