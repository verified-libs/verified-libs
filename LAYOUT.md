# Layout of the branch model (ruled by the reviewer 2026-12-07; base bbfebf3; site part: the pages builder's)

## Branches
- `tools`: one for all kinds: what builds, checks or measures (runner, bundles, verify). Tags `tools-vX.Y`;
  `tools-v1.0` = bbfebf3's behaviour after the normalization commit. A text edit never makes a tools version.
- `site`: generator, templates, public texts, change logs, reports, mcp-server. Owned by the pages builder; a parent of
  the release, never merged into a library branch. Its own layout part is the pages builder's.
- `lib/<lib>`: one per library (repository), every unit of every kind inside. `<lib>` = the unit name when the library has
  one unit (lib/lwrb, lib/libcrc), else the repository's short name (lib/etl, lib/zephyr, lib/riot, lib/heapless).
- `lib/<lib>+<kind>`: a held unit of an otherwise shown library. Private; owns only that unit's directory; merges into
  `lib/<lib>` at the unhold. It holds the unit's code, pins, records and readings only, never anything about the
  finding (that stays in lab drafts), so the merge brings no held word into a public history, in files or messages.
  A wholly held library is just `lib/<lib>`, not pushed.
- `held+<kind>-rust`: a private helper branch for a Rust workspace that two held libraries share (today one, in one
  kind). It owns only the workspace files (Cargo.toml, Cargo.lock, .cargo/config.toml); each library owns its crate
  directory, rows and records. A check of either joins it; never released. When one is released from its hold and the
  other is not, it cannot be shown from this workspace (its Cargo.lock names the other): it needs a workspace of its
  own and a re-measurement, or waits. When both are released, the workspace files may become tools paths.
- Archives: an archive is original bytes, self-contained, checked from its own commit; it is never normalized, joined
  or rolled. Its frozen tree is the public selection of bbfebf3 as it is (the inputs that rebuilt every record in that
  commit's full test); ARCHIVE-OWNS lists the paths it owns in the model, and gate 2a compares the rest of the tree.
- `archive/v1`: the version-1 records, rebuilt from this commit alone.
  It owns records/bench, records/stress, records/campaign, the old records/ledger, archived.json, host-fixes.json and
  the v1-only sources. Check in gate 2: every path of it that belongs to a library held today is byte-identical to the
  public export's tree (public main d88de5b); nothing held enters it that is not public already.
  It also holds the 8 stress campaigns from ~/lab-runs (records/stress/<campaign>/: runs.tsv and every record, as the
  generators read them). A campaign's part about a held library beyond what d88de5b shows goes to lab or that
  library's branch. The split of these inputs is the pages builder's.
- An archive's paths taken over by the tools (an owner move; the owner's yes of 2026-12-09): the tools list the path
  prefixes in lab/tools/model/from-archive.txt, and join.py takes those paths from the tools, never from the archive,
  whose branch keeps its own copy, frozen. tools-v1.4: the stress tests (firmware/nrf5340-rb-stress, rb-mp-stress,
  rb-xcore-stress), whole files as archive/v1 had them. From tools-v1.21.48 the rules that build one library's objects
  are that library's own lines of firmware/common/stress-libs.mk, and firmware/rb-xcore-stress (the nRF5340's two cores,
  one image of every library of November 2026) is in archive/v1 alone; its prefix stays in from-archive.txt, so that no
  joined tree takes it. The stored stress records stay archive/v1's; each tools version's proof rebuilds them from the tools (the flash bytes and
  addresses decide, the ELF files' sameness is stated) and is their ledger.
- `archive/size`: the six rb-size records of 2026-11-30 (088f825), today only in ~/lab-runs, come in as a
  size series of their own (records/size/), frozen like archive/v1, the same condition as above.
- `lab`: private, never released: plans, DECISIONS, PROJECT, outreach, candidates, pilot, drafts, lab/held; the holds
  list (unit, until, held names, embargoed words, pointer); the output lock's word lists; internal-paths; the split's
  owner lists; the explicit list of pushable branches; lab-only tools (mail, publish, queue bookkeeping);
  lab/model/checks.tsv, the log line of every check, DIFFERS included (so "last passed" can be explained).
- Identity on pushable branches: `verified-libs <contact@verified-libs.org>`, as the public history.
- `release`: made by `git commit-tree`; parents = tools, site, each released library commit, archive/v1, the previous
  release. Tag `release-N` (N counts up). No tags on library branches: the ledger names commits.

## Git is the traceability (the owner, 2026-12-07)
- Which tools a library stands on is a real git merge everyone can see: every roll is `git merge tools-vX.Y` into
  the library branch (never a copied tree or a pointer file); the ledger and proof files only add to that.
- The release commit keeps its parents (tools, site, each library, archive, the previous release). tools, site, the
  archives and every shown library branch are pushable and, alone, enough to follow how a result came to be from the
  switch on.
- No pushable branch descends from a private commit. First commits: `tools` (tools-v1.0), `site` and the archives
  are children of the public repository's main head (d88de5b), so the public history continues into the new form;
  each `lib/<lib>` is a child of tools-v1.0 that adds only libs/<lib>/ (as in the trial); held branches and the held
  helper grow from tools-v1.0 too and stay private. `lab` may keep private ancestry and is never merged into a
  pushable branch.
- Commit messages on pushable branches carry no held words and no private hashes, except the "measured with" fact
  in the ledger lines, and bbfebf3, the model's base (the one named exception; the gate's history step and gate 2d
  allow exactly that hash).
