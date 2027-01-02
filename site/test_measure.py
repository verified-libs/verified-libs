#!/usr/bin/env python3
"""site/measure.py: the measure id follows the fields that decide how a number is made, and nothing else.
Usage: python3 site/test_measure.py (from the repository root)"""
import copy, glob, json, os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from measure import FIELDS, measure_id   # noqa: E402


class Measure(unittest.TestCase):
    def setUp(self):
        self.rec = json.load(open(sorted(glob.glob("records/bench-v2/nrf5340/*.json"))[0]))

    def test_same_fixed_image_and_toolchain_same_id(self):
        other = copy.deepcopy(self.rec)
        for im in other["images"]:   # the image bytes are the library's; only their placements count
            im["image_sha256"], im["runs"] = "x", []
        for k in ("schema", "name", "adapter", "kind", "bench_commit", "libs_pinned", "option_registers",
                  "empty_call_raw_min", "toolchain"):
            other[k] = "something else"
        self.assertEqual(measure_id(self.rec), measure_id(other))

    def test_each_field_changes_the_id(self):
        for k in FIELDS:
            if k not in self.rec:
                continue
            other = copy.deepcopy(self.rec)
            other[k] = "changed"
            self.assertNotEqual(measure_id(self.rec), measure_id(other), k)

    def test_placements_change_the_id(self):
        other = copy.deepcopy(self.rec)
        other["images"] = other["images"][:-1]
        self.assertNotEqual(measure_id(self.rec), measure_id(other))

    def test_one_id_per_board_today(self):
        # every board's version 2 records and CRC records were measured the same way (one column each)
        # (timers/sizes: one size file per board, no table of cycles; protobuf: the controls are no row of the
        # cycle table, and host holds no cycles)
        for kind in ("bench-v2", "crc", "pools", "timers", "protobuf"):
            for d in glob.glob(f"records/{kind}/*/"):
                if d.rstrip("/").endswith(("/sizes", "/host")):
                    continue
                ids = {measure_id(json.load(open(f))) for f in glob.glob(d + "*.json")
                       if not os.path.basename(f).startswith("pb_ctl")}
                self.assertLessEqual(len(ids), 1, d)

    def test_form(self):
        self.assertRegex(measure_id(self.rec), r"^m-[0-9a-f]{12}$")


if __name__ == "__main__":
    unittest.main(verbosity=1)
