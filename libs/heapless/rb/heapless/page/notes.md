<!-- vl-note 000080 N9 -->
- **[N9]** heapless `mpmc::Queue`, the type its MPSC, SPMC and MPMC rows
  use: from v0.9.2 (2025-11-12) heapless marks it deprecated, "due to not
  being truly lock-free": "If a thread is parked, or pre-empted for a long
  time by an higher-priority task during an `enqueue` or `dequeue`
  operation, it is possible that the queue ends-up in a state were no other
  task can successfully enqueue or dequeue items from it until the
  pre-empted task can finish its operation. In that case, `enqueue` and
  `dequeue` will return an error" (`src/mpmc.rs`, heapless issue #583). In
  the multi-producer stress test a refused push or pop is counted with the
  full and empty events and tried again (`firmware/rb-mp-stress/main.c`);
  the errors counted are values lost, repeated or out of order.
