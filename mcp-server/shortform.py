"""What a client gets by default: the full answer of a tool with fields left out (server.py "answer").

The full answer (detail "full") is computed first, by the ports the parity tests compare with the pages' scripts. The
short form takes fields away from its rows and computes nothing: tests/test_server_short.py checks every short row against its
full row. A field stays when a reader needs it not to misread the row: a range, an error or an observed result, the class
the library's documentation gives a result, "not tested", who compares the tag, whose library it is.

KEEP: per tool, the key of its rows and the fields that stay: True the whole value, a dict the fields of a value that is
an object (a value that is text stays), "*" every key of an object. Empty values (null, false, "", [], {}) are left out,
0 never.
Python 3.9 or newer, standard library only.
"""

ANY = "*"
CELL = {"errors": True, "runs": True, "runs_with_errors": True, "starved": True, "verdict": True, "order_check": True}
S = {"class": True, "short_as_on_the_page": True}

KEEP = {
    "list_ring_buffers": ("configurations", {"name": True, "language": True, "license": True, "modes": True,
                                             "stress_group": True, "written_by_project_owner": True}),
    "compare_ring_buffers": ("rows", {
        "name": True, "version": True, "commit": True, "language": True, "license": True, "written_by_project_owner": True,
        "stress_group": True, "score": True, "score_counts_zero_for": True, "cycles": True,
        "code_bytes": {"flash": True, "ram": True, "heap": True}, "isr_stress_this_board": CELL,
        "two_interrupts_this_board": {ANY: CELL}, "two_cores_this_board": {ANY: CELL}, "genmc": {ANY: CELL},
        "one_core_contract": CELL, "from_the_tests": True}),
    "list_crc_configurations": ("configurations", {"name": True, "version": True, "language": True, "licence": True, "crc": True,
                                                   "class": True, "table": True}),
    "compare_crc": ("rows", {
        "name": True, "version": True, "language": True, "licence": True, "class": True, "table": True, "hardware_not_a_library": True,
        "reference_baseline_not_a_library": True, "note": True, "flash_bytes": True, "ram_bytes": True,
        "as_on_the_page": True, "overlaps": True, "score_not_told_apart_from_the_row_above": True}),
    "list_pool_configurations": ("configurations", {
        "name": True, "version": True, "language": True, "licence": True, "lock_as_built": True,
        "another_build_of": True}),
    "compare_pools": ("rows", {
        "name": True, "version": True, "language": True, "licence": True, "lock_as_built": True,
        "ours_not_a_library": True, "reference_baseline_not_a_library": True, "note": True, "another_build_of": True,
        "flash_bytes": True, "ram_bytes": True, "not_tested": True, "as_on_the_page": True, "overlaps": True,
        "score_not_told_apart_from_the_row_above": True,
        "use_from_interrupts_observed": {"class": True, "as_on_the_page": True, "observed": True,
                                         "not_applicable": True, "reason": True}}),
    "list_timer_configurations": ("configurations", {"name": True, "version": True, "language": True, "licence": True,
                                                     "ours_not_a_library": True, "takes_interrupts_off_as_built": True}),
    "compare_timers": ("rows", {
        "board": True, "configuration": True, "version": True, "language": True, "licence": True, "ours_not_a_library": True,
        "S1": S, "S2": S, "sweep": True, "longest_wait_of_an_interrupt_cycles_off_on": True, "no_record": True,
        "bytes": {"flash": True, "ram_static": True, "ram_per_alarm": True, "kernel_stubs_counted_apart": True,
                  "preview": True},
        "ram_at_pending_alarms": True, "cycles": {"operation": True, "pending_alarms": True, "cache": True,
                                                  "as_on_the_page": True},
        "score": True, "score_not_told_apart_from_the_row_above": True, "baseline_not_scored": True}),
    "list_protobuf_configurations": ("configurations", {
        "name": True, "language": True, "licence": True, "licence_note": True, "messages_claimed": True,
        "host_tests": True}),
    "compare_protobuf": ("rows", {
        "configuration": True, "language": True, "licence": True, "licence_note": True, "flash_bytes": True,
        "static_ram_bytes": True, "stack_bytes": True, "encode_cycles": True, "decode_then_read_cycles": True,
        "encoded_bytes": True, "checks": True, "host_tests": {"summary": True, "fuzzing": True}, "score": True,
        "overlaps_above": True}),
    "list_crypto_configurations": ("configurations", {
        "id": True, "name": True, "version": True, "lang": True, "licence_short": True, "primitive": True}),
    "compare_crypto": ("rows", {
        "name": True, "version": True, "options": True, "licence": True, "as_the_page_shows": True, "score": True,
        "score_not_told_apart_from_the_row_above": True, "keys_in_this_build": True, "other_key_lengths": True,
        "its_own_words_on_its_timing": True, "not_timed": True, "note": True, "build_note": True, "not_tested": True, "not_measured": True}),
}

