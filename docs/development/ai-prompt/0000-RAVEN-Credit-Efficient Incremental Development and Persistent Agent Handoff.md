# RAVEN — Credit-Efficient Incremental Development and Persistent Agent Handoff

## 1. Objective

Implement PDE's **Credit-Efficient Incremental Development and Persistent Handoff** methodology within RAVEN's existing development workflow, Agent Skills, ARC governance, Git tooling, and SW-QA infrastructure.

The objective is to reduce unnecessary AI credit consumption, repeated repository investigation, redundant documentation reads, unnecessary compilation, duplicated tests, and uncontrolled scope expansion.

The resulting workflow must preserve engineering correctness, reproducibility, scientific validation, authorized execution, and reliable continuation across Codex sessions.

This methodology applies to all RAVEN development, including:

- Rust PNM decoding and encoding.
- Downstream and Upstream scientific analysis.
- MERLIN FEC and IUC integration.
- Python/PyO3 bindings.
- Qt/QML desktop development.
- Installation and packaging.
- Documentation and Sphinx.
- CI/CD and SW-QA.

**This is an authorized RAVEN development-workflow implementation task.**

Modify RAVEN only.

Do not modify PDE or MERLIN.

Do not change RAVEN's public APIs, scientific algorithms, runtime dependencies, or application behavior.

Do not change the application version.

Do not push, tag, merge, publish, or release.

---

## 2. Mandatory Initial Discovery

Before implementation:

1. Inspect RAVEN's current Git branch, HEAD, staged changes, unstaged changes, and untracked files.
2. Read the authoritative `AGENTS.md`.
3. Identify the existing RAVEN development-workflow Agent Skill.
4. Review the relevant canonical ARC:
   - `development/architecture.md`
   - `development/requirements.md`
   - `development/checklist.md`
5. Inspect RAVEN's current feature-documentation hierarchy and index.
6. Inspect existing task-planning and handoff conventions.
7. Inspect current Agent Skill recovery instructions.
8. Inspect `tools/git/git-save.sh` and the documented Git workflow.
9. Inspect the existing SW-QA orchestrator at `tools/validation/check.py`.
10. Review focused versus full validation policies.
11. Inspect current Git-save and Git-push validation behavior.
12. Review repository-local ignored artifact conventions.
13. Identify existing patch-preservation mechanisms.
14. Inspect current feature status and evidence-recording conventions.
15. Identify duplicate or inefficient workflow requirements.
16. Produce a short gap assessment before implementation.

### Local PDE reference

Use the existing local PDE checkout in the development VM.

Read the authoritative **Credit-Efficient Incremental Development and Persistent Handoff** policy and relevant supporting skills.

Record the PDE revision used.

Do not clone, fetch, pull, push, or modify PDE.

Do not create a competing development methodology where existing RAVEN infrastructure can be extended.

---

## 3. Bounded Incremental Development

All RAVEN implementation work must proceed through bounded, authorized, dependency-ready checkpoints.

For each checkpoint, the agent must identify:

- Feature identity.
- Canonical ARC requirement and checklist references.
- Authorized source regions.
- Applicable dependency prerequisites.
- Existing implementation to reuse.
- Expected changes.
- Acceptance criteria.
- Required focused tests.
- Required milestone validation.
- Commit authorization.
- Next dependency-ready checkpoint.

### Scope discipline

Restrict implementation to the approved source regions.

Reuse existing code, fixtures, types, interfaces, and verified decisions.

Avoid unnecessary legacy refactoring.

Do not introduce speculative abstractions or replacement implementations.

Do not start unrelated tasks while an authorized checkpoint is incomplete.

### Scope expansion

If completing a checkpoint requires modifying an established interface or expanding source scope, stop the affected work and report:

1. Exact files or interfaces affected.
2. Engineering reason.
3. Compatibility implications.
4. Available alternatives.
5. Recommended action.
6. Additional validation required.

Obtain authorization before expanding the approved scope.

Unrelated implementation may continue only where dependencies and authorization permit.

---

## 4. Progressive Context Discovery

Codex must minimize unnecessary repeated repository reads.

At session initialization or recovery:

