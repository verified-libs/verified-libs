"""What the comparison ports of the kinds share (crcquery.py, poolsquery.py): the hash's encoding, a range as the
pages write it, the rounding and overlap of the shown ranges, and the score as on the ring buffers' page. Each is the
function the kinds' ports had in common, unchanged, so that every answer stays the same."""
import math
import re
import urllib.parse

import vlquery as q


def _dec(v):
    """decodeURIComponent, or None where it would throw."""
    if re.search(r"%(?![0-9A-Fa-f]{2})", v):
        return None
    try:
        return urllib.parse.unquote(v, errors="strict")
    except UnicodeDecodeError:
        return None


def _enc(v):
    """encodeURIComponent."""
    return urllib.parse.quote(v, safe="-_.!~*'()")


def range_text(r, f):
    if not r:
        return "–"
    a, b = f(r[0]), f(r[1])
    return a if a == b else a + "–" + b


def shown_cycles(r):
    return [math.floor(r[0] + 0.5), math.floor(r[1] + 0.5)] if r else None


def overlap(a, b):
    return bool(a) and bool(b) and a[0] <= b[1] and b[0] <= a[1]


def score_overlap(a, b):
    """The score's marks are judged on the score before rounding (closed ranges), so that a mark never says
    "not told apart" where the series tells the rows apart (the comparison pages' scoreOverlap)."""
    return overlap(a, b)


def score_text(r):
    return range_text(r, q.dec1) if r else "–"


def bytes_of(r):
    return None if r["flash_bytes"] is None or r["ram_bytes"] is None else r["flash_bytes"] + r["ram_bytes"]


def chosen_of(st, rs):
    for x in rs:
        if x["c"]["adapter"] == st["row"]:
            return x
    return None


def row_of(D, board, adapter):
    for r in D["rows"]:
        if r["board"] == board and r["adapter"] == adapter:
            return r
    return None


def board_of(D, st):
    return next(b for b in D["boards"] if b["id"] == st["board"])


def weighted(st, ids):
    """whether any of the weights ids is set"""
    return any(st["w"][m] > 0 for m in ids)


def score(st, xs, values_of, ids):
    """The score as on the ring buffers' page, as a range: x["score"] = [lowest, highest] over the weights ids, each
    row's values from values_of(st, row)."""
    wsum = sum(st["w"][m] for m in ids)
    best = {}
    for m in ids:
        for x in xs:
            v = values_of(st, x["r"])[m]
            if v and v[0] > 0 and (best.get(m) is None or v[0] < best[m]):
                best[m] = v[0]
    for x in xs:
        lo = hi = 0
        v = values_of(st, x["r"])
        for m in ids:
            if not st["w"][m] or not v[m] or not v[m][0] > 0:
                continue
            lo += st["w"][m] * best[m] / v[m][1]
            hi += st["w"][m] * best[m] / v[m][0]
        x["score"] = [100 * lo / wsum, 100 * hi / wsum]
