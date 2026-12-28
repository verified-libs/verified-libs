#!/bin/bash
# Test of verify/contract/rust_shared.py (tools-v1.19.2, the reviewer's rule of 2026-12-15): two small archives laid out
# as two libraries' Rust crates (members vl_rust_<crate>-*.o, core-*.o, a dependency's, compiler-rt's hash-named one).
#   1 shared toolchain and dependency symbols and common/'s named ones (rust_begin_unwind, the critical-section pair)
#     defined in both: exit 0, all of them in the list, the split printed, own 0;
#   2 a symbol that both crates' OWN members define: exit 1, its name printed, no list written.
# Host gcc/ar/nm only; no build of a library.
set -u
H=$(cd "$(dirname "$0")/../../.." && pwd); P=$H/verify/contract/rust_shared.py
W=$(mktemp -d "${TMPDIR:-/tmp}/trs.XXXXXX") || exit 2; trap 'rm -rf "${W:?}"' EXIT
fail=0; ok() { echo "ok   $1"; }; bad() { echo "FAIL $1"; fail=1; }
obj() { printf '%s\n' "$2" > "$W/src.c"; gcc -c -o "$W/$1" "$W/src.c" || exit 2; }   # NAME SOURCE
mk() {   # CRATE OWN_EXTRA: an archive libvl_rust_CRATE.a
    local c=$1; d=$W/$c; mkdir -p "$d"
    obj "$c/vl_rust_$c-aa.o" "int ${c}_table = 1; void _RNvCs1_7___rustc17rust_begin_unwind(void) {} void _critical_section_1_0_acquire(void) {} void _critical_section_1_0_release(void) {} $2"
    obj "$c/core-bb.o" "void _RNvNtCs2_4core3fmt5write(void) {}"
    obj "$c/critical_section-cc.o" "void _RNvCs3_16critical_section4with(void) {}"
    obj "$c/45c91108d938afe8-absvdi2.o" "long __absvdi2(long a) { return a < 0 ? -a : a; }"
    (cd "$d" && ar rcs "$W/libvl_rust_$c.a" vl_rust_$c-aa.o core-bb.o critical_section-cc.o 45c91108d938afe8-absvdi2.o) || exit 2
}
mk a ""; mk b ""
out=$(python3 -I "$P" "$W/list1.txt" "$W/libvl_rust_a.a" "$W/libvl_rust_b.a" 2>&1); rc=$?
n=$(wc -l < "$W/list1.txt" 2>/dev/null || echo 0)
[ $rc = 0 ] && [ "$n" = 6 ] && grep -q "toolchain 2, dependencies 1, common's named 3, own 0" <<<"$out" \
    && ! grep -q '_table' "$W/list1.txt" && ok "shared toolchain, dependency and common/ symbols: weakened, own 0" || bad "1: rc $rc, '$out', $n in the list"
rm -f "$W"/libvl_rust_*.a; rm -rf "$W/a" "$W/b"
mk a "void vl_push(void) {}"; mk b "void vl_push(void) {}"
out=$(python3 -I "$P" "$W/list2.txt" "$W/libvl_rust_a.a" "$W/libvl_rust_b.a" 2>&1); rc=$?
[ $rc = 1 ] && grep -q "STOP: vl_push defined by the own code of a, b" <<<"$out" && [ ! -e "$W/list2.txt" ] \
    && ok "a symbol of both crates' own code: stops, named, no list" || bad "2: rc $rc, '$out'"
exit $fail
