# MPSC/SPMC campaign mp-campaign-20261210T195008Z

Runs: 24; valid: 24; invalid: 0; failed: 0.

**No errors in any library in its documented mode across all valid runs** (the control excluded).

## Per library and mode (valid runs)

| Library | Mode | Runs | Values | Interrupts | Errors | Lost + duplicated | Both interrupts hit full/empty |
|---|---|---|---|---|---|---|---|
| control: an SPSC queue with two producers and two consumers | smp-mpmc | 8 | 5,600,138 | 5,600,138 | 0 | 23,056 | 0 of 8 |
| pxq Topology::CrossCore MPMC, LDREX/STREX lock (C++) | smp-mpmc | 8 | 5,600,154 | 5,600,154 | 0 | 0 | 0 of 8 |
| pxq Topology::CrossCore MPMC, SIO spinlock (C++) | smp-mpmc | 8 | 5,600,210 | 5,600,210 | 0 | 0 | 0 of 8 |
| control: an SPSC queue with two producers | smp-mpsc | 8 | 5,601,021 | 42,916,490 | 331,020 | 374,102 | 8 of 8 |
| pxq Topology::CrossCore MPMC, LDREX/STREX lock (C++) | smp-mpsc | 8 | 5,601,011 | 43,755,491 | 0 | 0 | 8 of 8 |
| pxq Topology::CrossCore MPMC, SIO spinlock (C++) | smp-mpsc | 8 | 5,601,010 | 43,722,262 | 0 | 0 | 8 of 8 |
| pxq Topology::CrossCore MPSC reserve/commit, LDREX/STREX lock (C++) | smp-mpsc | 8 | 5,601,010 | 39,941,447 | 0 | 0 | 8 of 8 |
| pxq Topology::CrossCore MPSC reserve/commit, SIO spinlock (C++) | smp-mpsc | 8 | 5,601,013 | 39,912,825 | 0 | 0 | 8 of 8 |
| pxq Topology::CrossCore MPSC, LDREX/STREX lock (C++) | smp-mpsc | 8 | 5,601,010 | 43,446,194 | 0 | 0 | 8 of 8 |
| pxq Topology::CrossCore MPSC, SIO spinlock (C++) | smp-mpsc | 8 | 5,601,010 | 43,475,929 | 0 | 0 | 8 of 8 |
| control: an SPSC queue with two consumers | smp-spmc | 8 | 5,600,001 | 41,911,222 | 0 | 311,879 | 8 of 8 |
| pxq Topology::CrossCore MPMC, LDREX/STREX lock (C++) | smp-spmc | 8 | 5,600,000 | 43,798,196 | 0 | 0 | 8 of 8 |
| pxq Topology::CrossCore MPMC, SIO spinlock (C++) | smp-spmc | 8 | 5,600,000 | 44,546,478 | 0 | 0 | 8 of 8 |

## Runs

