"""The findings overview on findings.html: one table row per released finding, from verify/findings/register.tsv.

It reads the register's public file and nothing else: a finding under embargo is in the register's held twin, which
this module never opens, so it cannot come along (lab/plans/2026-12-05-findings-register.md). A row comes here
through lab/tools/unit.py release; lab/tools/findings-register.py checks both files. Rows in the order they were
reported; no ranking.
"""
import html
import os
import re

PUBLIC = "verify/findings/register.tsv"
COLS = ["id", "kind", "unit", "library", "found_at", "what", "reported", "channel", "embargo_until", "state",
        "state_date", "fixed_in", "upstream_link", "recheck_commit", "page"]


# the register's kind (as units/status.tsv names it) -> the site's name of the kind
KIND = {"ring buffers": "ring buffers", "protobuf": "Protocol Buffers", "timers": "software timers",
        "crc": "CRC", "pools": "fixed-block memory pools"}


def e(s):
    return html.escape(str(s), quote=True)


def rows(root):
    with open(os.path.join(root, PUBLIC), encoding="utf-8") as f:
        ls = [l.rstrip("\n") for l in f if l.strip() and not l.startswith("#")]
    if not ls or ls[0].split("\t") != COLS:
        raise SystemExit(f"findings overview: {PUBLIC} does not start with the register's columns")
    out = []
    for l in ls[1:]:
        v = l.split("\t")
        if len(v) != len(COLS):
            raise SystemExit(f"findings overview: {PUBLIC}: a row of {len(v)} cells, not {len(COLS)}")
        r = dict(zip(COLS, v))
        if r["embargo_until"] != "-":
            raise SystemExit(f"findings overview: {PUBLIC}: {r['id']} is not released (embargo_until {r['embargo_until']})")
        out.append(r)
    return sorted(out, key=lambda r: (r["reported"], r["id"]))


def fixed_in(r):
    v = e(r["fixed_in"]) if r["fixed_in"] not in ("", "-") else ""
    if v and re.match(r"^https://", r["upstream_link"]):
        v = f'<a href="{e(r["upstream_link"])}">{v}</a>'
    return v or '<span class="mute">not yet</span>'


def table(root, published, repo):
    """The overview's HTML; `published` is PUBLISH_FINDINGS (a row links to its finding page when it is there), `repo`
    REPO_URL of site.conf (the public tree at its main)."""
    rs = rows(root)
    if not rs:
        return ""
    body = []
    for r in rs:
        page = (f'<a href="finding-{e(r["id"])}.html">the finding</a>' if r["id"] in published
                else '<span class="mute">–</span>')
        state = e(r["state"]) + (f' <span class="sub">({e(r["state_date"])})</span>' if r["state_date"] not in ("", "-") else "")
        body.append(f'<tr id="f-{e(r["id"])}"><td>{e(r["library"])}<div class="sub">{e(KIND.get(r["kind"], r["kind"]))}</div></td>'
                    f'<td><code>{e(r["found_at"])}</code></td><td>{e(r["what"])}</td>'
                    f'<td>{e(r["reported"])}<div class="sub">by {e(r["channel"])}</div></td>'
                    f'<td>{state}</td><td>{fixed_in(r)}</td><td>{page}</td></tr>')
    head = ("<tr><th>Library</th><th>Found at</th><th>What</th><th>Reported</th><th>State</th>"
            "<th>Fixed in</th><th>Details</th></tr>")
    return (f'<div class="tw"><table class="cmp findreg"><thead>{head}</thead><tbody>{"".join(body)}</tbody></table></div>'
            f'<p class="sub">From <a href="{e(repo)}/{PUBLIC}"><code>{PUBLIC}</code></a>, one row per released finding, '
            'in the order they were reported. "Fixed in" is the maintainer\'s release or commit with the fix, '
            'checked here again before the finding was published.</p>')
