# Original ARC governance

RAVEN's authoritative Architecture–Requirements–Checklist records remain at
their established locations:

- [Architecture](../../development/architecture.md)
- [Requirements](../../development/requirements.md)
- [Implementation checklist](../../development/checklist.md)

The three originals are tracked. Other `development/` notes, specifications and
private evidence remain ignored. Feature format/math/UI/API/AI documents may
elaborate their canonical IDs; they must not replace any ARC component. No PDE,
MERLIN or other checkout is required by the governance tools.

## Lifecycle and ownership

Every addition, modification or removal follows Architecture → Requirements →
Checklist → Implementation → Tests → Validation Evidence. Inspect the existing
code/scientific owner first. Extend its architecture and testable contract, then
its implementation/acceptance task before changing behavior. All three originals
must change in the same work. Do not duplicate algorithms, parsers or numerical
results merely to satisfy a process. Rust/MERLIN retain scientific authority;
Python and Qt retain their existing adapter/presentation boundaries.

The integration lead owns canonical edits and checklist acceptance. Specialists
report architecture sections, requirement/task IDs, code changes, executed and
unexecuted tests, evidence, superseded/deprecated records and remaining work.
Only one agent edits the originals at a time. These roles do not authorize agent
spawning, commits, pushes, provider calls or publication.

## History and initial enrollment

Each original retains its complete pre-governance bytes inside one visibly
historical, collapsed region. Its SHA-256 prevents accidental rewriting, and Git
comparison rejects rewriting even if somebody also changes the embedded digest.
The old wording includes superseded 50 MB/draft-first/separate-CLI policies;
their explicit Superseded records point to current established contracts.
Accepted governed IDs and anchors cannot disappear from later revisions.

Historical marks are **not** new test acceptance. ARC-02 explicitly defers the
retrospective ownership/evidence review of 209 older checklist entries and
supporting feature plans. Their bytes are retained, not silently discarded or
declared newly verified. Legacy/private links in that protected region may be
unavailable in a fresh clone; they cannot serve as active acceptance evidence.
All active links and anchors are checked. New ungoverned checkbox/ID headings
outside the protected history are rejected.

## Record format

Records use ordinary Markdown in the original files, with stable explicit
anchors and named fields. For example, a requirement in `requirements.md`:

```markdown
<a id="arc-req-example-01"></a>
## REQ-EXAMPLE-01 — Bounded operation

Status: Active
Contract: RAVEN MUST reject inputs beyond the stated resource budget.
Architecture: [ARCH-EXAMPLE](architecture.md#arc-arch-example)
Tasks: [EXAMPLE-01](checklist.md#arc-example-01)
Changes: 2026-12-02 — Add the existing owner's bounded-input contract.
```

Architecture records name the owner/code and reciprocal `Requirements` links.
Checklist records name `Acceptance`, reciprocal `Requirements`, `Architecture`,
`Depends on`, `Code`, `Tests`, `Evidence` and `Changes`. Use `None` for absent
optional fields. Explicit ID links must target the original record's document
and anchor. Code/test links can name existing owner directories while planning;
Complete tasks require actual tests and task-bound successful evidence.

Architecture statuses: Active, Deprecated, Superseded, Removed. Requirements add
Deferred. Tasks use Planned, In progress, Deferred, Complete and retired states.
Deferred/retired records require `Disposition`; Superseded additionally requires
`Replaced by` to the retained successor record of the same kind. Active
requirements must point to a task, including a properly explained Deferred task.
Complete tasks cannot depend on unfinished tasks. Dependencies/replacements
cannot cycle; active work cannot depend on retired records.

Compatible modifications retain IDs/anchors and append what changed and why to
`Changes`, preserving earlier entries. Incompatible replacements retain the old
contract as Superseded and add its successor. Deletions retain a Removed or
Deprecated record with its rationale and replacement/disposition. If a source
file is deleted, record repo-relative backtick paths in `Removed files`; keep
tests and JSON evidence listing those `removed_files`. Do not leave dangling
current code links or remove the old ARC ID to make a check pass.

## Feature documentation ownership

Substantial new features declare `Feature documentation:` in their original
architecture, requirement and task records, pointing to one subordinate technical
owner in the existing developer hierarchy. That document explains the design and
links each declaring original ARC ID, without becoming a status baseline.

