#!/usr/bin/env bash
# The check of the configurations' copies of the CRC sizes records (configs/<id>/records/crc-sizes/<core>.json,
# lab/tools/model/shared_copies.py; the reviewer's ruling of 2026-12-14): each copy's configuration cross-compiled alone
# from this joined tree (the tools and the branches it holds), as cross.sh builds it (bench/crcsizecheck.py), and its
# row compared with the copy's at every optimisation level; the configuration's own pins (lab/tools/ownpins.py) decide,
# every other pin is reported. No board is needed and none is touched.
#
# Usage: bash crcsizecheck.sh COPY.json [COPY.json ...]   (paths relative to the tree, or absolute in it)
# Environment: VL_REPO (default: the tree this script is in), VL_LIBS_FROM (fetched libraries to copy instead of
# fetching), VL_KEEP=1 (keep the build). Exit 0: every copy matches; 1: one differs; 2: one could not be checked.
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
REPO=${VL_REPO:-$(cd "$HERE/../../.." && pwd)}
command -v jq >/dev/null && command -v podman >/dev/null || { echo "needs jq and podman" >&2; exit 2; }
[ $# -gt 0 ] || { echo "usage: crcsizecheck.sh COPY.json..." >&2; exit 2; }
rel=()
for c in "$@"; do
    a=$(cd "$(dirname "$c")" 2>/dev/null && pwd)/$(basename "$c")
    case "$a" in "$REPO"/*) rel+=("${a#"$REPO"/}") ;; *) echo "$c: not in $REPO" >&2; exit 2 ;; esac
    [ "$(jq -r '.schema // empty' "$a")" = crc-sizes/1 ] && [ "$(jq -r 'has("member_copy")' "$a")" = true ] \
        || { echo "$c: not a configuration's copy of a CRC sizes record" >&2; exit 2; }
done
img=$(jq -r .toolchain_image "$REPO/${rel[0]}")
for r in "${rel[@]}"; do [ "$(jq -r .toolchain_image "$REPO/$r")" = "$img" ] || { echo "$r: another toolchain image" >&2; exit 2; }; done
podman image exists "$img" || { echo "toolchain image $img not present (see toolchain/README.md)" >&2; exit 2; }
tree=$(mktemp -d "${TMPDIR:-/tmp}/vl-crcsizecheck.XXXXXX")
cp -a "$REPO/." "$tree/" && rm -rf "${tree:?}/kinds/crc/build"
libs=$tree/vl-check-libs
if [ -n "${VL_LIBS_FROM:-}" ] && [ -d "$VL_LIBS_FROM" ]; then cp -a "$VL_LIBS_FROM" "$libs"; fi
for d in "$libs"/*/; do [ -d "$d" ] || continue; n=$(basename "$d"); grep -qE "^$n[[:space:]]" "$tree/kinds/crc/libs.lock" || rm -rf "${d:?}"; done
(cd "$tree/kinds/crc" && LIBS=$libs bash fetch.sh) > "$tree/pins.txt" 2> "$tree/fetch.log" \
    || { echo "the libraries could not be fetched: $(tail -n 2 "$tree/fetch.log" | tr '\n' ' ')"; exit 2; }
for d in "$libs"/*/; do [ -z "$(git -C "$d" status --porcelain 2>/dev/null)" ] || { echo "a library with changed files: $(basename "$d")"; exit 2; }; done
podman run --rm --network=none -v "$tree":/work:Z -v "$libs":/libs:ro,Z -w /work/kinds/crc "$img" \
    sh -c "make --no-print-directory LIBS=/libs gen >/dev/null && LIBS=/libs python3 -I bench/crcsizecheck.py . build/xcheck-out $(printf '/work/%s ' "${rel[@]}")" \
    > "$tree/build.log" 2>&1 || { echo "the builds failed: $(tail -n 3 "$tree/build.log" | tr '\n' ' ')"; echo "  kept: $tree"; exit 2; }
toolchain=$(podman run --rm "$img" cat /etc/verified-libs/toolchain.json)
python3 -I - "$tree" "$toolchain" "$REPO/lab/tools" <<'EOF'
import glob, json, os, sys
tree, toolchain, tools = sys.argv[1], json.loads(sys.argv[2]), sys.argv[3]
sys.path.insert(0, tools)
import ownpins
have = [l.strip() for l in open(os.path.join(tree, "pins.txt")) if l.strip()]
worst = 0
for f in sorted(glob.glob(os.path.join(tree, "kinds/crc/build/xcheck-out/*.json")), key=lambda x: int(os.path.basename(x)[:-5])):
    o = json.load(open(f))
    cp = o["copy"][len("/work/"):]
    rec = json.load(open(os.path.join(tree, cp)))
    cfg = cp.split("/configs/")[1].split("/")[0]
    use = json.load(open(os.path.join(tree, cp.split("/records/")[0], "use.json")))
    own = None if cp.startswith("kinds/") else ownpins.own([tree], "crc", use["config"], [os.path.join(tree, "kinds/crc/libs.lock")])
    bad, notes = ownpins.decide(have, rec["libs_pinned"], own)
    if rec["toolchain"] != toolchain:
        bad.append("the toolchain is not the copy's")
    for k, row in rec["rows"].items():
        for opt, v in row.items():
            w = o["rebuilt"]["rows"][k][opt]
            diff = [x for x in ("code", "table", "ram", "flash", "symbols") if v[x] != w[x]]
            if diff:
                bad.append(f"{k} {opt}: {', '.join(diff)} differ (copy {[v[x] for x in diff if x != 'symbols']}, rebuilt {[w[x] for x in diff if x != 'symbols']})")
    for b, units in rec.get("boards", {}).items():
        for ad, v in units.items():
            w = o["rebuilt"]["boards"][b][ad]
            diff = [x for x in ("code", "table", "ram", "flash", "symbols") if v[x] != w[x]]
            if diff:
                bad.append(f"{b} {ad}: {', '.join(diff)} differ")
    name = f"{cfg}/crc-sizes/{rec['core']}"
    what = ", ".join(f"{k} {'/'.join(r)}" for k, r in rec["rows"].items()) or ", ".join(a for u in rec.get("boards", {}).values() for a in u)
    if bad:
        print(f"{name}: DIFFERS  ({what})\n" + "\n".join("  " + b for b in bad)); worst = max(worst, 1)
    else:
        print(f"{name}: MATCH  {what}" + "".join("; " + n for n in notes))
sys.exit(worst)
EOF
rc=$?
if [ "${VL_KEEP:-0}" = 1 ]; then echo "  kept: $tree"; else rm -rf "${tree:?}"; fi
exit $rc
