#!/usr/bin/env bash
# The check of the configurations' copies of the CRC sizes records (configs/<id>/records/crc-sizes/<core>.json,
# lab/tools/model/shared_copies.py; the reviewer's ruling of 2026-12-14; and from tools-v1.21.26 a configuration's own
# sizes record, configs/<id>/records/crc-sizes-<date>/<core>.json, as a copy): each copy's configuration cross-compiled alone
# from this joined tree (the tools and the branches it holds), as cross.sh builds it (bench/crcsizecheck.py), and its
# row compared with the copy's at every optimisation level; the configuration's own pins (lab/tools/ownpins.py) decide,
# every other pin is reported. No board is needed and none is touched.
#
# Usage: bash crcsizecheck.sh COPY.json [COPY.json ...]   (anywhere: in the tree, or a branch's part, as check-lib.sh
#   passes them; each is copied into the build's tree; its configuration from the use.json beside its records/, or,
#   where there is none, from its row)
# Environment: VL_REPO (default: the tree this script is in), VL_LIBS_FROM (fetched libraries to copy instead of
# fetching), VL_KEEP=1 (keep the build). Exit 0: every copy matches; 1: one differs; 2: one could not be checked.
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
REPO=${VL_REPO:-$(cd "$HERE/../../.." && pwd)}
command -v jq >/dev/null && command -v podman >/dev/null || { echo "needs jq and podman" >&2; exit 2; }
[ $# -gt 0 ] || { echo "usage: crcsizecheck.sh COPY.json..." >&2; exit 2; }
abs=()
for c in "$@"; do
    a=$(cd "$(dirname "$c")" 2>/dev/null && pwd)/$(basename "$c")
    # a configuration's copy (member_copy), or (tools-v1.21.26) a configuration's own sizes record, written per
    # configuration from the start (configs/<id>/records/crc-sizes-<date>/<core>.json: one row, its own pins)
    [ -f "$a" ] && [ "$(jq -r '.schema // empty' "$a")" = crc-sizes/1 ] \
        && { [ "$(jq -r 'has("member_copy")' "$a")" = true ] || { case $a in */configs/*/records/crc-sizes-20*/*.json) true ;; *) false ;; esac && [ "$(jq -r '.rows | length' "$a")" = 1 ]; }; } \
        || { echo "$c: not a configuration's copy or own record of a CRC sizes record" >&2; exit 2; }
    abs+=("$a")
done
img=$(jq -r .toolchain_image "${abs[0]}")
for a in "${abs[@]}"; do [ "$(jq -r .toolchain_image "$a")" = "$img" ] || { echo "$a: another toolchain image" >&2; exit 2; }; done
podman image exists "$img" || { echo "toolchain image $img not present (see toolchain/README.md)" >&2; exit 2; }
tree=$(mktemp -d "${TMPDIR:-/tmp}/vl-crcsizecheck.XXXXXX")
cp -a "$REPO/." "$tree/" && rm -rf "${tree:?}/kinds/crc/build"
mkdir -p "$tree/vl-copies"; : > "$tree/vl-copies/orig.tsv"
nc=0; for a in "${abs[@]}"; do cp "$a" "$tree/vl-copies/$nc.json"; printf '%s\t%s\n' "$nc" "$a" >> "$tree/vl-copies/orig.tsv"; nc=$((nc + 1)); done
libs=$tree/vl-check-libs
if [ -n "${VL_LIBS_FROM:-}" ] && [ -d "$VL_LIBS_FROM" ]; then cp -a "$VL_LIBS_FROM" "$libs"; fi
for d in "$libs"/*/; do [ -d "$d" ] || continue; n=$(basename "$d"); grep -qE "^$n[[:space:]]" "$tree/kinds/crc/libs.lock" || rm -rf "${d:?}"; done
(cd "$tree/kinds/crc" && LIBS=$libs bash fetch.sh) > "$tree/pins.txt" 2> "$tree/fetch.log" \
    || { echo "the libraries could not be fetched: $(tail -n 2 "$tree/fetch.log" | tr '\n' ' ')"; exit 2; }
for d in "$libs"/*/; do [ -z "$(git -C "$d" status --porcelain 2>/dev/null)" ] || { echo "a library with changed files: $(basename "$d")"; exit 2; }; done
podman run --rm --network=none -v "$tree":/work:Z -v "$libs":/libs:ro,Z -w /work/kinds/crc "$img" \
    sh -c "make --no-print-directory LIBS=/libs gen >/dev/null && LIBS=/libs python3 -I bench/crcsizecheck.py . build/xcheck-out $(seq -f '/work/vl-copies/%g.json' 0 $((nc - 1)) | tr '\n' ' ')" \
    > "$tree/build.log" 2>&1 || { echo "the builds failed: $(tail -n 3 "$tree/build.log" | tr '\n' ' ')"; echo "  kept: $tree"; exit 2; }
