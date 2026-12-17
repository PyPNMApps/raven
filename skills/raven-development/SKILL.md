---
name: raven-development
description: Maintain RAVEN's original Architecture–Requirements–Checklist governance and traceability for additions, changes and removals; review copied components, dependency updates and their provenance.
---

# RAVEN development references

## Start or resume one checkpoint

Apply [incremental development and recovery](references/incremental-development.md)
for every active feature. Read its current handoff, verify Git and ARC, then
work the next authorized step. Report Changed / Verified / Remaining.
Preserve required full validation and separate publication authority.

## Mandatory original ARC

Use the original [architecture](../../development/architecture.md),
[requirements](../../development/requirements.md) and
[checklist](../../development/checklist.md), now tracked at their established paths.
Follow Architecture → Requirements → Checklist → Implementation → Tests →
Validation Evidence for every addition, modification or deletion. Update these
three originals even for tooling/documentation work; never create a parallel
feature architecture, requirements baseline or implementation checklist.

Read the [ARC record/validator guide](../../docs/development/arc.md) before edits.
Keep existing IDs and explicit anchors. Compatible changes append what/why to
Changes. Incompatible changes retain the original record with Superseded and a
replacement; Deprecated/Removed records retain dispositions and history. Keep
architecture ↔ requirement ↔ task relations reciprocal, dependencies acyclic and
code/test/evidence paths portable. Complete requires successful task-bound JSON
evidence with current code/test fingerprints; a test file alone is not a run.
Deferred records must explain what remains and cannot be accepted as Complete.

