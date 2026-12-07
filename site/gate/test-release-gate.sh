#!/bin/bash
# The release gate's own checks of RELEASE, the ledgers and the parents, on a small repository made here: a release
# that passes, and one broken case each. Usage: site/gate/test-release-gate.sh   (exit 1 if a case is not as expected)
set -u
G=$(realpath "$(dirname "$0")/release-gate.sh"); W=$(mktemp -d "${TMPDIR:-/tmp}/vl-gate-test.XXXXXX"); trap 'rm -rf "$W"' EXIT
LAB=$W/lab; mkdir -p "$LAB"
R=$W/repo; git init -q "$R"; cd "$R"; git config user.name t; git config user.email t@invalid
c() { git commit -q --allow-empty -m "$1"; git rev-parse HEAD; }
git checkout -q -b tools; T=$(c tools); git tag tools-v1.0
git checkout -q --orphan lib/a; git rm -rq . 2>/dev/null; A=$(c "lib a")
git checkout -q --orphan lib/h; H=$(c "held lib h")
git checkout -q --orphan archive/v1; V=$(c "archive v1")
tree() {   # tree DIR: a release tree with RELEASE and lib a's ledger; $1 extra: none|nomatch|tag|noledger
    rm -rf "$W/t"; mkdir -p "$W/t/tree/records/ledger/libs"; local d=$W/t/tree
    printf 'tools tools-v1.0 %s\nlib a %s tools-v1.0\narchive v1 %s\n' "$T" "$A" "$V" > "$d/RELEASE"
    local m=MATCH tg=tools-v1.0; [ "$1" = nomatch ] && m=DIFFERS; [ "$1" = tag ] && tg=tools-v0.9
    [ "$1" = noledger ] || printf '# head\nbench-v2/x/a.json\tabc\tc1\tc2\t%s\t%s\tsame\t1\t2026-12-07\n' "$tg" "$m" > "$d/records/ledger/libs/a.tsv"
    echo "$d"
}
EMPTY=$(git mktree </dev/null)
REL=$(git commit-tree "$EMPTY" -p "$T" -p "$A" -p "$V" -m release)
BAD=$(git commit-tree "$EMPTY" -p "$T" -p "$A" -p "$H" -m "release with a held parent")
echo lib/h > "$W/held.txt"
fails=0
case_() {   # case_ LABEL WANT(0|1) TREEKIND COMMIT STEPS
    local d=$(tree "$3"); rm -rf "$W/out"
    bash "$G" "$d" "$W/out" --lab "$LAB" --repo "$R" --commit "$4" --held-branches "$W/held.txt" --only "$5" > "$W/log" 2>&1
    local rc=$?; [ $rc -gt 1 ] && rc=2
    if [ "$rc" = "$2" ]; then echo "ok   $1"; else echo "FAIL $1 (rc $rc, wanted $2)"; sed 's/^/     /' "$W/log"; fails=$((fails + 1)); fi
}
case_ "a release that passes" 0 none "$REL" release-file,ledgers,parents
case_ "a ledger line not MATCH" 1 nomatch "$REL" ledgers
case_ "a ledger at another tools tag" 1 tag "$REL" ledgers
case_ "a library without a ledger" 1 noledger "$REL" ledgers
case_ "a held branch among the parents" 1 none "$BAD" parents
echo "$fails case(s) not as expected"; [ $fails = 0 ]
