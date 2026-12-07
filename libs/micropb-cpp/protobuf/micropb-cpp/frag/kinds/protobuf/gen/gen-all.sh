000190	rm -rf "$out/micropb_cpp"
000230	mkdir -p "$out/micropb_cpp"
000300	protoc -I. --plugin=protoc-gen-micropb="$K/gen/protoc-gen-micropb" --micropb_out="$out/micropb_cpp" \
000310	    --micropb_opt=options_dir="$K/options/micropb_cpp" vl.proto vl_table.proto
000410	dirs="$dirs micropb_cpp"