- The one limit: for the records that exist today, public git shows their path only from the split on; "measured
  with" stays a private commit.

## What the tools branch owns
- Every path no other branch owns: build scripts, verify scripts (frozen ones as they are), toolchain, shared firmware
  (main.c, bench.h's common part, shims, placement, boards), kinds/*/bench, the Rust crates and their pins, controls,
  mutants, baselines, the two-core copies, the model's own tools (lab/tools/model/: split, join, check-lib, roll,
  release, each with a test).
- For a shared file F that has library lines: `F.tools`, the tools' keyed lines. F itself exists only in a joined tree.

## What a library owns: libs/<lib>/
- `<kind>/<unit>/files/<tree path>`: whole files (adapters, records, readings), joined at <tree path>.
- `<kind>/<unit>/frag/<tree path>`: its keyed lines of shared file <tree path> (configs.txt, slots.txt, libs.lock,
  libs.mk, Makefile LIBSRC lines, bench.h/adapters.h externs, ...). `<kind>` = rb | crc | pools | timers | protobuf;
  the -isr series go with their kind. A file used by two units of one library: `libs/<lib>/common/`.
- Per-library page data (meta, capabilities, notes, findings entries) as fragments too; names set with the site part.
  JSON data as per-unit JSON fragments (`frag/<path>.json`, that unit's keys; join merges objects, errors on a duplicate
  key, writes the file's exact format). Tools tables with library lines (decode.py's tables, the protobuf LIB list) are
  keyed-line fragments; paths agreed with the pages builder.
- `contract/`: one contract run file per unit (controls and mutants stay tools).
- `<kind>/<unit>/unit.tsv`: unit, kind, repository, configurations, comparison (shown | off-comparison: a public display
  fact only). No hold status: holds live on `lab`.
- `<kind>/<unit>/ledger.tsv`: one line per record per passed check (below). Per unit, so a held unit's branch merges
  into its library's at the unhold without a conflict.
- No owner patterns kept after the split: files/ and frag/ are the ownership.

## Keyed lines
- `<key>\t<line>`; a key from the split = 6 digits, the line's position in the normalized file x10. join sorts all rows
  of F (F.tools + every selected frag) by key as text. A Makefile recipe line goes with its rule's owner.
- A new line later takes `<key of the line it follows>-<lib>-NN` (NN = 01, 02, ... within that library), which sorts
  after that line and before the next 6-digit key; no key is ever renumbered. Duplicate key = error.

## Ledger line (libs/<lib>/<kind>/<unit>/ledger.tsv, tab-separated, append only, written by check-lib/roll, never by hand)
`record (tree path)  image checksum  measured with (private commit, from the record)  rebuilds identical at (commit)
tools tag  flash bytes MATCH  ELF same|differs  wall s  date`. A DIFFERS check is logged only in lab/model/checks.tsv.