1. Read applicable repository instructions.
2. Read the feature index.
3. Read the current feature handoff.
4. Identify the relevant ARC requirement and checklist entries.
5. Inspect the current Git state.
6. Read only the source files, interfaces, and tests needed for the active checkpoint.

Avoid repeatedly reading:

- Entire architecture documents.
- Complete requirements files.
- The complete checklist.
- Unrelated source trees.
- Previously accepted feature documentation.
- Unchanged historical evidence.
- Large test outputs already summarized in validated receipts.

### Context freshness

Previously established findings may be reused when their source revision, affected files, and applicability remain valid.

Broader discovery is required when:

- Architectural contracts change.
- Requirements change.
- Dependencies are unclear.
- Evidence conflicts.
- Scope expands.
- Source fingerprints no longer match.
- Governing records have changed.
- Existing information is insufficient to establish correctness.

Do not substitute stale context for source verification.

**Credit efficiency must never override engineering correctness.**

---

## 5. RAVEN-Specific Scientific Ownership

Respect RAVEN's established architectural boundaries.

### Rust core

Scientific analysis and PNM parsing remain under their existing authoritative Rust owners.

Reuse established:

- Typed PNM measurements.
- Direction-specific analysis.
- Shared DSP implementations.
- Golden fixtures.
- Binary codec infrastructure.
- Scientific regression tests.

Do not create a duplicate scientific implementation to avoid reading or integrating existing code.

### MERLIN integration

MERLIN remains the authoritative simulation owner for the supported Downstream FEC and Upstream IUC workflows.

RAVEN must not implement substitute PHY algorithms merely to reduce integration effort.

Preserve immutable dependency revisions and accepted public contracts.

### Python

The Python API remains a typed interface to existing Rust-backed functionality.

Do not implement Python equivalents of Rust scientific algorithms simply to simplify development.

### Qt/QML

Reuse existing direction-specific workspaces, shared components, application-shell infrastructure, and resource registration.

Avoid unrelated QML reorganizations.

### Documentation

Reuse authoritative scientific documentation and existing generated references.

Do not duplicate equations, API descriptions, or ARC requirements.

---

## 6. Incremental Validation Strategy

Use focused validation during implementation and broader validation at defined acceptance boundaries.

### Focused checkpoint validation

Prefer:

- Targeted Rust unit tests.
- Relevant Cargo package tests.
- Existing scientific golden fixtures.
- Relevant Python unit tests.
- Strict typing and linting for affected Python modules.
- QML tests for changed components.
- Changed-component integration tests.
- Focused documentation and ARC checks.

Avoid repeatedly rebuilding the entire repository when a focused test is sufficient for an intermediate checkpoint.

### Full validation

Execute the established comprehensive SW-QA whenever required by:

- Canonical ARC acceptance.
- Completion of an independently accepted milestone.
- Shared public or internal contract changes.
- Scientific algorithm changes.
- Codec or serialization changes.
- Cross-language integration changes.
- Significant Qt/Rust integration changes.
- Release or packaging acceptance.
- Final implementation handoff.
- Unexpected failures requiring broader regression coverage.

Focused validation does not replace mandatory full validation.

Do not bypass existing checks merely to reduce execution time.

### Validation reuse

Reuse prior successful test evidence only when:

1. The relevant implementation is unchanged.
2. Its dependency inputs remain unchanged.
3. The governing acceptance criteria are unchanged.
4. Existing evidence identifies the tested revision and scope.
5. Current RAVEN policy permits reuse.

When source or dependency changes invalidate evidence, rerun the applicable tests.

Do not invent test results or claim that a previous passing build validates a modified implementation.

---

## 7. Persistent Incremental Change Preservation

Every meaningful implementation checkpoint must be recoverable.

Prefer RAVEN's established Git workflow when commits are authorized.

### Git-first preservation

For an independently completed, validated, and authorized checkpoint:

1. Complete the bounded implementation.
2. Execute required focused and milestone validation.
3. Review the intended diff.
4. Update applicable ARC status and evidence.
5. Use RAVEN's documented Git-save workflow.
6. Verify the resulting full commit SHA and message.
7. Update the persistent handoff.

