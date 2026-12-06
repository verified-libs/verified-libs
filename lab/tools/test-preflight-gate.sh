#!/bin/bash
# The cases of lab/tools/preflight-gate.sh (the reviewer, 2026-12-04): a gate file's last line, slow or fast, and a fast
# one taken only for a candidate that changes no records, images or numbers; a fast run (--fast-run) the same. Each
# case is a made-up commit in a throwaway clone of this tree, its gate file written by hand in a directory of its own.
# The two tracks (lab/tools/track.py; the reviewer's (B1), 2026-12-06): the track of a publication (the newest commit
# with a passing full test, failing closed), the rule lists' guard (--lists-reviewed), and which records the content
# track rebuilds (track.py records: none for one removed or moved unchanged).
# Usage: bash lab/tools/test-preflight-gate.sh    exit 0: every case as expected
set -u
ROOT=$(git rev-parse --show-toplevel)
T=$(mktemp -d "${TMPDIR:-/tmp}/vl-gate.XXXXXX"); trap 'rm -rf "$T"' EXIT
git clone -q --shared "$ROOT" "$T/r" && cd "$T/r" && git checkout -q --detach "$(git -C "$ROOT" rev-parse HEAD)" || exit 2
git config user.name test; git config user.email test@invalid
base=$(git rev-parse HEAD)
export VL_PREFLIGHT_DIR=$T/pf VL_GATE_MAIN=$base VL_FULLTEST_PASSED=$T/passed.tsv VL_PREFLIGHT_OVERRIDES=$T/overrides.tsv
unset LISTS_REVIEWED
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
gcase "a content pre-flight, a board job or a full test (no quick test)" refused "preflight ok H (content)" 0 README.md

# xcase NAME WANT TOOL LAST_LINE PASSED ARGS CMD: on $base, CMD (bash -c, in the clone) committed; passed.tsv as PASSED
# says ("": none; "base"; "head": the commit made, as after its own full test; "bad": a line that is not a commit;
# "dir": unreadable, a directory; "other": a commit no clone has); the gate called with TOOL and ARGS (words, eval)
xcase() {
    local name=$1 want=$2 tool=$3 line=$4 passed=$5 args=$6 cmd=$7 out rc got head
    git reset -q --hard "$base"
    bash -c "$cmd" || { echo "FAIL $name: the change failed"; fails=$((fails + 1)); return; }
    git add -A && git commit -q -m "test: $name"
    head=$(git rev-parse HEAD)
    rm -rf "$VL_FULLTEST_PASSED"
    case "$passed" in
        base) printf '%s\tfast\tT\n' "$base" > "$VL_FULLTEST_PASSED" ;;
        head) printf '%s\tslow\tT\n%s\tfast\tT\n' "$base" "$head" > "$VL_FULLTEST_PASSED" ;;
        bad) printf 'not a commit\n' > "$VL_FULLTEST_PASSED" ;;
        dir) mkdir -p "$VL_FULLTEST_PASSED" ;;
        other) printf '%s\tfast\tT\n' "1234567890abcdef1234567890abcdef12345678" > "$VL_FULLTEST_PASSED" ;;
    esac
    rm -f "$T/pf/$head.txt"
    [ -z "$line" ] || printf 'preflight of a test\n%s\n' "${line//H/$head}" > "$T/pf/$head.txt"
    out=$(eval "bash '$ROOT/lab/tools/preflight-gate.sh' '$T/r' '$tool' $args" 2>&1); rc=$?
    got=refused; [ "$rc" = 0 ] && got=through
    if [ "$got" = "$want" ]; then echo "ok   $name: $got ($(grep -m1 . <<<"$out" | sed 's/^preflight gate: //' | cut -c1-150))"; else
        echo "FAIL $name: $got (want $want), rc $rc"; sed 's/^/     /' <<<"$out" | tail -n 3; fails=$((fails + 1)); fi
}
rmline() {   # the first line of FILE that is neither a comment nor empty, taken out
    python3 -I -c 'import sys
p = sys.argv[1]; ls = open(p).read().split("\n")
i = next(i for i, l in enumerate(ls) if l.strip() and not l.startswith("#"))
open(p, "w").write("\n".join(ls[:i] + ls[i + 1:]))' "$1"
}
export -f rmline
C="preflight ok H (content)"
xcase "publication: no commit with a passing full test (tool track)" refused publication "$C" "" "" "printf 'x\n' >> README.md"
xcase "publication: a text change since a passing full test (content track)" through publication "$C" base "" "printf 'x\n' >> README.md"
xcase "publication: a record changed since a passing full test (content track)" through publication "$C" base "" \
    "printf ' ' >> $(git ls-files records/crc | grep -m1 '\.json$')"
