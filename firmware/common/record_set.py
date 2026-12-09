#!/usr/bin/env python3
"""record_set.py TEST BUNDLE NAMED: the record-set guard of the stress campaigns (tools-v1.4.2, the reviewer's ruling of
2026-12-09). A campaign meant for a library branch (RECORD_SET=1, the default of overnight.sh, overnight_xcore.sh and
../rb-mp-stress/campaign.sh) starts only when the image its runs build holds no library outside the ones named for it
(RECORD_LIBS, default LIBS) and the tools' own (the control; the ISR test's mutants): a record names what its image
holds (decode.py, record form 2), so a forgotten LIBS_BUNDLE or a combined image cannot bring other names into it.
TEST: isr (../nrf5340-rb-stress: the control 35, the mutants 36-39) or mp (../rb-mp-stress: the control 7).
BUNDLE: the image's library indices, comma-separated, ranges allowed ("0-39"), or "all" (an image of every library of
the test, e.g. IMAGES=combined); NAMED: the named indices, comma-separated (may be empty).
Exit 0: the bundle is within NAMED and the tools' own; 2: it is not (the indices outside are printed), or the
arguments are not of that form."""
import re
import sys

TOOLS_OWN = {"isr": {35, 36, 37, 38, 39}, "mp": {7}}


def indices(s):
    out = set()
    for part in filter(None, s.split(",")):
        m = re.fullmatch(r"(\d+)(?:-(\d+))?", part)
        if not m:
            raise ValueError(part)
        a = int(m.group(1)); b = int(m.group(2) or a)
        out |= set(range(a, b + 1))
    return out


def main(argv):
    if len(argv) != 4 or argv[1] not in TOOLS_OWN:
        print(__doc__.split("\n\n")[0], file=sys.stderr)
        return 2
    test, bundle, named = argv[1:]
    try:
        n = indices(named)
        if bundle == "all":
            print(f"record set: the image holds every library of the {test} test (a combined image, or no "
                  "LIBS_BUNDLE); a campaign for a library branch builds a bundle of its named libraries "
                  "(RECORD_SET=0 for one that is not)", file=sys.stderr)
            return 2
        b = indices(bundle)
    except ValueError as e:
        print(f"record set: {e.args[0]!r} is not a library index or range", file=sys.stderr)
        return 2
    if not n:
        print("record set: no library named for the campaign (RECORD_LIBS or LIBS; RECORD_SET=0 for a campaign "
              "that is not for a library branch)", file=sys.stderr)
        return 2
    out = sorted(b - n - TOOLS_OWN[test])
    if out:
        print(f"record set: the image would hold libraries {','.join(map(str, out))}, which are not named for the "
              f"campaign ({','.join(map(str, sorted(n)))}) nor the tools' own; name them (RECORD_LIBS) or build a "
              "bundle without them (BUNDLE_LIBS)", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
