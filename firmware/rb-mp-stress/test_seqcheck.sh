#!/bin/bash
# Test of seqcheck.h on the host (test_seqcheck.c: the reviewer's cases of 2026-12-09); exit 0 when every case holds.
set -u
H=$(cd "$(dirname "$0")" && pwd)
W=$(mktemp -d "${TMPDIR:-/tmp}/seq.XXXXXX") || exit 2; trap 'rm -rf "${W:?}"' EXIT
cc -O2 -Wall -Wextra -Werror -o "$W/t" "$H/test_seqcheck.c" || { echo "test_seqcheck: no host build"; exit 2; }
"$W/t"
