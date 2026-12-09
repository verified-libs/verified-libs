# Licences in kinds/protobuf

The repository's own code is under the MIT licence (`../../LICENSE`), and so is every file of this kind here: the
schemas, the options files, the generators' scripts, our reference, the controls and the adapters.

A file of ours that includes the headers of a library under the GPL-3.0-only, or holds code generated from it, would
stand under that licence too, with the line `SPDX-License-Identifier: GPL-3.0-only` at its top, and would be named in a
section "Under GPL-3.0-only" here. There is none in this tree. The release gate checks both ways: a C or C++ file that
includes such a header carries the line, and every file that carries it is named here.

**The libraries** keep their own licences in their own trees, fetched at their pins (`libs.lock`, `rust/Cargo.lock`)
and never copied into the repository:
- nanopb: Zlib;
- pbview: Apache-2.0 OR MIT;
- MicroPB (C++): BSD-3-Clause;
- roo_pb, roo_io, roo_logging, roo_backport, roo_time, roo_threads and roo_flags: MIT.

The Python packages a generator needs (`pywheels.lock`) are:
- Jinja2 and MarkupSafe: BSD-3-Clause;
- toposort: Apache-2.0.