A verified Git commit is sufficient change preservation when its contents and ordering are recoverable.

Do not create redundant patch files solely to duplicate committed Git changes.

### Patch preservation

When work must be preserved before a Git commit is authorized, or when an interruption requires an explicit recoverable patch, use RAVEN's approved local patch mechanism.

Record:

- Baseline Git SHA or source-state identity.
- Feature and checkpoint identifier.
- Patch location.
- Application order.
- SHA-256.
- Affected files.
- Prerequisite patches.
- Validation performed.
- Known limitations.
- Next actionable step.

Keep private temporary patches under the established ignored project-local location unless repository governance explicitly requires another destination.

Do not include:

- Credentials.
- Customer captures.
- Private measurement data.
- Build outputs.
- Unnecessary binaries.
- Unrelated user changes.

Do not introduce a new patch framework if Git or an existing mechanism already provides equivalent recovery.

### Authorization

Saving a patch does not authorize a Git commit.

Creating a Git commit does not authorize pushing it.

All operations remain subject to the approved scope and RAVEN's documented Git workflow.

---

## 8. Persistent Feature Handoff

Maintain one current, compact handoff for each active feature.

The handoff must belong to the existing subordinate feature documentation hierarchy.

Do not create a new standalone handoff document for every Codex session.

Do not create a separate status registry that competes with canonical ARC.

### Required handoff information

```text
Feature:
ARC requirements:
ARC checklist:
Authorized scope:
Baseline Git SHA:
Current Git SHA:
Current checkpoint:
Checkpoint status:

Completed and verified:
- ...

Partially implemented:
- ...

Preserved commits or patches:
- SHA / path / order / prerequisite

Latest validation:
- Command:
- Result:
- Source revision:

Outstanding blockers:
- ...

Unresolved decisions:
- ...

Next dependency-ready checkpoint:
- ...

Required commands:
- Focused validation:
- Full SW-QA:
- Git-save:

Execution authorization:
- Builds:
- Tests:
- Local commits:
- Push:
- Release:
```

Adapt the template to existing RAVEN conventions.

Do not duplicate complete ARC requirements inside the handoff.

Use canonical links.

### Update policy

Update the handoff after each meaningful checkpoint.

Do not rewrite it after every trivial source edit.

Keep historical acceptance evidence in existing ARC and validation records.

Keep the current handoff short enough for a newly started agent to understand the next action without reading the entire project history.

---

## 9. Agent Recovery and Session Continuity

When a Codex session is interrupted, reset, or replaced, recovery must be deterministic.

### Recovery order

1. Read `AGENTS.md`.
2. Identify the current feature.
3. Read the feature index.
4. Read its latest handoff.
5. Inspect Git HEAD, branch, and working tree.
6. Locate the relevant canonical ARC records.
7. Verify completed checkpoint commits or saved patches.
8. Inspect source-state identities.
9. Review the latest relevant validation evidence.
10. Determine the next incomplete, authorized checkpoint.

### Reconciliation requirements

Before resuming:

- Verify the current source baseline.
- Verify whether the last patch was already applied.
- Verify whether the previous checkpoint was committed.
- Verify whether changes exist but are uncommitted.
- Preserve unrelated working-tree modifications.
- Verify that validation evidence applies to the current source.
- Verify that the next checkpoint is dependency-ready.

Do not restart completed checkpoints unnecessarily.

Do not reapply an existing patch.

Do not assume an interrupted task has made no progress.

Do not silently discard partially implemented changes.

Resume only the next appropriate authorized checkpoint.

---

## 10. Canonical ARC Maintenance

RAVEN's original canonical ARC remains authoritative:

- `development/architecture.md`
- `development/requirements.md`
- `development/checklist.md`

Update ARC when:

- Architecture changes.
- Requirements change.
- Implementation status changes.
- Validation evidence changes.
- Acceptance criteria change.
- Dependencies change.
- Blockers change.
- A checkpoint becomes accepted or deferred.

Do not rewrite unchanged ARC sections after every code increment.

Do not add duplicate checklist entries to represent ordinary implementation steps already covered by an existing task.

### Status terminology

Use explicit distinctions:

