#!/bin/bash
# Test of roll.sh's end and release.sh's last passed check (the reviewer, 2026-12-14 and 2026-12-15): a passed check whose
# ledger.py writes lines gets its ledger commit; one that writes no line (every record stays at its earlier tag or has
# no image checksum) gets an empty commit of its own over the merge, "the check passed at" the merge, written only after
# the passed check. release.sh's ledgercommit/releasable (taken from release.sh as they are) release a branch at that
# commit (its tip); after a failed check (roll.sh undoes the merge) and after a bare merge (a roll killed before its
# check's end) they release it at its earlier ledger commit, never at the merge. roll.sh runs as it is, beside a stand-in
# check-lib.sh (passes, or fails with FAIL=1) and ledger.py (writes LINES lines), on a small repository with tags to
# merge. No build.
set -u
H=$(cd "$(dirname "$0")" && pwd)
W=$(mktemp -d "${TMPDIR:-/tmp}/troll.XXXXXX") || exit 2; trap 'rm -rf "${W:?}"' EXIT
fail=0; ok() { echo "ok   $1"; }; bad() { echo "FAIL $1"; fail=1; }
G="-c user.name=t -c user.email=t@t -c core.hooksPath=/dev/null"
export GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@t GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@t
mkdir -p $W/bin && cp $H/roll.sh $W/bin/
printf '#!/bin/bash\nmkdir -p "$WORK"; : > "$WORK/results.tsv"; [ -z "${FAIL:-}" ]\n' > $W/bin/check-lib.sh
printf 'import sys, os\nwt = sys.argv[1]\nn = int(os.environ.get("LINES", "0"))\nos.makedirs(wt + "/libs/x/k/u", exist_ok=True)\nif n:\n    open(wt + "/libs/x/k/u/ledger.tsv", "a").write("r\\tMATCH\\n" * n)\nprint(f"ledger: {n} lines")\n' > $W/bin/ledger.py
git init -q -b main $W/repo && cd $W/repo && mkdir -p libs/x/k/u && echo u > libs/x/k/u/unit.tsv && echo t > tool.txt \
  && git $G add -A && git $G commit -qm base && git $G checkout -q -b lib/x && echo r > libs/x/k/u/rec.json \
  && git $G add -A && git $G commit -qm 'a record' && git $G checkout -q main && echo t2 > tool.txt \
  && git $G commit -qam tools && git $G tag tools-v9 && echo t3 > tool.txt && git $G commit -qam 'tools again' \
  && git $G tag tools-v10 && git $G checkout -q lib/x || exit 2
# release.sh's two functions, as they are there
g() { git -C "$W/repo" "$@"; }
eval "$(awk '/^ledgercommit\(\) /{p=1} p{print} p && /^    g rev-parse "refs\/heads\/\$1"; }$/{exit}' "$H/release.sh")"
declare -F ledgercommit >/dev/null && declare -F releasable >/dev/null || { echo "FAIL release.sh's ledgercommit/releasable not found"; exit 1; }
roll() { LINES=$1 WORK=$W/work$2 bash $W/bin/roll.sh $W/repo $W/repo $3 2>&1; }
# 1 lines: the merge and the ledger commit
before=$(git rev-parse HEAD); out=$(roll 2 a tools-v9); rc=$?
subj=$(git log -1 --format=%s); count=$(git rev-list --first-parent --count $before..HEAD); led=$(git rev-parse HEAD)
[ $rc = 0 ] && grep -q "rebuilds identical at" <<<"$out" && [ $count = 2 ] && [ "$subj" = "lib/x: ledger: each record rebuilds identical at $(git rev-parse --short=12 HEAD^) (tools-v9)" ] \
    && ok "lines: the merge and the ledger commit" || bad "lines: rc $rc, '$out', '$subj', $count commits"
[ "$(releasable lib/x)" = "$led" ] && ok "releasable: the ledger commit" || bad "releasable after lines: '$(releasable lib/x)'"
# (tools-v1.21.26) the merge and the ledger commit are the project's, though git's identity here is another (t <t@t>)
[ "$(git log -2 --format='%an <%ae> %cn <%ce>' | sort -u)" = "verified-libs <contact@verified-libs.org> verified-libs <contact@verified-libs.org>" ] \
    && ok "the roll's merge and ledger commit: the project's identity" || bad "the roll's commits: $(git log -2 --format='%an <%ae>' | sort -u | paste -sd,)"
# 2 no new line: the merge and the empty commit of the passed check; released at it
before=$(git rev-parse HEAD); out=$(roll 0 b tools-v10); rc=$?
subj=$(git log -1 --format=%s); count=$(git rev-list --first-parent --count $before..HEAD); m=$(git rev-parse HEAD^)
[ $rc = 0 ] && grep -q "no new ledger lines" <<<"$out" && [ $count = 2 ] && [ "$(git log -1 --format=%s HEAD^)" = "lib/x: tools-v10 merged in" ] \
    && [ "$subj" = "lib/x: ledger: no new line; the check passed at ${m:0:12} (tools-v10): every record stays at its earlier tag or has no image checksum" ] \
    && [ -z "$(git diff --name-only HEAD^ HEAD)" ] && ! grep -q "rebuilds identical" <<<"$subj" \
    && ok "no new line: the merge and an empty commit 'the check passed at' it, no claim of identical rebuilds" || bad "no new line: rc $rc, '$out', '$subj', $count commits"
[ "$(releasable lib/x)" = "$(git rev-parse HEAD)" ] && ok "releasable: a merge-alone roll, at its tip (the commit of the passed check)" \
    || bad "releasable after a merge-alone roll: '$(releasable lib/x)', tip $(git rev-parse HEAD)"
git reset -q --hard $before
# 3 a failed check: roll.sh undoes the merge; released at the earlier ledger commit
out=$(FAIL=1 roll 0 c tools-v10); rc=$?
[ $rc = 1 ] && [ "$(git rev-parse HEAD)" = "$before" ] && [ "$(releasable lib/x)" = "$led" ] \
    && ok "a failed check: the merge undone, released at the earlier ledger commit" || bad "failed check: rc $rc, '$out', head $(git rev-parse HEAD), releasable '$(releasable lib/x)'"
# 4 a bare merge (a roll killed before its check's end): not taken; released at the earlier ledger commit
git $G merge -q --no-edit -m "lib/x: tools-v10 merged in" tools-v10 || exit 2
[ "$(releasable lib/x)" = "$led" ] && [ "$(releasable lib/x)" != "$(git rev-parse HEAD)" ] \
    && ok "a bare merge: not taken, released at the earlier ledger commit" || bad "bare merge: releasable '$(releasable lib/x)'"
exit $fail
