000620	    if key == "rust_crc32_table1":
000630	        cpu, rt = CPU[d.split("/")[-2]]
000640	        d = os.path.abspath(d)
000650	        env = dict(os.environ, CARGO_PROFILE_RELEASE_OPT_LEVEL=opt[2:], RUSTFLAGS=f"-C target-cpu={cpu}")
000660	        sh(["cargo", "build", "-q", "--offline", "--locked", "--release", "--target", rt, "--target-dir", f"{d}/rust"],
000670	           cwd="rust", env=env)
000680	        extra = [f"{d}/rust/{rt}/release/libvl_crc_rust.a"]
