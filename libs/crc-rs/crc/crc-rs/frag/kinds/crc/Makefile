000530	OWN_C   += adapter_rust.c
000588	RUST_LIB := build/rust/release/libvl_crc_rust.a
001020	# The Rust configuration, for the host (x86_64) as a static library.
001030	build/rust/release/libvl_crc_rust.a: rust/Cargo.toml rust/Cargo.lock rust/src/lib.rs
001040		cd rust && cargo build -q --offline --locked --release --target-dir $(CURDIR)/build/rust
001260		cd rust && MIRI_SYSROOT=/root/.cache/miri cargo +nightly-2026-11-05 miri test -q --offline --locked --target-dir $(CURDIR)/build/miri
