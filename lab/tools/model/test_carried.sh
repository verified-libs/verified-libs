#!/bin/bash
# test_carried.sh: carried.py on a made-up repository (no build): a proof carried over a change of a host-side file
# with its reviewed row holds; over a change of a build input (a Makefile) it does not; a test's change is exempt; no
# carried file passes; a FROM without a proof of the series does not. Usage: bash test_carried.sh   exit 0: as expected
set -uo pipefail
H=$(cd "$(dirname "$0")" && pwd)
T=$(mktemp -d "${TMPDIR:-/tmp}/vl-carried.XXXXXX"); trap 'rm -rf "${T:?}"' EXIT
fails=0
check() { if [ "$2" = "$3" ]; then echo "ok   $1"; else echo "FAIL $1 (exit $3, want $2)"; fails=$((fails + 1)); fi; }
g() { git -C "$T/r" -c user.name=t -c user.email=t@t "$@" >/dev/null; }
mkdir -p "$T/r/firmware/x" "$T/r/lab/tools/model/proofs"; git init -q "$T/r"
printf 'all:\n' > "$T/r/firmware/x/Makefile"; printf 'x\n' > "$T/r/firmware/x/decode.py"
printf 'records/s/b/r.json\tMATCH\tr: MATCH\t-\n' > "$T/r/lab/tools/model/proofs/v1.tsv"
g add -A; g commit -qm one; g tag v1
printf 's\tfirmware/x/\n' > "$T/in.tsv"
printf '# c\ns\tv1\tno build input changed\n' > "$T/c.tsv"
printf 'firmware/x/decode.py\tnames\tno number\tthe reviewer\n' > "$T/h.tsv"
run() { python3 -I "$H/carried.py" "$T/r" v2 HEAD "$1" "$T/h.tsv" "$T/in.tsv" > /dev/null 2>&1; echo $?; }
printf 'y\n' > "$T/r/firmware/x/decode.py"; printf 't\n' > "$T/r/firmware/x/test_x.py"; g add -A; g commit -qm two
check "a reviewed host-side change and a test: carried" 0 "$(run "$T/c.tsv")"
check "no carried file: nothing to check" 0 "$(run "$T/none.tsv")"
printf 'all: x\n' > "$T/r/firmware/x/Makefile"; g add -A; g commit -qm three
check "a build input changed (Makefile): not carried" 1 "$(run "$T/c.tsv")"
printf 's\tv9\tno build input changed\n' > "$T/c9.tsv"
check "a FROM that is not a tag: not carried" 1 "$(run "$T/c9.tsv")"
printf 'q\tv1\tno build input changed\n' > "$T/cq.tsv"; printf 'q\tfirmware/x/\n' >> "$T/in.tsv"
check "a FROM without a proof of the series: not carried" 1 "$(run "$T/cq.tsv")"
echo "$fails cases not as expected"
[ $fails = 0 ]
