#!/bin/bash
# test_oneverify_empty.sh: oneverify.sh on a record without a result for its board (an adapter that is all zero there) in a tree whose use file leaves
# it out of that board's bundles: a line of its own, exit 2, neither MATCH nor DIFFERS, and no verdict line for the ledger. Built, it is compared as
# every record. A record with a result that is left out, and one without that is missing for another reason, DIFFER; a build that fails says so. A tree of our own whose onebuild.sh writes the manifest: no build, only the image's name is asked for.
set -u
T=$(cd "$(dirname "$0")/../../.." && pwd); W=$(mktemp -d "${TMPDIR:-/tmp}/ove.XXXXXX") || exit 2; trap 'rm -rf "${W:?}"' EXIT
fail=0; ok() { echo "ok   $1"; }; bad() { echo "FAIL $1"; fail=1; }
IMG=$(sed -n 's/^IMG=//p' "$T/firmware/nrf5340-rb-bench/onebuild.sh"); d=$W/tree/firmware/nrf5340-rb-bench; mkdir -p "$d" "$W/tree/lab/tools" "$W/samd20"
cat > "$d/onebuild.sh" <<X
IMG=$IMG
[ ! -f "$W/leave" ] || echo "\$2: left out of the bundles (their use files): \$(cat "$W/leave")" >&2
[ ! -f "$W/broken" ] || { echo "\$2: build failed, see the log" >&2; exit 1; }
mkdir -p build/v2/\$2; cp "$W/manifest.json" build/v2/\$2/bundle1.json; echo '{"toolchain": {}}' > build/v2/\$2/build.json
X
rec() { # FILE VALUE
    printf '{"schema": "rb-bench/2", "board_id": 5, "bench_commit": "0123456789ab", "toolchain_image": "%s", "toolchain": {}, "adapter": "adapter_x", "fixed_sha256": "f", "boot_image_sha256": "b", "images": [{"place": 0, "image_base": "0x1000", "image_sha256": "i", "fw_sha256": "e", "runs": [{"results": {"single/cache_off": {"push": %s, "pop": null}}}]}]}\n' "$IMG" "$2" > "$W/samd20/$1.json"; }
man() { printf '{"fixed_sha256": "f", "boot_image_sha256": "b", "images": [%s]}\n' "$1" > "$W/manifest.json"; }
run() { VL_TREE=1 VL_REPO=$W/tree TMPDIR=$W bash "$T/firmware/nrf5340-rb-bench/oneverify.sh" "$W/samd20/$1.json" > "$W/out" 2>&1; rc=$?; line=$(python3 -I -B "$T/lab/tools/model/verifyline.py" "$W/out" "records/bench-v2/samd20/$1.json"); }
B='{"adapter": "adapter_x", "place": 0, "base": "0x1000", "image_sha256": "i", "sha256": "e"}'
rec empty null; rec full '{"min": 1}'
man ""; echo "adapter_w,adapter_x" > "$W/leave"; run empty; [ $rc = 2 ] && head -n 1 "$W/out" | grep -q '^samd20/empty: nothing to compare: the record holds no result for this board' && ! grep -qE 'MATCH|DIFFERS' "$W/out" && [ -z "$line" ] \
    && ok "no result, left out: nothing to compare, exit 2, no verdict for the ledger" || bad "no result, left out: rc $rc, '$line', $(head -n 2 "$W/out" | tr '\n' ' ')"
run full; [ $rc = 1 ] && [[ $line == "samd20/full: DIFFERS"* ]] && ok "a result, left out: DIFFERS" || bad "a result, left out: rc $rc, '$line'"
: > "$W/broken"; run empty; [ $rc = 2 ] && head -n 1 "$W/out" | grep -q '^samd20/empty: build failed' && ! grep -qE 'nothing to compare|MATCH|DIFFERS' "$W/out" && [ -z "$line" ] \
    && ok "no result, left out, and the build fails: build failed" || bad "a failed build: rc $rc, $(head -n 2 "$W/out" | tr '\n' ' ')"; rm "${W:?}/broken"
for l in "" adapter_xy; do rm -f "${W:?}/leave"; [ -z "$l" ] || echo "$l" > "$W/leave"; run empty; [ $rc = 1 ] && [[ $line == "samd20/empty: DIFFERS"* ]] && ok "no result, missing, not left out (${l:-nothing left out}): DIFFERS" \
    || bad "no result, missing, not left out ($l): rc $rc, $(head -n 1 "$W/out")"; done; rm -f "${W:?}/leave"
man "$B"; for r in empty full; do run $r; [ $rc = 0 ] && [[ $line == "samd20/$r: MATCH"* ]] && ok "$r, built with the same bytes: MATCH" || bad "$r, built: rc $rc, '$line' $(tail -n 2 "$W/out")"; done
man "${B/\"i\"/\"j\"}"; run empty; [ $rc = 1 ] && [[ $line == "samd20/empty: DIFFERS"* ]] && ok "no result, built with other bytes: DIFFERS" || bad "no result, other bytes: rc $rc, '$line'"
exit $fail
