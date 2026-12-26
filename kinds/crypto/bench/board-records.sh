#!/bin/bash
# board-records.sh W LABBOARD FWBOARD OUT: the cryptographic-primitives kind's records of one board's real runs (update.sh's records
# stage; the calling form of kinds/update.tsv.example): bench/cryptorecords.py in MT (default W/m-LABBOARD) over
# W/boards/LABBOARD/crypto-*-real into OUT/records/crypto/FWBOARD/. As kinds/crc/bench/board-records.sh. Log in OUT.
# Exit 0, or 2 when the tool failed.
set -u
[ $# = 4 ] || { sed -n '2,5p' "$0" >&2; exit 2; }
W=$1 LB=$2 FB=$3 OUT=$4
MT=${MT:-$W/m-$LB} O=$W/boards/$LB
mkdir -p "$OUT/records/crypto" || exit 2
(cd "$MT/kinds/crypto/bench" && python3 -I cryptorecords.py --out "$OUT/records/crypto" "$O"/crypto-*-real) > "$OUT/crypto-$LB.log" 2>&1; rc=$?
echo "$LB crypto: $(tail -n 1 "$OUT/crypto-$LB.log")"
[ $rc = 0 ] || exit 2
