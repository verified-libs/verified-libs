#!/bin/bash
# board-records.sh W LABBOARD FWBOARD OUT: the protobuf kind's records of one board's real runs (update.sh's records
# stage; the calling form of kinds/update.tsv.example, tools-v1.21.21): bench/pbrecords.py in MT (default W/m-LABBOARD:
# the measuring commit with the kind's images built) over W/boards/LABBOARD/pb-*-real, with the board's sizes
# (build/p1/FWBOARD/sizes-p1.json) and the expected sets, into OUT/records/protobuf/FWBOARD/ (a held configuration's
# record in OUT/records/protobuf/held/FWBOARD/, as pbrecords.py writes it). Unproven on boards until the first real
# protobuf update (RUNBOOK 4.1). Log in OUT. Exit 0, or 2 when the tool failed or found a problem.
set -u
[ $# = 4 ] || { sed -n '2,7p' "$0" >&2; exit 2; }
W=$1 LB=$2 FB=$3 OUT=$4
MT=${MT:-$W/m-$LB} O=$W/boards/$LB
mkdir -p "$OUT/records/protobuf" || exit 2
(cd "$MT/kinds/protobuf" && python3 -I bench/pbrecords.py --sizes "build/p1/$FB/sizes-p1.json" --expected bench/expected-sets.json \
    --out "$OUT/records/protobuf" "$O"/pb-*-real) > "$OUT/pb-$LB.log" 2>&1; rc=$?
echo "$LB protobuf: $(tail -n 1 "$OUT/pb-$LB.log")"
[ $rc = 0 ] && grep -qE ' 0 runs with a problem' "$OUT/pb-$LB.log" || exit 2
