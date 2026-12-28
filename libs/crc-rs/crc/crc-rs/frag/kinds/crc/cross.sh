000235	CONFIGS="$CONFIGS rust_crc32_table1"; OWN_C="$OWN_C adapter_rust.c"
000520	        # The Rust configuration: the crate for the core's soft-float target,
000530	        # opt-level from the C build's (-Os -> s, -O2 -> 2), as common/rust.mk.
000540	        ( cd rust && CARGO_PROFILE_RELEASE_OPT_LEVEL=${opt#-O} RUSTFLAGS="-C target-cpu=$cpu" \
000550	            cargo build -q --offline --locked --release --target $rt --target-dir "$OLDPWD/$d/rust" )
000560	        rlib=$d/rust/$rt/release/libvl_crc_rust.a
000630	            [ "$c" = rust_crc32_table1 ] && extra="$rlib"
