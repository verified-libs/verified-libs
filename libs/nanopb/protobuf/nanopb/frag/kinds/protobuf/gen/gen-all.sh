000180	rm -rf "$out/nanopb"
000220	mkdir -p "$out/nanopb"
000270	for f in vl.proto vl_table.proto vl2.proto; do
000280	    python3 -I "$K/gen/run_nanopb.py" /libs/nanopb -I. -f "$K/options/nanopb.options" -D "$out/nanopb" "$f" | grep -v '^Writing' || true
000290	done
000400	dirs="$dirs nanopb"
