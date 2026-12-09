#!/bin/bash
# test_write_configs.sh TREE [ARG...]: write_configs.py run twice on a release tree (ARG: its --contract/--genmc inputs)
# gives the same bytes, and writes at least one configuration. Usage from a tools checkout; exit 0: as expected.
set -uo pipefail
H=$(cd "$(dirname "$0")" && pwd); [ $# -ge 1 ] || { sed -n '2,3p' "$0" >&2; exit 2; }
T=$(mktemp -d "${TMPDIR:-/tmp}/vl-configs.XXXXXX"); trap 'rm -rf "${T:?}"' EXIT
tree=$1; shift
python3 -I "$H/write_configs.py" "$tree" "$T/a" "$@" > "$T/a.txt" || { echo "FAIL first run"; exit 1; }
python3 -I "$H/write_configs.py" "$tree" "$T/b" "$@" > "$T/b.txt" || { echo "FAIL second run"; exit 1; }
n=$(find "$T/a" -name use.json -path '*/configs/*' | wc -l)
if diff -r "$T/a" "$T/b" > /dev/null && cmp -s "$T/a.txt" "$T/b.txt" && [ "$n" -gt 0 ]; then
    echo "test_write_configs: the same bytes twice, $n use files, $(find "$T/a" -path '*/results/*' | wc -l) results"
else
    echo "FAIL: two runs differ, or no configuration written ($n)"; exit 1
fi