toolchain=$(podman run --rm "$img" cat /etc/verified-libs/toolchain.json)
python3 -I - "$tree" "$toolchain" "$REPO/lab/tools" "${VL_UNITS:-}" <<'EOF'
import glob, json, os, sys
tree, toolchain, tools, units = sys.argv[1], json.loads(sys.argv[2]), sys.argv[3], [x for x in sys.argv[4].split(":") if x]
orig = dict(l.rstrip("\n").split("\t") for l in open(os.path.join(tree, "vl-copies/orig.tsv")))
sys.path.insert(0, tools)
import ownpins
have = [l.strip() for l in open(os.path.join(tree, "pins.txt")) if l.strip()]
worst = 0
outs = sorted(glob.glob(os.path.join(tree, "kinds/crc/build/xcheck-out/*.json")), key=lambda x: int(os.path.basename(x)[:-5]))
if len(outs) != len(orig):   # every copy given has its rebuilt row, or nothing is decided
    print(f"rebuilt {len(outs)} of the {len(orig)} copies given: nothing compared")
    sys.exit(2)
for f in outs:
    o = json.load(open(f))
    cp = orig[os.path.basename(o["copy"])[:-5]]          # the copy as given (its path names its configuration)
    rec = json.load(open(os.path.join(tree, o["copy"][len("/work/"):])))
    cfg = cp.split("/configs/")[1].split("/")[0]
    uf = os.path.join(cp.split("/records/")[0], "use.json")
    if os.path.isfile(uf):
        ad = json.load(open(uf))["config"]
    else:   # its row (a variant's is its base configuration's: the same unit, the same own pins) or its board unit
        ad = next(iter(rec["rows"]), None)
        ad = "adapter_" + ad if ad else next(a for u in rec.get("boards", {}).values() for a in u)
    ours = "/kinds/" in cp and "/libs/" not in cp
    own = None if ours else ownpins.own([tree] + units, "crc", ad, [os.path.join(tree, "kinds/crc/libs.lock")])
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
    if "member_copy" not in rec:   # its own record: named by its own directory (crc-sizes-<date>), as verifyline.py finds it
        name = f"{cfg}/{os.path.basename(os.path.dirname(cp))}/{rec['core']}"
    what = ", ".join(f"{k} {'/'.join(r)}" for k, r in rec["rows"].items()) or ", ".join(a for u in rec.get("boards", {}).values() for a in u)
    if bad:
        print(f"{name}: DIFFERS\n" + "\n".join("  " + b for b in bad) + f"\n  ({what})"); worst = max(worst, 1)
    else:
        print(f"{name}: MATCH\n  {what}" + "".join("\n  note: " + n for n in notes))
sys.exit(worst)
EOF
rc=$?
if [ "${VL_KEEP:-0}" = 1 ]; then echo "  kept: $tree"; else rm -rf "${tree:?}"; fi
exit $rc
