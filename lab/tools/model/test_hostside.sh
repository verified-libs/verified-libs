#!/bin/bash
# test_hostside.sh: hostside.py on a made-up repository: nothing changed passes; a changed host-side file (whole, or
# its tools part PATH.tools) without a reviewed row fails, with one passes; a stale row fails; a change of a file not
# on the list is not counted; --trees finds a changed file between two trees.
H=$(cd "$(dirname "$0")" && pwd); T=$(mktemp -d "${TMPDIR:-/tmp}/hostside-test.XXXXXX"); trap 'rm -rf "${T:?}"' EXIT
g() { git -C "$T/r" -c user.name=t -c user.email=t@t "$@"; }
mkdir -p "$T/r/k" && git init -q "$T/r"
printf 'k/run.py\tx\nk/dec.py\tx\n' > "$T/list"
echo a > "$T/r/k/run.py"; printf '000010\tA\n' > "$T/r/k/dec.py.tools"; echo i > "$T/r/k/img.c"
g add -A && g commit -qm one && g tag v1
ok=0; n=0
c() { n=$((n+1)); local want=$1 rows=$2; shift 2; printf '%b' "$rows" > "$T/rev"
  out=$(python3 -I "$H/hostside.py" "$T/list" "$T/rev" "$@"); rc=$?
  if [ $rc = "$want" ]; then ok=$((ok+1)); else echo "case $n: rc $rc"; echo "$out"; fi; }
c 0 '' --git "$T/r" v1 HEAD                                         # nothing changed
echo i2 > "$T/r/k/img.c"; g commit -qam img
c 0 '' --git "$T/r" v1 HEAD                                         # a file not on the list
echo b > "$T/r/k/run.py"; g commit -qam run
c 1 '' --git "$T/r" v1 HEAD                                         # changed, no row
c 0 'k/run.py\tb\tno number\treviewer\n' --git "$T/r" v1 HEAD       # with a row
printf '000010\tB\n' > "$T/r/k/dec.py.tools"; g commit -qam dec
c 1 'k/run.py\tb\tno number\treviewer\n' --git "$T/r" v1 HEAD       # the tools part changed, no row
c 1 'k/run.py\tb\tno number\treviewer\nk/x.py\tb\tc\td\n' --git "$T/r" v1 HEAD   # and a stale row
mkdir -p "$T/a/k" "$T/b/k"; echo 1 > "$T/a/k/run.py"; echo 2 > "$T/b/k/run.py"
c 1 '' --trees "$T/a" "$T/b"                                        # --trees: changed, no row
echo "test_hostside: $ok of $n"; [ $ok = $n ]
