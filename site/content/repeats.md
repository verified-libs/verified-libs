# Repeated by others

Run our benchmarks and stress tests on your own Cortex-M board and send us the result. Every number on these pages was
measured in one lab, on one board of each model; this page lists every run by someone outside the project, whether it
agreed with ours or not.

## Take part

You need one of the six board models of the [comparison](../../site/content/compare.html), a Linux machine and the USB
cable of the board's own debug probe. In a clone of the [repository](../../README.md):

```sh
./repeat.sh --check     # tools, toolchain image and board
./repeat.sh             # 15-25 minutes; --level full: 2-4 hours
```

`repeat.sh` builds the firmware, runs it, says whether it is byte for byte the firmware we ran, compares the results and
packs everything into one archive. Mail that to contact@verified-libs.org. The details are on
[Reproduce](../../site/content/reproduce.md#2-run-it-on-your-own-board).

The quick level writes the board's flash three times (one benchmark bundle, two stress tests), the full level once per
stress mode and once per benchmark bundle of the board
([2 to 18](../../site/content/reproduce.md#what-the-full-level-takes)). Nothing else on the board is changed.

## What happens with your result

- We check that the firmware is the one we ran and compare your numbers and stress verdicts with ours.
- With your consent it is listed below, under the name or handle you choose or anonymously, and the archive goes into the
  repository.
- A result that disagrees with ours is looked into before anything else. It is listed as it is, with what we found. If the
  error is ours, the page is corrected and says so.

There is no payment. What we can offer is the credit here, and a test setup you can reuse for your own buffer code.

## Results received

| Date | By | Board (revision) | Probe firmware | Level | Our commit | Agrees with ours |
|---|---|---|---|---|---|---|
| | | | | | | none received yet |
