#!/bin/bash
# test_flashlog.sh: firmware/common/test_flashlog.py, the flash wear store (flashlog.py) without a board (tools-v1.21.20)
H=$(cd "$(dirname "$0")/../../.." && pwd)
python3 -I "$H/firmware/common/test_flashlog.py"
