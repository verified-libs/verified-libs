000290	| ETL `etl::pool` (C++) | ETL | 20.49.0, `7d604f2` (the ring buffers' pin) | MIT | none (the header documents none) |
001080	| ETL | nothing about interrupts or threads |
001650	ETL etl::pool (C++)                          pass   (expected pass)  interrupt-off sections: 0
002550	| ETL | 160 / 152 / 152 / 152 | 172 / 172 / 172 / 176 | 25 (the pool is built in place at the first init, so no `atexit` record; 1 byte of it the adapter's flag) |
