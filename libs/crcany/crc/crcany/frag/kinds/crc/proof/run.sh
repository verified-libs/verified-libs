000970-crcany-01	W="$GEN/crc32iso_hdlc.c"
001000-crcany-01	  "a|crcany crc32iso_hdlc_byte, 1 byte|harness.c H_CRCANY_BYTE MSG_LEN=1 OFF=0 -- $W"
001000-crcany-02	  "b|crcany crc32iso_hdlc_byte, 8 bytes|harness.c H_CRCANY_BYTE MSG_LEN=8 OFF=0 -- $W"
001000-crcany-03	  "e|crcany crc32iso_hdlc_word: depends on c^w only|word_lemma.c LEMMA_LIB -- $W"
001000-crcany-04	  "f|reference: depends on c^w only|word_lemma.c LEMMA_REF -- $W"
001000-crcany-05	  "g|crcany crc32iso_hdlc_bit, 1 byte|harness.c H_CRCANY_BIT MSG_LEN=1 OFF=0 -- $W"
001000-crcany-06	  "h|crcany crc32iso_hdlc_bit, 8 bytes|harness.c H_CRCANY_BIT MSG_LEN=8 OFF=0 -- $W"
001000-crcany-07	  "k|control: one input of 2^40 wrong (must fail)|harness.c H_CONTROL MSG_LEN=1 OFF=0 -- $W"
001000-crcany-08	  "l|control of the c^w lemma (must fail)|word_lemma.c LEMMA_CONTROL -- $W"
001290-crcany-01	exhaustive m "crcany word = reference, all 2^32 c^w" ""; L+=("m|")
001290-crcany-02	exhaustive n "control: one of 2^32 wrong (must find 1)" "-DCONTROL"; L+=("n|")
