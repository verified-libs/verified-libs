#!/bin/bash
# test_dated_records.sh TREE: lab/tools/model/test_dated_records.py, the four kinds' dated records (kinds.py place and the
# writers, tools-v1.21.23) on a copy of a fixture tree
python3 -I "$(dirname "$0")/test_dated_records.py" "$@"