- Planned.
- Partially implemented.
- Implemented but unverified.
- Validated.
- Accepted.
- Blocked.
- Deferred.

Mark a checklist task complete only when all applicable acceptance criteria have supporting evidence.

Preserve original requirement identities and historical evidence.

Do not convert historical checklist marks into fresh acceptance without validation.

---

## 11. Execution Authorization

Respect explicit user authorization and established RAVEN project policy.

Do not infer authorization from the existence of an implementation plan.

### Builds and tests

Execute applicable builds and validation only when authorized by the user or project policy.

Where compilation is not authorized, report the limitation and provide the required command.

### Local commits

RAVEN's established implementation workflow requires a verified local commit for independently completed, authorized milestones.

Use:

`tools/git/git-save.sh --commit-msg`

Inspect the documented invocation before using the helper.

Review the complete diff before committing because the helper may stage more files than expected.

Do not commit unrelated user changes.

### External operations

Do not push, tag, deploy, publish packages, modify external repositories, or release without separate authorization.

Preserve any existing RAVEN QA bypass and execution-approval requirements.

---

## 12. Concise Progress Reporting

Routine Codex updates must use a compact engineering format.

### Changed
Report the implementation completed during the current checkpoint.

### Verified
Report actual tests executed, results, and applicable evidence.

### Remaining
Report blockers, outstanding work, and the next checkpoint.

Example:

```text
Changed:
- Added upstream collection input validation.

Verified:
- Relevant Rust unit tests passed.
- Existing CMTS RxMER golden fixture passed.

Remaining:
- Qt adapter validation.
- Full SW-QA at milestone acceptance.
- Verified local commit.
```

Avoid:

- Repeating established architecture summaries.
- Restating full requirement documents.
- Dumping excessive test output.
- Repeated repository-wide discovery.
- Unnecessary subagents.
- Repeated speculative planning.
- Redundant documentation.

Provide detailed explanations when failures, compatibility decisions, architectural changes, or scope expansion require them.

Do not replace meaningful validation evidence with overly brief summaries.

---

## 13. Integration With Existing RAVEN Agent Skills

Identify and extend the current authoritative RAVEN development-workflow guidance.

Review applicable existing owners for:

- General development workflow.
- Coding style.
- ARC governance.
- Git-save and commit-message handling.
- Build validation.
- Scientific and PNM testing.
- Feature documentation.
- Agent recovery.
- Reuse-first development.

Keep the primary Agent Skill concise.

Place detailed procedures, examples, and the handoff template in focused supporting references.

Do not create a new competing skill named for credit efficiency if the established development workflow can own these requirements.

Maintain discoverability through the existing RAVEN Agent Skill index.

Do not modify unrelated Agent Skills.

---

## 14. Feature Documentation Integration

Extend RAVEN's existing developer documentation to describe the workflow.

Document:

- Bounded incremental development.
- Feature checkpoint planning.
- Progressive context discovery.
- Focused validation.
- Full SW-QA acceptance boundaries.
- Git-first preservation.
- Optional patch preservation.
- Compact persistent handoffs.
- Session recovery.
- Authorization.
- Scope-change reporting.
- Concise progress reporting.

Use existing documentation owners.

Do not create parallel architecture, requirements, or checklist files.

Preserve current public Rustdoc and Sphinx API documentation behavior.

---

## 15. Automated Regression Testing

Extend RAVEN's existing workflow and governance tests where justified.

Test applicable:

### Checkpoint and ARC integrity

- Missing checkpoint identifiers.
- Invalid ARC references.
- Incorrect acceptance status.
- Missing required validation evidence.
- Unsupported completion claims.

### Patch preservation

Where patches are used:

- Missing source baseline.
- Invalid SHA-256.
- Incorrect patch order.
- Missing prerequisite patches.
- Duplicate application detection.

### Handoff consistency

- Invalid feature references.
- Stale source identity.
- Missing next checkpoint.
- Invalid validation references.
- Incorrect recovery instructions.
- Unclear execution authorization.

### Git and workflow preservation

