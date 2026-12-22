# The site branch's part of the layout (LAYOUT.md on tools; this part is the pages builder's)

## What the site branch holds
- The pages' generators, templates and texts (site/), the MCP server (mcp-server/), the reports and RESULTS.md, each
  in its public text only. An embargoed part of a text is kept on lab, never here, and comes back by a commit when its
  hold ends.
- The published files that only the reports and pages name, at the paths they had in the public tree (the reviewer's
  ruling, 2026-12-07): the stubs of internal paths (DECISIONS.md, lab/plans/*, pilot/pools/README.md), the reports'
  analysis scripts (lab/analysis/, lab/tools/: bench2-*, crc-*, test-crc/pools-repeat-export.sh, findings-register.py,
  upstream-check.py) and pilot/pools' two files, byte for byte as the public tree had them.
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
  From tools-v1.3.5 there may be several stored runs (summary.py STORED_RUNS, each on lab with its checksum, each
  configuration from exactly one run; the reviewer, 2026-12-09). The gate then calls summary.py --stored --from LAB
  --runs-tsv (contract-run.tsv one line per run). --contract-same-as then requires the file less "runs" and less the
  later runs' entries to be byte-identical to the old one (site/gate/contract_same.py, its cases in
  site/gate/test_contract_same.py).
- The generators' files (libs.json, crc.json, pools.json, timers.json, protobuf.json, crypto.json, the results pages' tables), each
  row with its tools version from RELEASE and each table with its measure id (site/measure.py). A row of no library
  (our references, controls, mutants, the boards' hardware units) carries the newest tools version up to RELEASE's
  tools tag with a proof file (lab/tools/model/proofs/tools-vX.Y.tsv), the last one that rebuilt its records; a tag
  made on its checks alone rebuilt none (site/tools_version.py; the reviewer's ruling, 2026-12-08).
- Committed generator output: RESULTS.md, site/content/kinds.md, method-protobuf.md, method-crypto.md, results-crc.md,
  results-crypto.md, results-pools.md, results-protobuf.md, results-timers.md, site/data/contract.json, verify/findings/register.tsv.
  The site branch's copies are made from its last joined tree and may lag; the release makes them again from its own
  tree before its commit (site/gate/regenerate.sh TREE --lab LAB, called by the release), and the gate's step
  generated-same (site/gate/generated_same.py) fails when a committed file differs from what join-pages, contract and
  generators make (the reviewer's ruling, 2026-12-08: release-3's committed tables carried an older run's tools cells).

## The release gate's view of the previous public tree
- site/gate/public_tree.py (step public-tree): every path of the previous public tree is in the release with the same
  bytes, or is on the reviewed list: site/gate/public-tree-changes.tsv (public: what left the tree or changed, and
  why) and lab/held/public-tree-changes.tsv on lab (the rows about held libraries' paths). The list is made for one
  pair of trees; a row that is not a difference is an error.
- site/gate/repo_links.py (step repo-links): every link to a repository path (markdown, html, the public main's
  github links, the data's record paths) names a path of the release tree.

- The old chain's checks on the way to a publication, kept as gate steps (the reviewer's ruling, 2026-12-07):
  licence (site/gate/licence.py: the GPL-3.0-only files both ways, the held header list given to it), site-links
  (site/check_links.py on the built site), session-names (site/gate/session_names.py), history (site/gate/history.py:
  what pushing the branches publishes beyond the tree, gate 2's 2c, 2d and 2f at each release), word-grep (publish.sh's
  grep, no allow rows) and lists (site/gate/lists.py: no rule list weakened since the base unless
  lab/held/lists-reviewed.tsv has it).

## Publishing a release (site/gate/publish.sh; built as a dry run, the first real use is the owner's go at the switch)
- It takes the release gate's full pass of the release (its log, tree and site), runs the history step again on what
  it pushes, and pushes in one atomic push, never forced: each branch RELEASE names at the commit it names (not at its
  tip: what goes public is what the gate saw), main and the tag release-N at the release commit, and one gh-pages
  commit (the gate's site, CNAME, .nojekyll) on top of the public one. --dry-run pushes into a stand-in it makes on
  this host; --go release-N --public URL only on the owner's word.

## Open
- The held-branch list the gate and publish.sh take (--held-branches, --held) is made today by the run script as every
  local branch not in lab/model/pushable.txt; a local work branch under refs/heads (night/<lib>, 2026-12-08) then counts
  as held and fails parents and history. It should be the lab's holds list itself (the held units' branches), not
  "every local branch not pushable" (the reviewer, 2026-12-08); until then work branches stay outside refs/heads.
- Contract results per unit: each released unit's lines of the stored run as a fragment on its library branch, so that
  site/data/contract.json can be rebuilt from public branches alone, without lab. Until then the run stays on lab and
  contract-run.tsv names it.
