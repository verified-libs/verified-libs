#!/bin/bash
# test_rb_boards.sh: lab/tools/model/test_rb_boards.py, rb-boards.sh (the ring buffers' driver, tools-v1.21.25) with a
# stand-in update-board.sh
python3 -I "$(dirname "$0")/test_rb_boards.py"