- Correct use of the existing Git-save helper.
- No duplicate mandatory commit mechanisms.
- No unintended change to Git-push validation.
- Preserved mandatory SW-QA execution.
- No accidental inclusion of ignored local artifacts.

### Resource efficiency

Validate actual workflow behavior where practical.

Do not claim measured token savings without real usage evidence.

Do not estimate AI credit consumption using unsupported formulas.

Avoid adding an expensive or fragile monitoring framework solely to measure development efficiency.

Use lightweight deterministic fixtures.

---

## 16. SW-QA Integration

Use RAVEN's existing authoritative validation infrastructure:

`tools/validation/check.py`

Do not create another orchestrator.

The workflow should distinguish:

1. Focused checkpoint validation.
2. Milestone acceptance validation.
3. Full repository SW-QA.
4. Release-candidate validation.

Maintain the established mandatory full gates.

Do not make full SW-QA optional merely because an agent has already run focused tests.

Where the existing validation system already supports changed-component selection, reuse it.

Do not duplicate test-selection logic.

Preserve source-aware invalidation of previous test evidence.

---

## 17. Implementation Scope

This task is primarily a development-process and governance integration.

Authorized changes may include:

- Existing development Agent Skills.
- Supporting workflow references.
- Existing feature-documentation templates.
- Relevant developer documentation.
- ARC requirements and checklist records.
- Lightweight workflow validation tests.
- Existing QA integration where a concrete gap is identified.

Do not modify:

- Runtime scientific algorithms.
- PNM parsing or encoding.
- MERLIN integration.
- Public Rust or Python API contracts.
- Qt/QML runtime behavior.
- Python ABI.
- Cargo dependencies.
- Runtime dependency versions.
- Native packaging behavior.
- Application version.
- Unrelated historical records.

Any required source-code change outside the approved workflow/tooling scope must be reported before expansion.

---

## 18. Mandatory Implementation Sequence

Execute in the following order:

1. Inspect current RAVEN Git state.
2. Read authoritative repository instructions.
3. Read applicable local PDE workflow guidance.
4. Identify existing RAVEN Agent Skill owners.
5. Identify canonical ARC requirements.
6. Inspect existing feature documentation and handoff conventions.
7. Inspect Git-save and patch-preservation mechanisms.
8. Inspect the existing SW-QA and incremental validation infrastructure.
9. Identify duplicated or missing workflow responsibilities.
10. Produce a bounded gap assessment.
11. Extend the authoritative RAVEN development workflow.
12. Define progressive context-discovery requirements.
13. Define bounded checkpoint execution.
14. Integrate Git-first preservation and optional patch recovery.
15. Define compact feature handoff requirements.
16. Define deterministic agent recovery.
17. Define focused/full QA boundaries.
18. Clarify execution authorization.
19. Establish concise progress reporting.
20. Add or update supporting feature documentation.
21. Add targeted deterministic workflow tests.
22. Update existing skill references and indexes.
23. Update canonical ARC.
24. Execute focused validation.
25. Execute applicable full SW-QA.
26. Review the complete Git diff.
27. Confirm no runtime/API/scientific changes.
28. Create and verify the mandatory local Git commit.

Do not perform unrelated refactoring.

---

## 19. Mandatory Validation

Execute applicable existing RAVEN validation, including:

- Agent Skill validation.
- Documentation link checks.
- ARC traceability validation.
- Workflow regression tests.
- Git tooling tests.
- Python tooling linting and typing.
- Shell validation, where applicable.
- SW-QA integration tests.
- Repository hygiene.
- Full SW-QA as required by the governing checklist.

Record:

- Actual commands.
- Exit codes.
- Test results.
- Validation scope.
- Source revision.
- Known limitations.
- Unexecuted checks.
- Any observed workflow performance changes.

Do not claim improved AI credit usage without measurement evidence.

Do not weaken existing scientific, codec, Qt/QML, or Python validation.

---

## 20. Canonical ARC Governance

Update:

- `development/architecture.md`
- `development/requirements.md`
- `development/checklist.md`

Reuse existing workflow governance where possible.

Add stable requirement identities only if materially new obligations are not covered by existing ones.

Suggested task identity, subject to existing ARC ownership:

