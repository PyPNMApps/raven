# Documentation architecture review and migration map

Review baseline: `936fdc3b4c0df85e26dce0a531252de513163195` (2026-12-04), clean `master` before this work.
This inventory was produced before moving or consolidating documentation.
It is a supporting audit, not an alternative Architecture–Requirements–Checklist.
Canonical ownership: [ARCH-DOCS](../../development/architecture.md#arc-arch-docs),
[REQ-DOCS-01](../../development/requirements.md#arc-req-docs-01) and
[DOCS-01](../../development/checklist.md#arc-docs-01), in the original three files.

## Inventory and audience decision

All **210 tracked files under docs/** were read/hash-inventoried: **76 Markdown,
26 JSON, 100 PNG, two ICO, four HEX, one Rust probe and one Python probe**.
JSON was parsed and source bindings were inspected. Markdown bodies, headings,
links, repeated paragraphs and release-template consumers were compared.
There are no ignored or untracked files under `docs/` at the baseline.
The three canonical ARC files, AGENTS.md and applicable skill references were
also inspected. Ignored private development plans are not promoted into docs.

## Topic hierarchy

```text
docs/
  README.md                 Audience entry point
  install/                  Installation/removal by OS
  ui/                       User workflows and measurement screenshots
  cli/                      CLI behavior and complete JSON/HEX examples
  reference/                File/API/schema contracts and analysis math
  development/              Contributor workflows and current implementation guides
  release/                  Delivery policy, packaging and publication templates
  history/                  Dated investigations and historical migration context
  images/                   Approved branding sources
```

Keep these top-level directories. Add reference, release and history indexes;
group the developer index by contributor task. Current MERLIN adapter/workspace
instructions stay separate from the earlier review and pinned migration results.
No new documentation generator or dependencies are needed.

## Migration map

| Original | Proposed owner | Reason and inbound references | Constraints |
| --- | --- | --- | --- |
| `docs/development/spectrum-power.md` | `docs/reference/spectrum-power.md` | Mathematical reference for user and developer readers. Incoming Markdown: `docs/README.md`, developer index, Qt measurement internals, spectrum collection reference and Spectrum Analyzer user guide. Canonical ARC also mentions the old path in preserved text. | Keep all formulas and units unchanged. Retain the old URL and every section anchor as a link page; update active links. No receipt binds this document. |
| `docs/development/rebranding.md` | `docs/history/raven-rebranding.md` | Dated v0.3.6 migration record mixes old paired-package rules and old directory names with validation findings. Incoming links: developer index, install index and development skill; AGENTS.md and canonical ARC also mention its path. | Preserve original text in full, preceded by historical context. Keep the old URL and section anchors. Current install/package guides own current procedures. |
| `docs/development/channel-estimation-collections.md#fixed-playback-magnitude-axis` | User walkthrough remains policy owner; developer section links there | Exact repeated paragraph matches `docs/ui/measurements/channel-estimation/collections.md` after whitespace normalization. | Keep numerical design, section anchor and user text; replace only the duplicate developer explanation with a link. |
| Both MERLIN review/migration directories | Unchanged | Repeated API-proposal paragraphs have distinct dated roles: original assessment versus migration handoff. The two v0.6.0 receipts differ in their task identity (`MERLIN-DS-ADAPT` / `MERLIN-DS-VERIFY`). | Keep every file, source hash, original path, proposal, probe and scientific outcome; navigate to them as historical/validation records. |
| Install instructions and release templates | Unchanged owner split | Some Ubuntu install prose is identical, but published release pages must be self-contained. | Retain deliberate template duplication and exact runtime-consumed template bytes. |
| `docs/development/commands.md` | Unchanged forwarding page | Already delegates to `common-command.md`; not a second command owner. | Preserve its URL and source-bound receipt. |
| `docs/reference/formats.md` | Same path | Three clickable evidence links lead to ignored private files absent from fresh clones. | Render private paths as code with an explicit availability note; change no format/science statements. |
| Release version/maturity introductions | Same paths | Remove stale first-release/current-next-release wording from current policy. | Keep actual version metadata and all release helper behavior unchanged. |
| Root and documentation indexes, AGENTS.md, development skill | Same paths | Make audience, historical status, ARC exceptions and current checkout naming explicit. | Revalidate affected governance/command/performance receipt fingerprints; preserve previous attestations. |

## Markdown inventory

“Inbound” counts tracked Markdown links before changes. The detailed migration
map above also includes non-link textual consumers for moved documents.
Unchanged records can contain both current design and dated validation; labels
in the indexes describe that distinction without rewriting scientific evidence.

| Original path | Primary audience/responsibility | Proposed path | Decision | Inbound | ARC/evidence constraint |
| --- | --- | --- | --- | ---: | --- |
| `docs/README.md` | Audience navigation | `docs/README.md` | Retain; navigate by audience | 7 | Source-bound; keep path/body |
| `docs/cli/examples/README.md` | Technical reference | `docs/cli/examples/README.md` | Retain; navigate by audience | 1 | Stable URL/anchors |
| `docs/cli/usage.md` | User guide | `docs/cli/usage.md` | Retain; navigate by audience | 17 | Stable URL/anchors |
| `docs/development/README.md` | Audience navigation | `docs/development/README.md` | Retain; navigate by audience | 17 | Source-bound; keep path/body |
| `docs/development/ai-assistance.md` | Developer architecture/design | `docs/development/ai-assistance.md` | Retain; navigate by audience | 9 | Stable URL/anchors |
| `docs/development/ai-prepared-prompts.md` | Developer architecture/design | `docs/development/ai-prepared-prompts.md` | Retain; navigate by audience | 1 | Stable URL/anchors |
| `docs/development/api-contract.md` | Developer architecture/design | `docs/development/api-contract.md` | Retain; navigate by audience | 2 | Stable URL/anchors |
| `docs/development/arc.md` | Developer workflow | `docs/development/arc.md` | Retain; navigate by audience | 9 | Source-bound; keep path/body |
| `docs/development/channel-estimation-collections.md` | Developer architecture/design | `docs/development/channel-estimation-collections.md` | Retain; navigate by audience | 2 | Stable URL/anchors |
| `docs/development/ci.md` | Developer workflow | `docs/development/ci.md` | Retain; navigate by audience | 16 | Source-bound; keep path/body |
| `docs/development/commands.md` | Developer workflow | `docs/development/commands.md` | Retain; navigate by audience | 1 | Source-bound; keep path/body |
| `docs/development/common-command.md` | Developer workflow | `docs/development/common-command.md` | Retain; navigate by audience | 8 | Source-bound; keep path/body |
| `docs/development/disk-cleanup.md` | Developer workflow | `docs/development/disk-cleanup.md` | Retain; navigate by audience | 6 | Stable URL/anchors |
| `docs/development/engineering-reports.md` | Developer architecture/design | `docs/development/engineering-reports.md` | Retain; navigate by audience | 4 | Stable URL/anchors |
| `docs/development/git.md` | Developer workflow | `docs/development/git.md` | Retain; navigate by audience | 7 | Source-bound; keep path/body |
| `docs/development/maintenance.md` | Developer workflow | `docs/development/maintenance.md` | Retain; navigate by audience | 4 | Stable URL/anchors |
| `docs/development/merlin-downstream-review/README.md` | Historical record / evidence context | `docs/development/merlin-downstream-review/README.md` | Retain; navigate by audience | 3 | Protected historical evidence; retain exact bytes |
| `docs/development/merlin-downstream-review/compatibility-matrix.md` | Historical record / evidence context | `docs/development/merlin-downstream-review/compatibility-matrix.md` | Retain; navigate by audience | 2 | Protected historical evidence; retain exact bytes |
| `docs/development/merlin-downstream-review/merlin-api-change-proposal.md` | Historical record / evidence context | `docs/development/merlin-downstream-review/merlin-api-change-proposal.md` | Retain; navigate by audience | 1 | Protected historical evidence; retain exact bytes |
| `docs/development/merlin-downstream-review/migration-validation.md` | Historical record / evidence context | `docs/development/merlin-downstream-review/migration-validation.md` | Retain; navigate by audience | 3 | Protected historical evidence; retain exact bytes |
| `docs/development/merlin-fec.md` | Developer architecture/design | `docs/development/merlin-fec.md` | Retain; navigate by audience | 4 | Source-bound; keep path/body |
| `docs/development/merlin-v0.6.0/README.md` | Historical record / evidence context | `docs/development/merlin-v0.6.0/README.md` | Retain; navigate by audience | 3 | Protected historical evidence; retain exact bytes |
| `docs/development/merlin-v0.6.0/merlin-follow-up-prompt.md` | Historical record / evidence context | `docs/development/merlin-v0.6.0/merlin-follow-up-prompt.md` | Retain; navigate by audience | 2 | Protected historical evidence; retain exact bytes |
| `docs/development/ofdm-profile-performance.md` | Developer architecture/design | `docs/development/ofdm-profile-performance.md` | Retain; navigate by audience | 6 | Source-bound; keep path/body |
| `docs/development/project-environment.md` | Developer workflow | `docs/development/project-environment.md` | Retain; navigate by audience | 5 | Stable URL/anchors |
| `docs/development/qam-resources.md` | Technical reference | `docs/development/qam-resources.md` | Retain; navigate by audience | 7 | Stable URL/anchors |
| `docs/development/qt-measurements.md` | Developer architecture/design | `docs/development/qt-measurements.md` | Retain; navigate by audience | 6 | Stable URL/anchors |
| `docs/development/qt.md` | Developer workflow | `docs/development/qt.md` | Retain; navigate by audience | 15 | Source-bound; keep path/body |
| `docs/development/rebranding.md` | Historical record / evidence context | `docs/history/raven-rebranding.md` | Move body; retain old section-link page | 3 | Stable URL/anchors |
| `docs/development/releasing.md` | Developer workflow | `docs/development/releasing.md` | Retain; navigate by audience | 12 | Source-bound; keep path/body |
| `docs/development/rust.md` | Technical reference | `docs/development/rust.md` | Retain; navigate by audience | 6 | Stable URL/anchors |
| `docs/development/screenshots.md` | Developer workflow | `docs/development/screenshots.md` | Retain; navigate by audience | 5 | Stable URL/anchors |
| `docs/development/spectrum-power.md` | Technical reference | `docs/reference/spectrum-power.md` | Move body; retain old section-link page | 5 | Stable URL/anchors |
| `docs/development/validation-performance-plan.md` | Developer workflow | `docs/development/validation-performance-plan.md` | Retain; navigate by audience | 1 | Source-bound; keep path/body |
| `docs/history/bootstrap-review.md` | Historical record / evidence context | `docs/history/bootstrap-review.md` | Retain; navigate by audience | 2 | Stable URL/anchors |
| `docs/history/source-review.md` | Historical record / evidence context | `docs/history/source-review.md` | Retain; navigate by audience | 1 | Stable URL/anchors |
| `docs/images/README.md` | Developer architecture/design | `docs/images/README.md` | Retain; navigate by audience | 2 | Stable URL/anchors |
| `docs/install/README.md` | User guide | `docs/install/README.md` | Retain; navigate by audience | 8 | Stable URL/anchors |
| `docs/install/development.md` | User guide | `docs/install/development.md` | Retain; navigate by audience | 11 | Stable URL/anchors |
| `docs/install/macos.md` | User guide | `docs/install/macos.md` | Retain; navigate by audience | 5 | Stable URL/anchors |
| `docs/install/source.md` | User guide | `docs/install/source.md` | Retain; navigate by audience | 7 | Stable URL/anchors |
| `docs/install/ubuntu.md` | User guide | `docs/install/ubuntu.md` | Retain; navigate by audience | 6 | Stable URL/anchors |
| `docs/install/windows.md` | User guide | `docs/install/windows.md` | Retain; navigate by audience | 6 | Stable URL/anchors |
| `docs/reference/cmts-upstream-rxmer/api.md` | Technical reference | `docs/reference/cmts-upstream-rxmer/api.md` | Retain; navigate by audience | 5 | Stable URL/anchors |
| `docs/reference/cmts-upstream-rxmer/format.md` | Technical reference | `docs/reference/cmts-upstream-rxmer/format.md` | Retain; navigate by audience | 10 | Stable URL/anchors |
| `docs/reference/cmts-upstream-rxmer/validation.md` | Technical reference | `docs/reference/cmts-upstream-rxmer/validation.md` | Retain; navigate by audience | 1 | Stable URL/anchors |
| `docs/reference/formats.md` | Technical reference | `docs/reference/formats.md` | Retain; navigate by audience | 22 | Stable URL/anchors |
| `docs/reference/rxmer-min-avg-max.md` | Technical reference | `docs/reference/rxmer-min-avg-max.md` | Retain; navigate by audience | 2 | Stable URL/anchors |
| `docs/reference/spectrum-collections.md` | Technical reference | `docs/reference/spectrum-collections.md` | Retain; navigate by audience | 1 | Stable URL/anchors |
| `docs/release/maturity.md` | Release workflow/template | `docs/release/maturity.md` | Retain; navigate by audience | 1 | Stable URL/anchors |
| `docs/release/packaging.md` | Release workflow/template | `docs/release/packaging.md` | Retain; navigate by audience | 13 | Stable URL/anchors |
| `docs/release/partial-notes.md` | Release workflow/template | `docs/release/partial-notes.md` | Retain; navigate by audience | 0 | Stable URL/anchors |
| `docs/release/release-notes.md` | Release workflow/template | `docs/release/release-notes.md` | Retain; navigate by audience | 4 | Stable URL/anchors |
| `docs/release/ubuntu-deb-notes.md` | Release workflow/template | `docs/release/ubuntu-deb-notes.md` | Retain; navigate by audience | 0 | Stable URL/anchors |
| `docs/release/ubuntu-deb-testing.md` | Release workflow/template | `docs/release/ubuntu-deb-testing.md` | Retain; navigate by audience | 2 | Stable URL/anchors |
| `docs/release/versioning.md` | Release workflow/template | `docs/release/versioning.md` | Retain; navigate by audience | 7 | Stable URL/anchors |
| `docs/ui/README.md` | User guide | `docs/ui/README.md` | Retain; navigate by audience | 25 | Stable URL/anchors |
| `docs/ui/ai-assistance.md` | User guide | `docs/ui/ai-assistance.md` | Retain; navigate by audience | 8 | Stable URL/anchors |
| `docs/ui/engineering-reports.md` | User guide | `docs/ui/engineering-reports.md` | Retain; navigate by audience | 5 | Stable URL/anchors |
| `docs/ui/examples.md` | User guide | `docs/ui/examples.md` | Retain; navigate by audience | 12 | Stable URL/anchors |
| `docs/ui/measurements.md` | User guide | `docs/ui/measurements.md` | Retain; navigate by audience | 21 | Stable URL/anchors |
| `docs/ui/measurements/channel-estimation/README.md` | User guide | `docs/ui/measurements/channel-estimation/README.md` | Retain; navigate by audience | 5 | Stable URL/anchors |
| `docs/ui/measurements/channel-estimation/collections.md` | User guide | `docs/ui/measurements/channel-estimation/collections.md` | Retain; navigate by audience | 5 | Stable URL/anchors |
| `docs/ui/measurements/cmts-upstream-rxmer/README.md` | User guide | `docs/ui/measurements/cmts-upstream-rxmer/README.md` | Retain; navigate by audience | 7 | Stable URL/anchors |
| `docs/ui/measurements/constellation/README.md` | User guide | `docs/ui/measurements/constellation/README.md` | Retain; navigate by audience | 4 | Stable URL/anchors |
| `docs/ui/measurements/fec-summary/README.md` | User guide | `docs/ui/measurements/fec-summary/README.md` | Retain; navigate by audience | 2 | Stable URL/anchors |
| `docs/ui/measurements/histogram/README.md` | User guide | `docs/ui/measurements/histogram/README.md` | Retain; navigate by audience | 2 | Stable URL/anchors |
| `docs/ui/measurements/modulation-profile/README.md` | User guide | `docs/ui/measurements/modulation-profile/README.md` | Retain; navigate by audience | 3 | Stable URL/anchors |
| `docs/ui/measurements/ofdm-profile-performance/README.md` | User guide | `docs/ui/measurements/ofdm-profile-performance/README.md` | Retain; navigate by audience | 9 | Stable URL/anchors |
| `docs/ui/measurements/rxmer/README.md` | User guide | `docs/ui/measurements/rxmer/README.md` | Retain; navigate by audience | 11 | Stable URL/anchors |
| `docs/ui/measurements/rxmer/playback.md` | User guide | `docs/ui/measurements/rxmer/playback.md` | Retain; navigate by audience | 4 | Stable URL/anchors |
| `docs/ui/measurements/spectrum-analyzer/README.md` | User guide | `docs/ui/measurements/spectrum-analyzer/README.md` | Retain; navigate by audience | 3 | Stable URL/anchors |
| `docs/ui/measurements/spectrum-analyzer/collections.md` | User guide | `docs/ui/measurements/spectrum-analyzer/collections.md` | Retain; navigate by audience | 4 | Stable URL/anchors |
| `docs/ui/measurements/upstream-pre-eq-last/README.md` | User guide | `docs/ui/measurements/upstream-pre-eq-last/README.md` | Retain; navigate by audience | 4 | Stable URL/anchors |
| `docs/ui/measurements/upstream-pre-eq/README.md` | User guide | `docs/ui/measurements/upstream-pre-eq/README.md` | Retain; navigate by audience | 12 | Stable URL/anchors |
| `docs/ui/settings.md` | User guide | `docs/ui/settings.md` | Retain; navigate by audience | 2 | Stable URL/anchors |

## Supporting assets

| Paths | Primary responsibility | Decision |
| --- | --- | --- |
| `docs/cli/examples/*.json`, `*.hex` | Technical reference / test vectors | Retain original paths and exact bytes; no sample truncation, regeneration or numerical edits. |
| `docs/reference/ai/*.schema.json` | Versioned technical contract | Retain exact paths/bytes; runtime consumers are unchanged. |
| `docs/development/merlin-downstream-review/*` | Historical review, probes, outcomes and validation | Retain every original file and exact bytes. |
| `docs/development/merlin-v0.6.0/*` | Pinned migration evidence and separate task receipts | Retain every original file and exact bytes; do not deduplicate receipts. |
| Governance, command and performance validation JSON | Live source-freshness contracts | Keep paths; append documentation revalidation and preserve previous fingerprints when a bound index/instruction changes. |
| Environment and disk-cleanup validation JSON | Existing validation evidence | Retain exact bytes unless its actual bound source changes. |
| All PNG/ICO files | Branding and screenshot evidence | Retain every original path and exact bytes; no edited screenshots or renamed artwork. |
| Release templates and `docs/cli/usage.md` | Runtime-packaged/published documentation | Retain exact bytes; no packaging changes. |

The [full asset inventory and preservation receipt](documentation-validation.json)
records all 210 original paths, classifications, proposed destinations, SHA-256
and inbound Markdown sources. Its protected-asset map records 143 unchanged files.
The three live metadata receipts listed above may append revalidation; scientific
and historical evidence bytes remain untouched. Ignored investigation logs are
absent from fresh clones.

## Comparison findings and remaining debt

- The developer index had useful current links appended as loose bullets; the
  root docs index incorrectly described all root `development/` as ignored.
  Both need explicit links to the three tracked canonical ARC files.
- The flat developer directory alone is not a reason to move source-bound
  implementation guides. Topic navigation gives them a clear home without
  rewriting their validation contracts.
- CI and AI implementation guides contain long dated investigations alongside
  current procedures. Label/navigation work is safe now; deeper extraction needs
  a separate content/anchor and bound-evidence review.
- Historical screenshots and earlier product names remain intentionally preserved;
  a documentation refactor must not fabricate current UI screenshots.
- The existing whole-tree shell-example lint encounters SC1091/SC2164 in
  `project-environment.md`. Changed examples and all local links will be checked;
  unchanged historical examples are not newly certified or executed.
- Release-template macros need validation as template links, not as literal
  nonexistent local filenames. The referenced source paths must still resolve.

## Validation and completion

Executed the two mapped moves with compatibility pages and original anchors;
rebuilt the audience/topic indexes; linked the single playback-policy owner;
corrected private-file links, current naming and stale version introductions.
The MERLIN review/migration folders, scientific outputs, schemas, vectors,
screenshots, publication templates and packaged CLI guide remain unchanged.

Acceptance: all 83 Markdown guides are reachable through indexes; five new
documentation regressions pass. The full local gate passed 62 CI-tooling tests,
62 release tests, 30 Git-helper tests, 92 installer/SDK tests, ten hygiene cases,
275 Rust tests and 204 QML tests. All 36 skill/discovery paths validate. The
changed-document linter, original ARC and current source fingerprints pass.
The full gate took 610.87 s with dependency and Qt C++ recompilation; this is not
a warm-cache performance comparison. Only final documentation/evidence acceptance
updates followed it; the sole added test module is unchanged since that run.

The local commit is explicitly authorized and created through git-save.sh after
review; its actual full SHA/message are verified from Git and reported in the
handoff, avoiding a self-referential hash inside this committed receipt.
No push, tag, merge, publication, provider call or system provisioning occurred.
The original ARC remains authoritative. Remaining debt is listed above.

## December 24 evidence consolidation

The earlier inventory above describes its original revision. For this move,
the source revision is `74911e67cab7d5125b883bdb5c1faefb2cb12f84`.
Keep active acceptance files, scientific baselines, public samples and
receipts referenced independently by guides, tests or fingerprints at
their original locations. The table covers only superseded records for
31 checklist tasks. Each batch contains its full path map, original labels
and hashes. Use the [history reader](arc.md#historical-evidence-storage)
to recover a receipt by its original path without the local workspace.

| Historical scope | Records | Bytes |
| --- | ---: | ---: |
| [Desktop phases 1–3](evidence-history/146d6133a498657106bba39f99cc3e764a96931670a58b1f8def3b6bb8b20f92.json) | 86 | 168,698 |
| [Python and documentation](evidence-history/428dc98c2432efe9bff166f645d340c9c3e8ff861f6d0b73c6cd053c16529ee2.json) | 68 | 168,478 |
| [Desktop phases 4–6](evidence-history/5baf76cc06273265c7a534d40095281fcfa9e9da825e7b7ce39ae5bac0dbb9c8.json) | 90 | 172,699 |
| [Measurement presentation](evidence-history/7147290e4de58114be77e6901890b78172ca7bf616db114747fe71782468cd5a.json) | 38 | 122,744 |
| [Governance and tooling](evidence-history/f56160ff1b18267b480378ee001d1137b58bd4da331da6afd20dad07f3295945.json) | 112 | 214,425 |
| [Codec, PNM and simulation](evidence-history/fb351bbdd4d7776c52ef38be3d3db2ddcaac4e77f1f2d07d6c3b5634272a5faa.json) | 117 | 221,512 |

The 511 originals occupied 3,459,753 bytes. Shared fingerprint tables
reduce this to 1,068,556 bytes. Every recovered receipt matched its Git
blob and ignored working copy byte for byte. ARC validation ran on an
isolated copy without local evidence. These checks preserve earlier test
claims and do not change their acceptance status.

## Retired artwork

On December 24 the following unused files moved from the working tree
to ignored `local/evidence/superseded/9a6e3a5153b6059c325e3688de888aae4ad32098/` with their original relative paths.
The [original inventory](documentation-validation.json) retains the
SHA-256 values in `protected_assets_sha256`. Each copy matched its
inventory entry and the corresponding Git blob at `9a6e3a5153b6059c325e3688de888aae4ad32098`.
The active light and dark guides, Qt resources and installer inputs
remain in Git. This disposition supersedes the earlier keep-in-place
decision only for the paths below.

| Original path | Reason |
| --- | --- |
| `docs/images/raven-logo-light-white.png` | Unused white alternate. The light-blue and dark Qt banners remain. |
| `docs/images/raven-favicon-light.ico` | Exact duplicate of packaging/windows/raven.ico. |
| `docs/ui/images/home/home-light.png` | Earlier view superseded by direction-home-light.png. |
| `docs/ui/images/about/about-light.png` | Earlier view superseded by about-merlin-light.png. |
| `docs/ui/measurements/ofdm-profile-performance/images/ofdm-profile-light.png` | Earlier view superseded by ofdm-profile-fec-light.png. |
| `docs/images/raven-favicon-dark.ico` | Exact duplicate of packaging/windows/raven.ico. |
| `docs/ui/images/home/home-dark.png` | Earlier view superseded by direction-home-dark.png. |
| `docs/ui/images/about/about-dark.png` | Earlier view superseded by about-merlin-dark.png. |
| `docs/ui/measurements/ofdm-profile-performance/images/ofdm-profile-dark.png` | Earlier view superseded by ofdm-profile-fec-dark.png. |

With the original commit available, run
`git show 9a6e3a5153b6059c325e3688de888aae4ad32098:ORIGINAL_PATH`
from the checkout root, substituting a path from the table. Redirect to
a fresh file under `local/` and verify its SHA-256 against the inventory.
Recovery of retired artwork requires that Git history or a saved local
copy. Building and reading the current guides require neither.