## RELEASE file (release tree root; written by release, read by the pages and the release gate)
`tools <tag> <commit>` / `site <commit>` / `lib <lib> <commit> <tools tag it last passed on>` / `archive v1 <commit>`.
- Held units and libraries are refused by the holds list on `lab` (release exits 3).
- Each unit's ledger.tsv is copied to records/ledger/libs/<lib>/<kind>/<unit>.tsv.
- The generators take an allow list from RELEASE (the released units); deny lists stay on lab as the net only.
- Version-1 rows carry `archive v1 <commit>` as their tools value.
- Campaign summaries, units/status.tsv and other cross-library data are generated at release, never stored on a
  library branch. The output lock runs on the release tree.

## Rules
- A tools version is tagged on its static checks and tests, without rebuilding the records (the owner, 2026-12-07
  evening): linescan.py, refscan.py and hostside.py (every host-side file changed since the previous tag has a
  reviewed row in `lab/tools/model/proofs/tools-vX.Y-host-side.tsv`), the model tools' own tests, and, where a check
  or build script changed, that script's test on real builds per family. `lab/tools/model/tag.sh` runs them and sets
  the tag only when every one passes; the tag's message holds the results.
- A library tests a tools version when it takes it: its roll (a real merge of the tag) is its check alone
  (check-lib.sh) with readinv.py on that roll's own builds (a cross read fails the roll); its ledger lines are the
  stored proof. A fault in the tools found at a roll is fixed in the tools, as a new version. A DIFFERS at a roll is
  never fixed by changing the record: it is a tools fault to fix, or a re-measurement, the owner's word.
- A rebuild of every record (`lab/tools/model/prove.sh`, writing `proofs/tools-vX.Y.tsv`) is an option run on
  demand, e.g. before bringing every library up to a version; tools-v1.0 to v1.2 have one, and their proof files
  stay as they are.
- A version that changes no build input of a series an earlier version proved carries that proof by a line of
  `proofs/tools-vX.Y-carried.tsv` (the series, the tag whose proof it carries, why no build input changed);
  `lab/tools/ground.py` follows it. Without such a line a series has no proof in the new version.
- STILL THE OWNER'S WORD (through the reviewer): a change of what a check decides on, or one that moves an image or
  a number (which shows at the roll); in doubt whether a check got weaker, it is his. Published record files never
  change a byte.
- No existing record file changes a byte (libs_pinned stays). Commit messages on pushable branches carry no held or
  embargoed words; a hold is one commit "unit leaves this branch", nothing more.
- Cross-library host checks (the kinds' host tests, contract.c, cross.sh, verify/wrap, verify/contract, verify/genmc)
  stay tools files in tools-v1.0, as the public export shows them. Since tools-v1.21.47 a library's own lines
  in them belong to its own part (frag/), as in every shared file; the Rust crate kinds/protobuf/rust is still a whole
  file of the tools. Contract and wrap run on a joined tree, not from one library's branch alone; their stored results
  per unit are fragments. Gate 4: on the release tree they give what they give on today's public export.
- Known exception to "tools names no held library": prose that is public today stays byte for byte in tools-v1.0
  (firmware/nrf5340-rb-bench/README.md, verify/genmc/README.md, firmware/rp2350-excl-check/README.md); the output
  lock's allow rows cover it as today; cleaned in a later tools version the owner sees. tools-v1.4 adds the stress
  tests taken over from archive/v1, byte for byte as public in d88de5b's tree, their lines for libraries that are not
  shown included (library tables, Makefiles, decoders); a bundle with the image of a library that is not shown is
  rebuilt where that library's branch is joined (the lab, a proof), or from archive/v1's tree, not from a release.
- Library slugs for all 56 repositories go with the split; held names only on lab and in held branches.

## Newly public by the new form (nothing goes public by accident; each needs the owner's go at the switch)
- kinds/protobuf/claims.tsv's shown rows (held whole today; on lab until his go).
- The six rb-size records of 2026-11-30 (archive/size; today only in ~/lab-runs).
- The 8 stress campaigns' public part (archive/v1; today only in ~/lab-runs).

## Planned tools versions
- tools-v1.0: bbfebf3's behaviour after the normalization commits (gate 1).
- tools-v1.1 (owner's yes, 2026-12-07): isrverify.sh, timersverify.sh, costverify.sh take protoverify's rule: the
  record's own pins must be in the tree, flash bytes and address decide; the whole pin list and the bundle checksum
  are printed and recorded, not deciding. Its own commit, a test per script, and the proof that on the full joined
  tree the three series give exactly v1.0's results.
