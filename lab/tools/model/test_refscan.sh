#!/bin/bash
# test_refscan.sh: refscan.py on a small made-up tools tree: a read of a lab file is found (bare unique name and
# dir/name), a comment, a docstring and a name a released path also ends in are not, an allowed pair passes, an unused
# allow line fails.
H=$(cd "$(dirname "$0")" && pwd); T=$(mktemp -d "${TMPDIR:-/tmp}/refscan-test.XXXXXX"); trap 'rm -rf "${T:?}"' EXIT
mkdir -p $T/t/a $T/t/k
printf 'import os\nopen(os.path.join(HERE, "../lab/boards.conf"))\n# lab/plans/p.md in a comment\n' > $T/t/a/run.py
printf 'def f():\n    """reads lab/queue.py: prose"""\n    x = """\n    lab/queue.py\n    """\n' > $T/t/a/doc.py
printf 'BQ="python3 -I $L/lab/queue.py"\nbash ../pools/fetch.sh\n' > $T/t/k/go.sh
printf 'a/run.py\na/doc.py\nk/go.sh\nk/pools/fetch.sh\n' > $T/rel
printf 'lab/boards.conf\nlab/queue.py\nlab/plans/p.md\npilot/pools/fetch.sh\n' > $T/unrel
: > $T/allow0; printf 'k/go.sh\tlab/queue.py\tlab-run\n' > $T/allow1; printf 'k/go.sh\tlab/queue.py\tlab-run\nk/go.sh\tlab/x.py\tgone\n' > $T/allow2
ok=0; n=0
check() { n=$((n+1)); out=$(python3 -I "$H/refscan.py" $T/t $T/rel $T/unrel "$1"); rc=$?
  if [ $rc = "$2" ] && [ "$(echo "$out" | grep -c '^refscan: .*:')" = "$3" ]; then ok=$((ok+1)); else echo "case $n: rc $rc"; echo "$out"; fi; }
check $T/allow0 1 2     # run.py's lab/boards.conf and go.sh's lab/queue.py; not the comment, docstrings, ../pools/fetch.sh
check $T/allow1 1 1     # the queue allowed: boards.conf left
check $T/allow2 1 2     # plus the unused allow line
echo "test_refscan: $ok of $n"; [ $ok = $n ]
