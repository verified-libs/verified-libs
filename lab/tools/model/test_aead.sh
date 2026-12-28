#!/bin/bash
# test_aead.sh: the authenticated-encryption test of the cryptographic-primitives kind shown able to fail, at every tools
# tag (the reviewer, 2026-12-22): on the tools' files joined, inside the toolchain image, without a library: the expected
# answers made (bench/gen-aead.py), then bench/test_aead_control.py (the host test on a control adapter without a fault
# and with each of its faults) and bench/test_main_aead.py (the boards' program on the host with the same control). Exit
# 0: both as expected.
set -uo pipefail
H=$(cd "$(dirname "$0")" && pwd); T=$(mktemp -d "${TMPDIR:-/tmp}/vl-aead.XXXXXX"); trap 'rm -rf "${T:?}"' EXIT
IMG=$(sed -n 's/^IMG=//p' "$H/../../../kinds/crypto/bench/hostkat.sh"); [ -n "$IMG" ] || { echo "no toolchain image named in hostkat.sh"; exit 1; }
python3 -I "$H/join.py" "$T/tree" "$H/../../.." > "$T/join.log" 2>&1 || { tail -n 3 "$T/join.log"; exit 1; }
bash "$T/tree/kinds/crypto/fetch.sh" --vectors all > "$T/vectors.log" 2>&1 || { tail -n 3 "$T/vectors.log"; exit 1; }
timeout 1800 podman run --rm --network none -v "$T/tree":/work:Z -w /work/kinds/crypto "$IMG" \
    bash -c 'python3 -I bench/gen-aead.py build/gen > /dev/null && python3 -I bench/gen-aead.py --nist aes-gcm build/gen > /dev/null && python3 -I bench/gen-aead.py --nist aes-ccm build/gen > /dev/null && python3 -I bench/test_aead_control.py && python3 -I bench/test_main_aead.py'
rc=$?; echo "test_aead: exit $rc"; exit $rc
