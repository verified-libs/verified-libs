000200	rm -rf "$out/roo"
000240	mkdir -p "$out/roo/src" "$out/roo/out"
000320	cp "$K"/schema/*.proto "$K"/options/roo_pb/*.toml "$out/roo/src/"
000330	( cd "$out/roo" && python3 -I "$K/gen/run_roo_pbc.py" /libs/roo_pb -I src --out out vl.proto vl_table.proto vl2.proto )
000420	dirs="$dirs roo/out"
