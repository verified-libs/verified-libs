#!/bin/bash
# The release gate's own checks of RELEASE, the ledgers and the parents, on a small repository made here: a release
# that passes, and one broken case each. Usage: site/gate/test-release-gate.sh   (exit 1 if a case is not as expected)
set -u
G=$(realpath "$(dirname "$0")/release-gate.sh"); W=$(mktemp -d "${TMPDIR:-/tmp}/vl-gate-test.XXXXXX"); trap 'rm -rf "$W"' EXIT
LAB=$W/lab; mkdir -p "$LAB"
R=$W/repo; git init -q "$R"; cd "$R"; git config user.name t; git config user.email t@invalid
c() { git commit -q --allow-empty -m "$1"; git rev-parse HEAD; }
git checkout -q -b tools; T=$(c tools); git tag tools-v1.0
git checkout -q --orphan site; git rm -rq . 2>/dev/null; S=$(c site)
git checkout -q --orphan lib/a; git rm -rq . 2>/dev/null; A=$(c "lib a")
git checkout -q --orphan lib/h; H=$(c "held lib h")
git checkout -q --orphan archive/v1; V=$(c "archive v1")
tree() {   # tree DIR: a release tree with RELEASE and lib a's ledger; $1 extra: none|nomatch|tag|noledger
    rm -rf "$W/t"; mkdir -p "$W/t/tree/records/ledger/libs/a/rb" "$W/t/tree/libs/a/rb/a" "$W/t/tree/libs/a/rb/b"
    local d=$W/t/tree
    # the gate runs its steps' scripts from the tree, as a release tree carries them (the ledgers step's own script)
    mkdir -p "$d/site/gate"; cp "$(dirname "$G")/ledgers.py" "$d/site/gate/"
    printf 'tools tools-v1.0 %s\nsite %s\nlib a %s tools-v1.0\narchive v1 %s\n' "$T" "$S" "$A" "$V" > "$d/RELEASE"
    [ "$1" = libslash ] && sed -i 's/^lib a /lib lib\/a /' "$d/RELEASE"
    [ "$1" = nosite ] && sed -i '/^site /d' "$d/RELEASE"
    printf 'rb/a\trb\thttps://example.invalid/a\ta (C)\tshown\n' > "$d/libs/a/rb/a/unit.tsv"
    printf 'rb/b\trb\thttps://example.invalid/a\tb (C)\tshown\n' > "$d/libs/a/rb/b/unit.tsv"
    local m=MATCH tg=tools-v1.0; [ "$1" = nomatch ] && m=DIFFERS; [ "$1" = tag ] && tg=tools-v0.9
    printf '# head\nbench-v2/x/a.json\tabc\tc1\tc2\t%s\t%s\tsame\t1\t2026-12-07\n' "$tg" "$m" > "$d/records/ledger/libs/a/rb/a.tsv"
    [ "$1" = noledger ] || printf '# head\nbench-v2/x/b.json\tabc\tc1\tc2\ttools-v1.0\tMATCH\tsame\t1\t2026-12-07\n' > "$d/records/ledger/libs/a/rb/b.tsv"
    echo "$d"
}
EMPTY=$(git mktree </dev/null)
REL=$(git commit-tree "$EMPTY" -p "$T" -p "$S" -p "$A" -p "$V" -m release)
BAD=$(git commit-tree "$EMPTY" -p "$T" -p "$S" -p "$A" -p "$H" -m "release with a held parent")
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
case_ "a unit without a ledger" 1 noledger "$REL" ledgers
case_ "a lib line with the branch name (lib/a)" 1 libslash "$REL" release-file
case_ "a RELEASE without its site line" 1 nosite "$REL" release-file
case_ "a held branch among the parents" 1 none "$BAD" parents
echo "$fails case(s) not as expected"; [ $fails = 0 ]
