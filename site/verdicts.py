#!/usr/bin/env python3
"""The colour of a verdict cell, for the kinds whose cells say what a sweep found (the timers and the pools
concurrency series): the verdict's first word or words ("passed", "nothing observed", "caught", "observed", "FAIL",
"FAILED", "NOT CAUGHT") become a small filled badge, a CSS class beside the text, which says the same, so the colour
never carries anything alone; the rest of the cell keeps the normal text colour. The colours are the site's
variables --ok-bg/--ok-fg, --note-bg/--note-fg and --bad-bg/--bad-fg (site/build.py CSS, light and dark, the badge's
text at WCAG AA or better against its background). Numbers (cycles, bytes, scores) are never coloured.

- ok:   passed within the library's documentation (or ours), nothing observed outside it, a control caught;
- note: observed outside the library's documentation: something to know, not a failure;
- bad:  a failure within the library's documentation (or ours), a control not caught;
- none: a scenario that does not apply ("–").

The comparison pages draw the badge from the data's "badge" ([start, end] in the cell's text, from badge() here),
so the rule is in one place.
"""
import re

CLASS = {"ok": "v-ok", "note": "v-note", "bad": "v-bad"}
# the verdict's words, the longest first where one begins another; the leftmost in a cell is its verdict
PHRASE = re.compile(r"NOT CAUGHT|nothing observed|observed|caught|passed|FAILED|FAIL")
LEGEND = ('<span class="v-ok">passed</span> <span class="v-ok">nothing observed</span> '
          '<span class="v-ok">caught</span> passed within its documentation, nothing observed outside its '
          'documentation, or our control caught; <span class="v-note">observed</span> outside its documentation: '
          'something to know, not a failure; <span class="v-bad">FAIL</span> <span class="v-bad">NOT CAUGHT</span> '
          'a failure within its documentation, or our control not caught. The text says the same.')


def tone(cls, fine):
    """cls: the cell's class (within, ours, outside, control, na); fine: passed, nothing observed, or caught"""
    if cls == "na":
        return ""
    if cls == "outside":
        return "ok" if fine else "note"
    return "ok" if fine else "bad"


def badge(text, t):
    """[start, end] of the verdict's words in a cell's text, None where the cell has no colour or no such words"""
    m = PHRASE.search(text) if t else None
    return [m.start(), m.end()] if m else None


def md(text, t):
    """a table cell's markdown with its badge around the verdict's words (the text unchanged)"""
    b = badge(text, t)
    return text if not b else f'{text[:b[0]]}<span class="{CLASS[t]}">{text[b[0]:b[1]]}</span>{text[b[1]:]}'
