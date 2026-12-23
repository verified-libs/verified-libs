#!/bin/bash
# tools-v1.21.35, the records commit's words (update.sh's place stage): the lines that make them, cut out of update.sh,
# run over a throwaway repository with one staged record file per case. Wanted: a ring buffer's subject as before; every
# other kind its own words; a library of two kinds the kinds that were laid.
#   tools-v1.21.35-records-words.sh [UPDATE.SH]     exit 0 when every case is as wanted
set -u
M=$(cd "$(dirname "$0")/.." && pwd); U=${1:-$M/update.sh}
D=$(mktemp -d "${TMPDIR:-/tmp}/words.XXXX") || exit 2
sed -n '/^    WHAT=$/,/|| die "records commit"$/p' "$U" > "$D/block.sh"
[ -s "$D/block.sh" ] || { echo "BAD  update.sh has no such lines"; exit 1; }
bad=0
t() {   # WANTED LIB KIND...: a new repository, a file staged per kind
    local want=$1 l=$2 k; shift 2
    rm -rf "${D:?}/wt"; git init -q "$D/wt"
    for k in "$@"; do mkdir -p "$D/wt/libs/$l/$k/u/configs/c/records"; echo x > "$D/wt/libs/$l/$k/u/configs/c/records/r.json"; done
    git -C "$D/wt" add -A libs
    ( die() { echo "die: $*"; exit 2; }; HERE=$M; WT=$D/wt; LIB=$l; P8=12345678; MC=abcdefabcdef
      PROJ=(-c user.name=t -c user.email=t@t -c core.hooksPath=/dev/null); . "$D/block.sh" )
    got=$(git -C "$D/wt" log -1 --format=%s 2>/dev/null)
    if [ "$got" = "$want" ]; then echo "ok   $got"; else echo "BAD  $got"; echo "     wanted: $want"; bad=1; fi
}
t "libs/a: records at 12345678 (bench v2, ISR and MP stress, size, wrap; measuring commit abcdefab)" a rb
t "libs/a: records at 12345678 (known answers, cycles, stack, size; measuring commit abcdefab)" a crypto
t "libs/a: records at 12345678 (cycles, size; measuring commit abcdefab)" a crc
t "libs/a: records at 12345678 (cycles, ISR stress, size; measuring commit abcdefab)" a pools
t "libs/a: records at 12345678 (cycles, ISR stress, size; measuring commit abcdefab)" a timers
t "libs/a: records at 12345678 (checks, cycles, stack, size; measuring commit abcdefab)" a protobuf
t "libs/a: records at 12345678 (cycles, size; bench v2, ISR and MP stress, size, wrap; measuring commit abcdefab)" a crc rb
rm -rf "${D:?}"
exit $bad
