# roo_pb 1.0.1 on the boards: the smoke runs that showed the fix

The first smoke runs of roo_pb 1.0.1 on the six boards (2026-12-03, 10:43 to 10:53 UTC; 13 runs: one per board at
placement 0, all eight placements on the Pico 2), as run-pb.py wrote them (`<board>/<job>-pb_roo_pb/`: the run
files and the option bytes read from the board). Each names its build (our commit `7490584`), its bundle's checksum and
its image's; the bundles are byte for byte those of the series the records come from (`e4b4360`). The bundles'
manifests and the builds (`bundle<N>.json`, `build.json`) are kept unchanged in `held/`, which the export leaves out:
they name the other configurations of those bundles, which are held from publication, and follow when those are
shown.

In every run the valid set's encode bits (`result.configuration.valid_enc`) are empty: roo_pb 1.0.1 encodes every
valid case as the reference does, the four cases with a float or double of -0.0 included. Step A's verdicts of
1.0.0, which the check then still held, expected cases 3, 5, 6 and 7 to differ, so the check stopped there; the
verdicts were remade from step A at 1.0.1 and the series ran (`records/protobuf/<board>/pb_roo_pb.json`).

roo_pb 1.0.0's records, which show the finding, are in `../records-1.0.0/`.