# fields beside the rows that only the full form has: provenance of the numbers and texts the short form's own say
DROP = {
    "list_ring_buffers": [],
    "compare_ring_buffers": ["cell_meaning", "units", "sources"],
    "list_crc_configurations": ["boards"],
    "compare_crc": ["source"],
    "list_pool_configurations": ["one_context", "boards"],
    "compare_pools": ["source"],
    "list_timer_configurations": ["documented"],
    "compare_timers": ["header", "source"],
    "list_protobuf_configurations": [],
    "compare_protobuf": ["source"],
    "list_crypto_configurations": ["primitives", "boards"],
    "compare_crypto": ["header"],
}

RANGE = ("Every number is a range over eight placements of the code; two rows differ only where their ranges do not "
         "overlap ('overlaps' names, per number, the rows not told apart).")
NO_RANKING = "No ranking of ours: do not present the order as one."
NOTES = {
    "compare_ring_buffers": [
        "cycles: CPU cycles per call on this board, lower is faster; block_per_byte: per byte of a 64-byte block; "
        "zero_copy_*: per transfer. A row of the group 'supported' has no numbers; in the others an absent speed means that "
        "the library has no such call. placement_range: lowest and highest mean over eight code positions; a difference "
        "inside it means nothing. A row without it has the same number at all eight, as shown.",
        "code_bytes: flash and RAM the configuration adds, the code of its zero-copy calls included; micoring's figures "
        "are of its copy calls alone.",
        "Test cells: 'not tested' where its documentation declares the use and there is no result; no cell where its "
        "documentation does not declare it (not applicable). 0 errors is no proof of correctness.",
    ],
    "compare_crc": [
        RANGE + " " + NO_RANKING,
        "cycles: the mean of 256 calls over the message, the first call included; cycles_per_byte: from 256 to 1024 bytes.",
        "flash_bytes: table and code at -O2; ram_bytes: the table in RAM. 'RAM (copied at start by the image)': our "
        "build's choice, counted in both.",
        "hardware_not_a_library: the board's CRC unit driven by our code, scored like any row (kind 'library' leaves it "
        "out). The reference is the bitwise algorithm, not a library.",
    ],
    "compare_pools": [
        RANGE + " " + NO_RANKING,
        "cycles: one pool of 32 blocks of 32 bytes, in one context; bytes at -O2, ram_bytes beyond the blocks.",
        "use_from_interrupts_observed: an interrupt at every cycle of a call; on the Pico 2 with the cache off a call "
        "longer than about 2,900 cycles is covered in its first part only. Its class is from the library's own "
        "documentation: 'within' it (passed, or a finding), 'outside' it (only what was observed: never call it failing), "
        "'ours', 'control' (must be caught); not_applicable where the library documents no use from interrupts. In no score.",
        "ours_not_a_library and the reference free list are our code.",
    ],
    "compare_timers": [
        NO_RANKING,
        "S1: the timer interrupt runs the expiry while main starts or stops an alarm; S2: the interrupt starts or stops "
        "one itself; an interrupt at every cycle of main's call, but as 'sweep' says where a row has it. The class is from the library's own documentation: "
        "'within' it (passed, or a finding), 'na' not applicable, 'ours', 'control' (a broken build of ours, must be caught).",
        "The time is virtual: nothing here says how accurate a timer is. The longest wait is for these calls only (cache "
        "off / on), not a bound for every use.",
        "Cycles are ranges over eight code placements; rows differ only where they do not overlap. Bytes at -O2; the "
        "kernel stubs are counted apart, not in flash.",
    ],
    "compare_protobuf": [
        NO_RANKING + " Licences differ: give the row's licence with any recommendation.",
        "Cycles are ranges over eight code placements; rows differ only where they do not overlap (⚑: the two passes "
        "differed by more than 1 % in the mean and in the fastest call, both given). Decode includes reading every field once. Bytes at -O2.",
        "'passed' or 'FAIL' is against what the library documents; 'observed': it promises nothing on the point, not a "
        "failure. A library that does not claim the message is in not_claimed_by, never scored down.",
        "The reference and the controls are our code.",
    ],
    "compare_crypto": [
        "as_the_page_shows: the page's cells by its header. A cell that is missing: this build or the library does not have "
        "it; a row 'supported, not tested' has no numbers. Cycles are ranges over eight code placements; rows differ only "
        "where they do not overlap. " + NO_RANKING,
        "keys_in_this_build: what was built here, not the library's limit where other_key_lengths is given. "
        "its_own_words_on_its_timing: quoted, never tested by this series.",
    ],
    "list_crypto_configurations": [
        "With 'configuration': its options, boards, known answers on the host, notes, and the library's own words on its "
        "timing (quoted, never tested by this series).",
    ],
}
ROW_NAMES = ("name", "configuration")
FEW = 4   # at most this many rows are given in full for a part of a name