xcase "publication: a site generator changed (site/*.py, tool track)" refused publication "$C" base "" "printf '\n# x\n' >> site/build.py"
xcase "publication: a tool changed (lab/tools/, tool track)" refused publication "$C" base "" "printf '\n# x\n' >> lab/tools/track.py"
xcase "publication: a tool changed, its own full test passed (content track)" through publication "$C" head "" "printf '\n# x\n' >> lab/tools/track.py"
xcase "publication: a word added to the embargo list (content track)" through publication "$C" base "" "printf 'vlgatetestword\n' >> site/embargo.txt"
xcase "publication: passed.tsv with a line that is not a commit (fails closed)" refused publication "$C" bad "" "printf 'x\n' >> README.md"
xcase "publication: passed.tsv unreadable (fails closed)" refused publication "$C" dir "" "printf 'x\n' >> README.md"
xcase "publication: passed.tsv names a commit this clone lacks (tool track)" refused publication "$C" other "" "printf 'x\n' >> README.md"
xcase "publication: the tool list gone (fails closed)" refused publication "$C" base "" "git rm -q lab/tools/tool-paths.txt"
xcase "publication: a text-only pre-flight (content track)" through publication "preflight ok H (text only)" base "" "printf 'x\n' >> README.md"
xcase "publication: no pre-flight" refused publication "" base "" "printf 'x\n' >> README.md"
xcase "publication: a pre-flight without the quick test" refused publication "preflight ok H (quick test left out)" base "" "printf 'x\n' >> README.md"
# the rule lists' guard (every tool)
for f in site/embargo.txt site/session-names.txt site/held-names.txt site/embargo-paths.txt site/internal-paths.txt; do
    xcase "lists: a line taken off $f" refused publication "$C" base "" "rmline $f"
done
xcase "lists: a line added to site/embargo-paths.txt (no review needed)" through publication "$C" base "" "printf 'vlgate/test/\n' >> site/embargo-paths.txt"
xcase "lists: a row added to lab/held/output-lock-allow.tsv" refused publication "$C" base "" \
    "mkdir -p lab/held && printf 'tree/x\tvlgatetestword\ta test\n' >> lab/held/output-lock-allow.tsv"
xcase "lists: a line taken off site/embargo.txt, --lists-reviewed" through publication "$C" base "--lists-reviewed 'a test'" "rmline site/embargo.txt"
if grep -q "lists reviewed (1 lines): a test" "$VL_PREFLIGHT_OVERRIDES" 2>/dev/null; then echo "ok   lists: --lists-reviewed is logged"; else
    echo "FAIL lists: --lists-reviewed is not logged in $VL_PREFLIGHT_OVERRIDES"; fails=$((fails + 1)); fi
LISTS_REVIEWED="a test" xcase "lists: a line taken off site/held-names.txt, LISTS_REVIEWED" through publication "$C" base "" "rmline site/held-names.txt"
xcase "lists: a line taken off site/embargo.txt, a board job" refused test-tool "preflight ok H (slow)" base "" "rmline site/embargo.txt"
xcase "lists: a line taken off site/embargo.txt, a board job without a pre-flight (--no-preflight)" refused test-tool "" base "--no-preflight 'a test'" "rmline site/embargo.txt"

# rcase NAME WANT CMD: on $base, CMD committed; track.py records must print WANT ("" for none)
rcase() {
    local name=$1 want=$2 cmd=$3 got
    git reset -q --hard "$base"
    bash -c "$cmd" || { echo "FAIL records: $name: the change failed"; fails=$((fails + 1)); return; }
    git add -A && git commit -q -m "test: $name"
    got=$(python3 -I "$ROOT/lab/tools/track.py" records --main "$base" 2>&1 | tr '\n' ' ' | sed 's/ *$//')
    if [ "$got" = "$want" ]; then echo "ok   records: $name: ${got:-none}"; else
        echo "FAIL records: $name: '$got' (want '${want:-none}')"; fails=$((fails + 1)); fi
}
rc1=$(git ls-files records/crc | grep -m1 '\.json$'); rn1=${rc1#records/}; rh1=records/crc/held/${rn1#crc/}
rs1=$(git ls-files records/stress | grep -m1 '\.json$')
rcase "a record removed (no rebuild)" "" "git rm -q $rc1"
rcase "a record moved unchanged to a held path (unit.py hold; no rebuild)" "" "mkdir -p $(dirname "$rh1") && git mv $rc1 $rh1"
rcase "a record changed" "$rn1" "printf ' ' >> $rc1"
rcase "a record new" "crc/test/vlgate-new.json" "mkdir -p records/crc/test && cp $rc1 records/crc/test/vlgate-new.json"
rcase "a record moved and changed (a rebuild)" "${rh1#records/}" "mkdir -p $(dirname "$rh1") && git mv $rc1 $rh1 && printf '%s\n' '{\"x\": 1}' > $rh1"
rcase "a ring-buffer record changed (named by its file)" "$(basename "$rs1")" "printf ' ' >> $rs1"
rcase "a ledger file changed (not a record)" "" "printf ' ' >> $(git ls-files records/ledger | grep -m1 '\.json$')"
echo "$fails cases not as expected"
[ "$fails" = 0 ]
