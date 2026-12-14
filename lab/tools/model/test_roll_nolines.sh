#!/bin/bash
# Test of roll.sh's end (the reviewer, 2026-12-14): a passed check whose ledger.py writes no line (every record stays at
# its earlier tag or has no image checksum) is a passed roll with the merge alone and no ledger commit; one that writes
# lines gets its ledger commit. roll.sh runs as it is, beside a stand-in check-lib.sh (passes) and ledger.py (writes
# LINES lines), on a small repository with a tag to merge. No build.
set -u
H=$(cd "$(dirname "$0")" && pwd)
W=$(mktemp -d "${TMPDIR:-/tmp}/troll.XXXXXX") || exit 2; trap 'rm -rf "${W:?}"' EXIT
fail=0; ok() { echo "ok   $1"; }; bad() { echo "FAIL $1"; fail=1; }
G="-c user.name=t -c user.email=t@t -c core.hooksPath=/dev/null"
mkdir -p $W/bin && cp $H/roll.sh $W/bin/
printf '#!/bin/bash\nmkdir -p "$WORK"; : > "$WORK/results.tsv"; exit 0\n' > $W/bin/check-lib.sh
printf 'import sys, os\nwt = sys.argv[1]\nn = int(os.environ.get("LINES", "0"))\nos.makedirs(wt + "/libs/x/k/u", exist_ok=True)\nif n:\n    open(wt + "/libs/x/k/u/ledger.tsv", "a").write("r\\tMATCH\\n" * n)\nprint(f"ledger: {n} lines")\n' > $W/bin/ledger.py
git init -q -b main $W/repo && cd $W/repo && mkdir -p libs/x/k/u && echo u > libs/x/k/u/unit.tsv && echo t > tool.txt \
  && git $G add -A && git $G commit -qm base && git $G checkout -q -b lib/x && echo r > libs/x/k/u/rec.json \
  && git $G add -A && git $G commit -qm 'a record' && git $G checkout -q main && echo t2 > tool.txt \
  && git $G commit -qam tools && git $G tag tools-v9 && git $G checkout -q lib/x || exit 2
for n in 0 2; do
    before=$(git rev-parse HEAD)
    out=$(GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@t GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@t LINES=$n WORK=$W/work$n bash $W/bin/roll.sh $W/repo $W/repo tools-v9 2>&1); rc=$?
    subj=$(git log -1 --format=%s); count=$(git rev-list --first-parent --count $before..HEAD)
    if [ $n = 0 ]; then
        [ $rc = 0 ] && grep -q "no new ledger lines" <<<"$out" && [ "$subj" = "lib/x: tools-v9 merged in" ] && [ $count = 1 ] \
            && ok "no new line: the roll passes, the merge alone, no ledger commit" || bad "no new line: rc $rc, '$out', '$subj', $count commits"
        git reset -q --hard $before
    else
        [ $rc = 0 ] && grep -q "rebuilds identical at" <<<"$out" && [ $count = 2 ] && grep -q "ledger" <<<"$subj" \
            && ok "lines: the merge and the ledger commit" || bad "lines: rc $rc, '$out', '$subj', $count commits"
    fi
done
exit $fail