**DEV-WORKFLOW-01 — Credit-Efficient Incremental Development and Persistent Handoff**

Acceptance criteria:

- Bounded authorized checkpoints.
- Progressive source and context discovery.
- Reuse-first implementation.
- Focused validation.
- Preserved full SW-QA.
- Git-first checkpoint preservation.
- Optional recoverable patch support.
- Compact handoff in existing feature documentation.
- Reliable session recovery.
- Explicit scope expansion authorization.
- Concise progress reporting.
- Targeted regression tests.
- Executed validation evidence.
- Verified local Git commit.

Maintain bidirectional traceability.

Preserve historical ARC evidence.

Do not reopen completed RAVEN-P1 through RAVEN-P7 milestones.

Do not close unrelated deferred tasks.

---

## 21. Mandatory Local Git Commit

This task explicitly authorizes one local commit after successful implementation and required validation.

Inspect the documented RAVEN Git-save workflow.

Use the existing helper:

`tools/git/git-save.sh --commit-msg`

Verify the actual command syntax before execution.

Suggested commit message:

**Feature: Establish credit-efficient incremental development workflow**

Before committing:

1. Review all staged and unstaged files.
2. Identify unrelated user work.
3. Confirm the changed-file scope is authorized.
4. Confirm historical records are preserved.
5. Confirm no runtime or scientific behavior changed.
6. Confirm no public API changes occurred.
7. Confirm applicable validation passed.
8. Confirm no unintended generated artifacts are included.

After committing:

- Verify the full commit SHA.
- Verify the exact commit message.
- Verify committed files.
- Verify the final working-tree state.

Do not consider the task complete without the verified local commit.

Do not push, tag, merge, deploy, publish, or release.

---

## 22. Required Completion Report

Provide:

1. Executive summary.
2. Starting RAVEN revision.
3. PDE revision consulted.
4. Existing workflow assessment.
5. Identified inefficiencies and gaps.
6. Authoritative Agent Skill changes.
7. Bounded checkpoint methodology.
8. Progressive context-discovery behavior.
9. Focused/full validation boundaries.
10. Git-first preservation decisions.
11. Optional patch-preservation mechanism.
12. Persistent handoff format and location.
13. Agent recovery procedure.
14. Execution authorization handling.
15. Progress-reporting requirements.
16. Feature documentation changes.
17. SW-QA integration.
18. Automated regression tests.
19. Executed validation evidence.
20. ARC governance updates.
21. Historical preservation assessment.
22. Outstanding limitations.
23. Full verified Git commit SHA.
24. Exact commit message.
25. Final Git working-tree status.

Distinguish implemented functionality from policy-only guidance, existing behavior, deferred work, and unverified claims.

---

# Final Acceptance Criteria

The task is complete only when:

- RAVEN's existing development workflow incorporates bounded checkpoint execution.
- Agents use progressive context discovery rather than repeatedly reading the full repository.
- Existing implementations and accepted decisions are reused.
- Focused tests are used appropriately during development.
- Mandatory full SW-QA remains enforced at acceptance boundaries.
- Independently completed authorized checkpoints are preserved through Git.
- Uncommitted work can be recovered through an approved patch mechanism when needed.
- One current handoff is maintained within each active feature's existing documentation.
- Agent recovery verifies Git state, source identity, patches, ARC, and evidence before resuming.
- Scope expansion requires authorization.
- Execution permissions remain explicit.
- Routine progress reports use Changed / Verified / Remaining.
- No competing Agent Skills, ARC registers, or QA frameworks are created.
- Applicable regression tests pass.
- Canonical ARC and feature documentation are updated.
- Historical validation evidence is preserved.
- No public API or scientific behavior changes occur.
- No dependency modernization occurs.
- RAVEN's application version is unchanged.
- A verified local Git commit exists.
- No push, tag, merge, deployment, or release occurs.

# Governing Principle

**RAVEN development agents shall minimize unnecessary credit consumption and duplicated engineering work through bounded checkpoints, progressive context discovery, focused validation, persistent Git-backed state, and compact handoffs.**

Efficiency must never come at the expense of scientific correctness, reproducibility, authorization, or mandatory quality assurance.