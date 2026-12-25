#!/bin/bash
# board-records.sh W LABBOARD FWBOARD OUT: the CRC kind's records of one board's real runs (update.sh's records stage;
# the calling form of kinds/update.tsv.example, tools-v1.21.21): bench/crcrecords.py in MT (default W/m-LABBOARD) over
# W/boards/LABBOARD/crc-*-real into OUT/records/crc/FWBOARD/. As CRaC's records.sh did by hand (2026-12-18). The CRC
# kind's shared sizes records (bench/crcsizes.sh: the four cores, not a board's) are made once per update, not here.
# Log in OUT. Exit 0, or 2 when the tool failed.
set -u
[ $# = 4 ] || { sed -n '2,6p' "$0" >&2; exit 2; }
W=$1 LB=$2 FB=$3 OUT=$4
MT=${MT:-$W/m-$LB} O=$W/boards/$LB
mkdir -p "$OUT/records/crc" || exit 2
(cd "$MT/kinds/crc/bench" && python3 -I crcrecords.py --out "$OUT/records/crc" "$O"/crc-*-real) > "$OUT/crc-$LB.log" 2>&1; rc=$?
echo "$LB crc: $(tail -n 1 "$OUT/crc-$LB.log")"
[ $rc = 0 ] || exit 2