| Run | Start (UTC) | Mode | Prescaler | Interrupts | Code | Values/lib | Seeds main / A / B | Status |
|---|---|---|---|---|---|---|---|---|
| 0 | 2026-12-10T19:50:08Z | smp-mpsc | 1 | random | flash | 1,000,000 | 0xe59a37aeu / 0xce6fe4fdu / 0x2da4d738u | valid |
| 1 | 2026-12-10T19:52:35Z | smp-spmc | 1 | random | flash | 1,000,000 | 0x447c2705u / 0xb5d95334u / 0x9ec00d55u | valid |
| 2 | 2026-12-10T19:53:45Z | smp-mpmc | 1 | random | flash | 1,000,000 | 0x03fafc33u / 0xa5814f84u / 0x70db11d3u | valid |
| 3 | 2026-12-10T19:54:13Z | smp-mpsc | 2 | random | flash | 1,000,000 | 0xefd00e22u / 0xe67e19dfu / 0x95a057bdu | valid |
| 4 | 2026-12-10T19:56:38Z | smp-spmc | 2 | random | flash | 1,000,000 | 0xb4625bcau / 0xc0e39e26u / 0x8880aa4eu | valid |
| 5 | 2026-12-10T19:57:48Z | smp-mpmc | 2 | random | flash | 1,000,000 | 0xd3737017u / 0x4e0544a5u / 0x7b0cbfc2u | valid |
| 6 | 2026-12-10T19:58:15Z | smp-mpsc | 3 | random | flash | 500,000 | 0x8fdc3d8eu / 0xd09d6cc8u / 0x3b962d15u | valid |
| 7 | 2026-12-10T19:59:37Z | smp-spmc | 3 | random | flash | 500,000 | 0xfcc3e5a6u / 0x40166c08u / 0x005e355cu | valid |
| 8 | 2026-12-10T20:00:21Z | smp-mpmc | 3 | random | flash | 500,000 | 0x4eca2915u / 0x0bf5ce2eu / 0x969c968fu | valid |
| 9 | 2026-12-10T20:00:44Z | smp-mpsc | 4 | random | flash | 300,000 | 0x5e63d073u / 0xe4e9c83du / 0xe8838f59u | valid |
| 10 | 2026-12-10T20:01:41Z | smp-spmc | 4 | random | flash | 300,000 | 0x46e472e3u / 0xcd464594u / 0x574ea0ccu | valid |
| 11 | 2026-12-10T20:02:15Z | smp-mpmc | 4 | random | flash | 300,000 | 0x2fd69facu / 0x3782bc37u / 0x0c40de1au | valid |
| 12 | 2026-12-10T20:02:37Z | smp-mpsc | 1 | random | flash | 1,000,000 | 0x911af250u / 0xad61474au / 0xd15a6a6eu | valid |
| 13 | 2026-12-10T20:05:02Z | smp-spmc | 1 | random | flash | 1,000,000 | 0x534735cbu / 0x7e29cd6eu / 0xd0ac94cbu | valid |
| 14 | 2026-12-10T20:06:12Z | smp-mpmc | 1 | random | flash | 1,000,000 | 0xd75cd527u / 0x2976dcd9u / 0xa1c30ae6u | valid |
| 15 | 2026-12-10T20:06:39Z | smp-mpsc | 2 | random | flash | 1,000,000 | 0xf007ecb8u / 0x3b5f9392u / 0x71ebf6cau | valid |
| 16 | 2026-12-10T20:09:04Z | smp-spmc | 2 | random | flash | 1,000,000 | 0x0e9db014u / 0x991a041cu / 0x27f74c03u | valid |
| 17 | 2026-12-10T20:10:14Z | smp-mpmc | 2 | random | flash | 1,000,000 | 0xf23edcb2u / 0x6de5185cu / 0x4dac7fecu | valid |
| 18 | 2026-12-10T20:10:41Z | smp-mpsc | 3 | random | flash | 500,000 | 0x6d3befe4u / 0xb4d3780cu / 0x33f3b9f3u | valid |
| 19 | 2026-12-10T20:12:03Z | smp-spmc | 3 | random | flash | 500,000 | 0xfc5f2c82u / 0xeaaa4be6u / 0xcf885a81u | valid |
| 20 | 2026-12-10T20:12:48Z | smp-mpmc | 3 | random | flash | 500,000 | 0xa521c787u / 0x4c3a468cu / 0x834d505eu | valid |
| 21 | 2026-12-10T20:13:11Z | smp-mpsc | 4 | random | flash | 300,000 | 0x88b7f676u / 0x65e99576u / 0xae927e8fu | valid |
| 22 | 2026-12-10T20:14:07Z | smp-spmc | 4 | random | flash | 300,000 | 0x6f6060bdu / 0x5ebcc415u / 0x3bc50185u | valid |
| 23 | 2026-12-10T20:14:42Z | smp-mpmc | 4 | random | flash | 300,000 | 0xe5513b97u / 0xc57e2125u / 0x915c842au | valid |
