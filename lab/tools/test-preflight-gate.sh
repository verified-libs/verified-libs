#!/bin/bash
# The cases of lab/tools/preflight-gate.sh (the reviewer, 2026-12-04): a gate file's last line, slow or fast, and a fast
# one taken only for a candidate that changes no records, images or numbers; a fast run (--fast-run) the same. Each
# case is a made-up commit in a throwaway clone of this tree, its gate file written by hand in a directory of its own.
# Usage: bash lab/tools/test-preflight-gate.sh    exit 0: every case as expected
set -u
ROOT=$(git rev-parse --show-toplevel)
T=$(mktemp -d "${TMPDIR:-/tmp}/vl-gate.XXXXXX"); trap 'rm -rf "$T"' EXIT
git clone -q --shared "$ROOT" "$T/r" && cd "$T/r" && git checkout -q --detach "$(git -C "$ROOT" rev-parse HEAD)" || exit 2
git config user.name test; git config user.email test@invalid
base=$(git rev-parse HEAD)
export VL_PREFLIGHT_DIR=$T/pf VL_GATE_MAIN=$base
mkdir -p "$T/pf"
fails=0
# gcase NAME WANT(through|refused) LAST_LINE(H for the head) FAST_RUN(0|1) PATH...: PATH changed and committed
gcase() {
    local name=$1 want=$2 line=$3 fr=$4 p out rc got; shift 4
    git reset -q --hard "$base"
    for p in "$@"; do mkdir -p "$(dirname "$p")"; printf '\ntest change\n' >> "$p"; done
    [ $# = 0 ] || { git add -A && git commit -q -m "test: $name"; }
    local head; head=$(git rev-parse HEAD)
    [ -z "$line" ] || printf 'preflight of a test\n%s\n' "${line//H/$head}" > "$T/pf/$head.txt"
    out=$(bash "$ROOT/lab/tools/preflight-gate.sh" "$T/r" test-tool $([ "$fr" = 1 ] && echo --fast-run) 2>&1); rc=$?
    got=refused; [ "$rc" = 0 ] && got=through
    if [ "$got" = "$want" ]; then echo "ok   $name: $got"; else
        echo "FAIL $name: $got (want $want), rc $rc"; sed 's/^/     /' <<<"$out" | tail -n 2; fails=$((fails + 1)); fi
}
gcase "no gate file" refused "" 0 README.md
gcase "a slow pre-flight, records changed" through "preflight ok H (slow)" 0 records/README.md
gcase "an earlier gate file's line (slow)" through "preflight ok H" 0 firmware/common/benchboot.c
gcase "a fast pre-flight, a text file changed (README.md)" through "preflight ok H (fast)" 0 README.md
gcase "a fast pre-flight, a page's source changed (site/content)" through "preflight ok H (fast)" 0 "$(git ls-files site/content | grep -m1 '\.md$')"
gcase "a fast pre-flight, a record changed" refused "preflight ok H (fast)" 0 "$(git ls-files records/crc | grep -m1 '\.json$')"
gcase "a fast pre-flight, a firmware file changed" refused "preflight ok H (fast)" 0 firmware/common/benchboot.c
gcase "a fast pre-flight, a page data file changed (site/data)" refused "preflight ok H (fast)" 0 "$(git ls-files site/data | grep -m1 '\.json$')"
gcase "a fast pre-flight, a kind's table changed (kinds/crc/configs.txt)" refused "preflight ok H (fast)" 0 kinds/crc/configs.txt
gcase "a fast pre-flight, a kind's text changed (kinds/crc/README.md, claims.tsv)" through "preflight ok H (fast)" 0 kinds/crc/README.md kinds/pools/claims.tsv
gcase "a fast run after a slow pre-flight, a firmware file changed" refused "preflight ok H (slow)" 1 firmware/common/benchboot.c
gcase "a fast run after a slow pre-flight, a text file changed" through "preflight ok H (slow)" 1 README.md
gcase "a text-only pre-flight" refused "preflight ok H (text only)" 0 README.md
gcase "a pre-flight without the quick test" refused "preflight ok H (quick test left out)" 0 README.md
gcase "another head's line" refused "preflight ok 0000000000000000000000000000000000000000 (fast)" 0 README.md
VL_GATE_MAIN=no-such-ref gcase "a fast pre-flight, the difference cannot be made (REF unknown)" refused "preflight ok H (fast)" 0 README.md
echo "$fails cases not as expected"
[ "$fails" = 0 ]
