# The site branch's part of the layout (LAYOUT.md on tools; this part is the pages builder's)

## What the site branch holds
- The pages' generators, templates and texts (site/), the MCP server (mcp-server/), the reports and RESULTS.md, each
  in its public text only. An embargoed part of a text is kept on lab, never here, and comes back by a commit when its
  hold ends.
- site/frag/: the site's own part of each joined file (its comment, its other keys; the findings register's head).
- site/data/: inputs that are no library's: stress-campaigns.txt (the campaigns the pages read), the placement files,
  and contract.json (kept until the release makes it, below). Every other file of site/data is made in the release
  tree only and is never committed here.

## What each library gives the pages (libs/<lib>/<kind>/<unit>/)
- unit.tsv: unit, kind, repository, configurations, comparison (shown | off-comparison | "-" for a unit in no
  release).
- page/: its entries of the joined files as fragments (vl-page-frag/1, a 6-digit position each): meta.json,
  capabilities.json, contract-as.json, kind-findings.json; notes.md (items of RESULTS.md's notes section);
  findings.tsv (its lines of the findings register, public findings only). The rules of a fragment are
  lab/tools/model/check_page_frag.py on tools, run by each library's own check and by the join.

## Made at the release (site/gate/release-gate.sh, in the release tree)
- site/gate/join_pages.py: the units' fragments and site/frag/ into site/data/libs-meta.json, capabilities.json,
  contract-as.json, kind-findings.json, row-library.json, off-comparison.json, verify/findings/register.tsv and
  RESULTS.md's notes section.
- site/data/contract.json: from the stored contract run by the allow list (verify/contract/summary.py: the released
  ring-buffer units, less those off the comparison). The run names configurations of units in no release, so it is kept
  on lab; its checksum must be summary.py's STORED. The gate writes site/data/contract-run.tsv beside it: the run's
  path, checksum, commit and date. On the first full release the gate proves the file byte-identical to the one the
  pages had before the model (--contract-same-as).
- The generators' files (libs.json, crc.json, pools.json, timers.json, protobuf.json, the results pages' tables), each
  row with its tools version from RELEASE and each table with its measure id (site/measure.py).

## Open
- Contract results per unit: each released unit's lines of the stored run as a fragment on its library branch, so that
  site/data/contract.json can be rebuilt from public branches alone, without lab. Until then the run stays on lab and
  contract-run.tsv names it.