def _empty(v):
    return v is None or v is False or (isinstance(v, (str, list, dict)) and not v)


def project(v, keep):
    """v with the fields of keep only; nothing is computed, changed or renamed"""
    if keep is True or not isinstance(v, dict):
        return v
    out = {}
    for k, x in v.items():
        want = keep.get(k, keep.get(ANY))
        if want is None:
            continue
        x = project(x, want)
        if not _empty(x):
            out[k] = x
    return out


def _ring_row(row, _out):
    """a test cell that is "not applicable" is left out (NOTES says how to read its absence); the commit stays where the
    library has no version; runs_with_errors where there are errors"""
    def cell(v):
        if not isinstance(v, dict):
            return v
        return {k: cell(x) for k, x in v.items() if not (k == "runs_with_errors" and x == 0)}
    return {k: cell(v) for k, v in row.items() if v != "not applicable" and not (k == "commit" and "version" in row)}


CELL_OF_ITS_OWN = ("Configuration", "Score (your weights)", "Licence")   # these cells are fields of the row


def _crypto_row(row, out):
    """the page's cells under the words of its header; an empty one ("\u2013") is left out"""
    return {k: {h: c for h, c in zip(out["header"], v) if c != "\u2013" and h not in CELL_OF_ITS_OWN} if k == "as_the_page_shows" else v
            for k, v in row.items()}


ROW = {"compare_ring_buffers": _ring_row, "compare_crypto": _crypto_row}


def short_board(b):
    return {k: v for k, v in b.items() if k in ("id", "name", "core", "clock_mhz")} if isinstance(b, dict) else b


def short(tool, out, hint, fixed=()):
    """the short form of a tool's full answer, or the answer itself where the tool has none; fixed: the notes every full
    answer of the tool carries (how_to_read stands for them; a note of this view, as on its cache or weights, stays)"""
    if tool not in KEEP:
        return out
    key, keep = KEEP[tool]
    res = {"form": hint}
    for k, v in out.items():
        if k in DROP[tool] or v is None:
            continue
        if k == key:
            v = [ROW[tool](project(r, keep), out) if tool in ROW else project(r, keep) for r in v]
        elif k == "notes":
            v = [n for n in v if n not in fixed]
            if not v:
                continue
        elif k == "board":
            v = short_board(v)
        elif k == "boards" and isinstance(v, list):
            v = [short_board(b) for b in v]
        res[k] = v
        if k == key and tool in NOTES:
            res["how_to_read"] = NOTES[tool]
    return res


def row_name(row):
    return next((row[k] for k in ROW_NAMES if isinstance(row.get(k), str)), "")


def matching(names, wanted):
    """the names a wanted one means: itself (in any case), or those it is a part of"""
    key = wanted.strip().lower()
    return [n for n in names if n.lower() == key] or [n for n in names if key and key in n.lower()]