It names `Index:` and `User documentation:` using local Markdown links. Both
linked documents must link back to the technical owner. An internal-only feature
may instead state `User documentation: Not applicable:` with a substantive
reason. The existing validator checks the declaration, exact ARC back-links,
index and guide reciprocity. Records without this optional enrollment retain
their historical disposition; this check does not silently certify old features.
See the [Python PNM API example](features/python-pnm-api/design.md).

## Evidence and verification

`Evidence` links to local validation JSON, reusing the existing maintenance and
environment formats. A completed task's JSON identifies its exact `task`, zero
`failed` checks (top-level or under `tests`) and `source_sha256` fingerprints,
or the existing `files[].local/local_sha256` form. At least one fingerprint must
bind the task's code/tests, and all recorded hashes must match current files.
Describe commands, outcomes, platform/scope limitations and unexecuted checks.
Evidence is an explicit attestation: the validator verifies structure, links,
identity, positive executed-check counts and freshness, not whether a scientific conclusion or hosted
claim is true. Review those using their existing owners and actual run records.

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
python3 tools/development/arc.py --check-changes &&
python3 -B -m unittest discover -s tools/ci -p 'test_arc.py' -v
```

The [validator](../../tools/development/arc.py) reads the original Markdown and
Git, with no state database, network, auto-repair or cross-repository dependency.
`--base-ref REF` selects an immutable comparison point; locally it defaults to
origin/master when available, otherwise HEAD, including committed, staged,
unstaged and untracked work relative to that point. Required pre-push/CI gates use
`--check-changes`: every changed file must have an updated task owner and all
three originals must be updated. CI fetches history and compares the PR base or
push's previous commit; first tags/manual runs use the parent commit. An initial
enrollment is permitted only when all three paths are absent from the old Git
baseline. Once enrolled, dropping a component/ID/anchor or editing protected
history fails. Unknown/unavailable baselines fail rather than weakening checks.

The combined release helper appends a dated candidate note to the existing
ARCH-DELIVERY, REQ-RELEASE-01 and In progress RELEASE-01 records before running
the unchanged candidate checks. Those notes are staged with version metadata.
They do not mark publication/installed acceptance complete or update scientific
requirements. Governance evidence fingerprints implementation/tests; live ARC
state is checked directly and protected separately by history/Git comparison.

The existing `tools/ci` test discovery runs the
[regressions](../../tools/ci/test_arc.py). They cover missing owners/links,
orphan active requirements, stale/failed/missing evidence, deprecation/removal,
explicit supersession, history deletions, change reasons and dependency cycles.
The [governance validation record](arc-validation.json) distinguishes this local
tooling work from scientific, Qt, packaging and hosted-platform acceptance.

## Historical evidence storage

Keep the current successful receipt in each completed task's Evidence
field. The validator still reads that standalone file and checks its
source and test fingerprints against this checkout. Keep superseded
receipts with independent guide links, code references or fingerprint
consumers at their original locations.

A task's Archived evidence links identify immutable batches of older
receipts and the number belonging to that task. Each batch is a JSON
document named for the SHA-256 of its LF bytes. It stores the original
repository path, checklist label, digest and ordered record. The
source_sha256 array indexes shared path and digest pairs in the sources
table. Expand those indices before interpreting the receipt. Original
Git bytes use UTF-8, two-space indentation and one trailing newline.
The validator checks each reconstruction, task membership, counts and
references to archived predecessors. Historical hashes describe the
original sources. They confer no new acceptance.

Use the [history reader](../../tools/development/evidence_history.py) with
the linked batch as its argument to list original paths. Add
`--show ORIGINAL_PATH` to print one verified receipt. Redirect output to
a new file under `local/evidence/superseded/` for comparison. This works
in a shallow checkout without network access. With history available,
compare against `git show REVISION:ORIGINAL_PATH` before the move.

For a reviewed migration, prepare a local JSON object mapping each
historical path to its task and original link label as a two-element
array. Run the reader with `--pack MANIFEST` into a new local file.
Review the contents, compare every reconstruction with Git and record
its checksum before replacing the corresponding Historical evidence
links with a counted link in Archived evidence. Add new batches separately.
Keep every old batch link and append the reason to each affected task.
See the [storage policy](documentation.md#store-development-output).
