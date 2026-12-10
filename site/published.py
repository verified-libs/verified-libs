"""The published findings: the lines of verify/findings/register.tsv (on a release tree, joined from the released
libraries' fragments; a finding under embargo or not yet published is never on a releasable branch) whose folder
verify/findings/<id>/README.md is in the tree, in the register's order. This replaces site.conf's PUBLISH_FINDINGS
(the reviewer's ruling, 2026-12-07): being on a released branch is what makes a finding public."""
import os


def finding_ids(root):
    out = []
    for line in open(os.path.join(root, "verify/findings/register.tsv"), encoding="utf-8"):
        if line.startswith("#") or line.startswith("id\t") or not line.strip():
            continue
        i = line.split("\t", 1)[0]
        if os.path.exists(os.path.join(root, "verify/findings", i, "README.md")):
            out.append(i)
    return out
