# tools-v1.21.52: the pools kind's interrupt sweep on the Raspberry Pi Pico 2

Proved once on 2026-12-29, without a board; not a test of the kind's harness.

What changed, on this board alone: with the cache off the sweep (`kinds/pools-isr/main.c`) takes every 19th place, its first place moving on by one among the
cases of the same call; with the cache on every place, as before.

The images of the kind's bundles 300 and 301 on six boards, built from the same libraries on tools-v1.21.51 and on this version: 130 images. On the other five
boards the flash bytes of all 108 are identical; on this board all 22 differ, as they must.

A record says per cache state what was swept (`swept`, `irq_wait_over`). A record made before stays as it is, at the version it names.
