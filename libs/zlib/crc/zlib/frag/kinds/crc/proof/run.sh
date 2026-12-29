000120-zlib-01	I+=" -I$LIBS/zlib"
000970-zlib-01	Z="$LIBS/zlib/crc32.c"
001000-zlib-01	  "i|zlib crc32, 24 bytes at offset 0|harness.c H_ZLIB MSG_LEN=24 OFF=0 -- $LIBS/zlib/crc32.c"
001000-zlib-02	  "j|zlib crc32, 24 bytes at offset 1|harness.c H_ZLIB MSG_LEN=24 OFF=1 -- $LIBS/zlib/crc32.c"
001000-zlib-03	  "o|zlib 40 bytes: crc32 is its tables' formula|braid_formula.c UNWIND=12 --"
001000-zlib-04	  "p|reference 40 bytes: a chain of 4-byte steps|braid_ref.c UNWIND=42 --"
001000-zlib-05	  "q|zlib = reference, 40 bytes, 0 and 352 bits|braid_onehot.c UNWIND=42 -- $Z"
001000-zlib-06	  "r|zlib 60 bytes: crc32 is its tables' formula|braid_formula.c BLOCKS=3 UNWIND=17 --"
001000-zlib-07	  "s|reference 60 bytes: a chain of 4-byte steps|braid_ref.c WORDS=15 UNWIND=62 --"
001000-zlib-08	  "t|zlib = reference, 60 bytes, 0 and 512 bits|braid_onehot.c WORDS=15 UNWIND=62 -- $Z"
001000-zlib-09	  "u|control of the formula, 40 bytes (must fail)|braid_formula.c CONTROL UNWIND=12 --"
001000-zlib-10	  "v|control of the chain, 40 bytes (must fail)|braid_ref.c CONTROL UNWIND=42 --"
001000-zlib-11	  "w|control of the single bits, 40 bytes (must fail)|braid_onehot.c CONTROL UNWIND=42 -- $Z"
001290-zlib-01	linear x "braid, crc_word, ref step: linear, all 2^32" ""; L+=("x|")
001290-zlib-02	linear y "control of linear (must find 1 in each)" "-DCONTROL"; L+=("y|")
001290-zlib-03	tables z "zlib's tables and crc_word: host = board"; L+=("z|")