For documentation changes, follow the [audience and ownership guide](../../docs/development/documentation.md).
It distinguishes current implementation guides from dated reviews and protected
evidence without replacing the original ARC.
When authoring, revising, reviewing or publishing equations, apply its
[mathematical documentation review](../../docs/development/documentation.md#review-mathematical-notation).
Record the numerical owner and the actual publishing renderer used for inspection.

The lead owns canonical edits and acceptance. Specialists/subagents report the
applicable architecture sections, requirement/task IDs, implementation paths,
executed/unexecuted checks, evidence, retired/replacement records and unfinished
work. Do not race edits to the originals. This rule does not itself authorize
delegation, commits, pushes, credentials, providers or releases.

The protected pre-ARC narratives and check marks remain historical assertions;
ARC-02 tracks retrospective per-feature linkage/evidence backfill. Do not certify
old marks by bulk migration or hide unverified history. Existing feature plans
are supporting design/evidence, not competing canonical ARC.

Run the read-only gate and its regressions from the loaded checkout root:

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
python3 tools/development/arc.py --check-changes &&
python3 -B -m unittest discover -s tools/ci -p 'test_arc.py'
```

The validator checks original Markdown, Git history, current code/test links and
evidence. It has no second tracking database or cross-repository dependency.
Keep scientific algorithms, Rust/Python parity, provenance and DOCSIS authority
with their existing owners. This governance task does not modify PDE.

## Subordinate feature documentation

Every substantive feature has one technical documentation owner under the
existing developer hierarchy, normally `docs/development/features/<topic>/`.
Extend an existing owner rather than creating another design for the same work.
Record purpose, ownership, public contracts, compatibility, limits, evidence,
known gaps and history; link user documentation instead of duplicating it.

Declare `Feature documentation:` in the relevant original ARC records. The
feature document links back to every declaring ARC ID and names `Index:` and
`User documentation:` with local Markdown links; both destinations link back to
the feature. For internal-only work, use `User documentation: Not applicable:`
with a specific reason. The existing ARC validator checks these reciprocal links
only for enrolled records. No second requirements/checklist/status baseline or
PDE tooling dependency is introduced. Historical feature enrollment remains
explicit work, not an automatic completion claim.

## Coding and QA acceptance

Keep historical acceptance distinct from later extensions: the initial unified
Python decoder excluded a general encoder; REQ-CODEC-01 separately authorizes
the subsequent codec. Reopen affected source-bound tasks, preserve earlier
attestations and append current revalidation rather than rewriting history.
Core/Python/CLI codec coverage, performance infrastructure and prepared native
packaging each need their own evidence. A configured workflow is not an executed
Windows/macOS installation, and a local run is not hosted CI or publication.

Apply the existing [coding-style](../coding-style/SKILL.md) owner to every code
change, including specialist work. Its Python/Rust rules and mandatory SW-QA are
not optional acceptance advice. Reuse the central runner and [documented scope](../../docs/development/python-qa.md);
keep static, installed-wheel and parity evidence distinct. A missing tool or
required failure blocks acceptance. Preserve source-bound receipts, existing
Rust/Qt checks, docs-only routing and single-writer cancellation behavior.

For changes to tools, setup, builds, tests, benchmarks or diagnostics that write
inside the checkout, apply the [Git workflow skill](../raven-release/SKILL.md)
and verify its generated-output criteria before accepting the change.

## External source and dependency updates

Apply the [third-party integration procedure](references/third-party-integration.md)
when copying an upstream file, changing an adapted tool, updating a dependency,
or packaging its resources or notices. It identifies the RAVEN owner, update
steps and tests for each kind of change. This includes same-organization imports.

## Preserved technical references

Use root AGENTS.md and the current implementation as the active project contract.
Qt Quick/QML is now the sole desktop UI; the original web stack and its
packaging instructions below are superseded. Consult the original design only
for still-applicable requirements of the feature being worked on:

- [Bootstrap guide](references/bootstrap-guide.md): product requirements,
  Rust/UI ownership, file sessions, retrieval, scientific processing and packaging.
- [PyPNM source map](references/pypnm-source-map.md): historical read-only source
  investigation pinned to commit 82bbf79fe04a0b5e766dc3eb4d5ca2004008bca9.

These are historical references, not instructions to implement the entire project
when this skill loads. Verify source paths and behavior before reuse. Current user
choices supersede the original bootstrap, including authorization to use clear
versioned OSSI text extracts. Do not claim rendered-PDF or latest-issue verification.

Use the canonical coding-style, docsis-cm-ossi-3-1-i27 and docsis-cm-ossi-4-0-i13 skills for their
respective work; their guidance is not duplicated here. Track current support in
docs/reference/formats.md and APIs in docs/development/rust.md. Keep only supporting
local plans/private evidence ignored; the original ARC and these references remain
available in fresh clones.

Archive checksums and consolidation provenance are in
[references/source-provenance.json](references/source-provenance.json).

Current evidence location: `development/specs/` (ignored, local-only). Original
bootstrap references use `specs/`; resolve those historical paths to the current
location. Do not recreate the former root directory.

The two versioned OSSI skills use one [PNM evidence workflow](references/pnm-evidence-workflow.md)
and [record template](references/evidence-record.json). The former generic
`docsis-31-ossi` and `docsis-40-ossi` scaffolds have been consolidated into them.
Names and checksums in the original bootstrap/provenance are historical records.

The RAVEN rebrand retains this skill name for historical bootstrap/source links.
Use `raven-release` for current product release operations; see
[the migration guide](../../docs/history/raven-rebranding.md).

Before selecting platform dependencies, Python tools, CI targets or release baselines, consult the [RAVEN lifecycle policy](../../platform-support.json) and its [adoption and acceptance procedure](../../docs/development/features/platform-support/design.md). Record any change to supported versions in the original ARC and test package declarations against the policy.

For new or changed languages, SDKs, build tools or QA tools, apply the [toolchain lifecycle review](../../docs/development/features/toolchain-lifecycle/design.md). Record minimum, development, release and actually tested versions separately. Ordinary setup consumes existing pins. Changes to supported versions need a separately authorized compatibility review.

For new or materially changed features apply the [footprint template](../../docs/development/templates/arc-software-resource-footprint.md) at planning time. Record owners, comparison baseline, evidence classes, applicability and verification plans beside the indexed feature design. Update affected rows at implementation and hand off candidate observations through the canonical checklist.
