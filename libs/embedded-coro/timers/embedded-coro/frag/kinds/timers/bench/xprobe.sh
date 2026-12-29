000200-embedded-coro-01	try coro_htimer -I$L/embedded-coro/inc -c adapter_coro_htimer.c
000200-embedded-coro-02	try coro_timer -I$L/embedded-coro/inc -c adapter_coro_timer.c
000200-embedded-coro-03	try co_htimer -I$L/embedded-coro/inc -c $L/embedded-coro/src/co_htimer.c
000200-embedded-coro-04	try co_timer -I$L/embedded-coro/inc -c $L/embedded-coro/src/co_timer.c
000200-embedded-coro-05	try coro -I$L/embedded-coro/inc -c $L/embedded-coro/src/coro.c
000200-embedded-coro-06	try co_sync -I$L/embedded-coro/inc -c $L/embedded-coro/src/co_sync.c
