000990	    "adapter_rust.c",
003220	    # the Rust configuration: the crate for the core's soft-float target, opt-level 2 (-O2), as common/rust.mk
003230	    rt = RUST_TARGET[board.cpu]
003240	    env = dict(os.environ, CARGO_PROFILE_RELEASE_OPT_LEVEL="2", RUSTFLAGS=f"-C target-cpu={board.cpu}")
003250	    subprocess.run(["cargo", "build", "-q", "--offline", "--locked", "--release", "--target", rt,
003260	                    "--target-dir", f"{work}/rust"], cwd=f"{KIND}/rust", env=env, check=True)
003265	    out["rust"] = f"{work}/rust/{rt}/release/libvl_crc_rust.a"
