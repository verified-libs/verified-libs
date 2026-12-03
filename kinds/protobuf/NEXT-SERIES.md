# For the next series of a configuration of this kind

Changes that would alter a configuration's images, kept for its next series (a change made now would need new board
runs for no measured difference):

- **roo_pb** (`adapter_roo_pb.cpp`, the line of `pb_roo_pb`): the name string in its images still reads
  "roo_pb 1.0.0 (C++17)". The 1.0.1 series of 2026-12-03 was built from the 1.0.1 pin (`libs.lock`; the image ledger
  rebuilds its images from it); the records take their name from `configs.txt` ("roo_pb 1.0.1 (C++17)"). Set the string
  to the version of the pin when the configuration's images are next made.
