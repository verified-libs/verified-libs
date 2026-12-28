#!/usr/bin/env bash
# The check of the cryptographic-primitives kind's host known-answer records (configs/<id>/records/crypto-host-<date>/
# host.json, crypto-host/1; the roll's check, update.tsv "verify crypto-host"): each record's configuration's host test
# run again from this joined tree (make test and make large, bench/hostbuild.py, in the record's toolchain image), the
# record made again from its output (bench/hostrecords.py), and its sets, builds and verdict compared with the
# record's: the same sets with the same counts MATCH (but for cases the test has had since, its LATER lines). No board is needed and none is touched.
#
# Usage: bash cryptohostverify.sh RECORD.json [RECORD.json ...]
# Environment: VL_REPO (default: the tree this script is in), VL_LIBS_FROM (fetched libraries to copy instead of
# fetching), VL_KEEP=1 (keep the build). Prints "<dir>/host: MATCH ..." or "... DIFFERS ..." per record. Exit 0: every
# record matches; 1: one differs; 2: one could not be checked.
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
REPO=${VL_REPO:-$(cd "$HERE/../../.." && pwd)}
command -v jq >/dev/null && command -v podman >/dev/null || { echo "needs jq and podman" >&2; exit 2; }
[ $# -gt 0 ] || { echo "usage: cryptohostverify.sh RECORD.json..." >&2; exit 2; }
# a library branch's checkout is joined first, a tree of no known form refused (lab/tools/ground.sh), as cryptoverify.sh
if [ -f "$REPO/lab/tools/ground.sh" ]; then . "$REPO/lab/tools/ground.sh"; ground_enter kinds/crypto/bench/cryptohostverify.sh "$@"; fi
abs=(); ads=()
for c in "$@"; do
    a=$(cd "$(dirname "$c")" 2>/dev/null && pwd)/$(basename "$c")
    [ -f "$a" ] && [ "$(jq -r '.schema // empty' "$a")" = crypto-host/1 ] || { echo "$c: not a crypto-host/1 record" >&2; exit 2; }
    abs+=("$a"); ads+=("$(jq -r .adapter "$a")")
done
img=$(jq -r .toolchain_image "${abs[0]}")
for a in "${abs[@]}"; do [ "$(jq -r .toolchain_image "$a")" = "$img" ] || { echo "$a: another toolchain image" >&2; exit 2; }; done
podman image exists "$img" || { echo "toolchain image $img not present (see toolchain/README.md)" >&2; exit 2; }
tree=$(mktemp -d "${TMPDIR:-/tmp}/vl-cryptohost.XXXXXX")
cp -a "$REPO/." "$tree/" && rm -rf "${tree:?}/kinds/crypto/build"
libs=$tree/vl-check-libs
if [ -n "${VL_LIBS_FROM:-}" ] && [ -d "$VL_LIBS_FROM" ]; then cp -a "$VL_LIBS_FROM" "$libs"; fi
(cd "$tree/kinds/crypto" && LIBS=$libs bash fetch.sh) > "$tree/pins.txt" 2> "$tree/fetch.log" \
    || { echo "the libraries could not be fetched: $(tail -n 2 "$tree/fetch.log" | tr '\n' ' ')"; exit 2; }
only=$(printf '%s ' "${ads[@]}")
ONLY=$only bash "$tree/kinds/crypto/fetch.sh" --vectors > "$tree/vectors.txt" 2> "$tree/vectors.log" \
    || { echo "not checked: the host test's published vectors could not be fetched (kinds/crypto/vectors/vectors.lock): $(tail -n 2 "$tree/vectors.log" | tr '\n' ' ')"; exit 2; }
podman run --rm --network=none -v "$tree":/work:Z -v "$libs":/libs:ro,Z -w /work/kinds/crypto "$img" \
    sh -c "make --no-print-directory LIBS=/libs ONLY='$only' test large" > "$tree/build.log" 2>&1
rc=$?
KB_ADAPTERS=$(IFS=,; echo "${ads[*]}") python3 -I "$tree/kinds/crypto/bench/hostrecords.py" "$tree/vl-rebuilt" \
    "$tree/kinds/crypto/build/host" > "$tree/records.log" 2>&1
python3 -I - "$tree" "$rc" "${abs[@]}" <<'EOF'
import json, os, sys
tree, rc, recs = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
f = os.path.join(tree, "kinds/crypto/build/host/host-kat.json")
kat = json.load(open(f)) if os.path.isfile(f) else {}
worst = 0
for p in recs:
    rec = json.load(open(p))
    name = f"{os.path.basename(os.path.dirname(p))}/{os.path.basename(p)[:-5]}"
    r = os.path.join(tree, "vl-rebuilt", "host", f"{rec['adapter']}.json")
    if not os.path.isfile(r):
        print(f"{name}: not checked (the host test {'failed' if rc else 'wrote no record'}; {tree})")
        worst = max(worst, 2)
        continue
    new = json.load(open(r))
    # cases a set got after this record was made have run and passed (else there is no record): the record counts without them
    have, runs = {s["name"]: s["vectors"] for s in rec["sets"]}, [v for v in kat[rec["adapter"]].values() if isinstance(v, dict)]
    for s in new["sets"]:
        later = {v.get("later", {}).get(s["name"], 0) for v in runs if "sets" in v}
        if len(later) == 1 and have.get(s["name"]) == s["vectors"] - min(later):
            s["vectors"], s["passed"] = (s[k] - min(later) for k in ("vectors", "passed"))
    key = lambda x: (x["sets"], x["host_builds"], x["pass"], x.get("board_sets_on_host"), x.get("not_taken"), x.get("refused_output"), x.get("not_defined_by_c"))
    if key(new) == key(rec):
        n = sum(s["vectors"] for s in rec["sets"])
        print(f"{name}: MATCH\n  host known answers run again: {len(rec['sets'])} sets, {n} vectors, the same counts "
              f"({', '.join(rec['host_builds'])})")
    else:
        print(f"{name}: DIFFERS\n  host known answers run again: {json.dumps(key(new))} against the record's "
              f"{json.dumps(key(rec))}")
        worst = max(worst, 1)
sys.exit(worst)
EOF
w=$?
[ "${VL_KEEP:-0}" = 1 ] || [ $w != 0 ] || rm -rf "${tree:?}"
exit $w
