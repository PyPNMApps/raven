# Platform and runtime lifecycle

Index: [Developer guide](../../README.md)
User documentation: [Development installation](../../../install/development.md)
Architecture: [Delivery](../../../../development/architecture.md#arc-arch-delivery)
Requirements: [Native platforms](../../../../development/requirements.md#arc-req-platforms-01), [Standalone wheels](../../../../development/requirements.md#arc-req-codec-04)
Tasks: [Platform adoption](../../../../development/checklist.md#arc-platform-01)

## Selecting an environment

The [machine-readable policy](../../../../platform-support.json) is authoritative for RAVEN. Its minimum is also the recommended development and Linux package build baseline. From December 7, 2026 use Ubuntu 24.04 or 26.04. Development accepts x86_64 and aarch64. Linux release artifacts target x86_64. The Rust desktop and CLI do not require a Python runtime to use. The optional wheel and Python development tools use conventional CPython 3.12 through 3.14. Existing Windows x64 and macOS Intel and Apple Silicon targets retain their own native gates.

| State | Meaning |
| --- | --- |
| MINIMUM_BASELINE | Oldest supported and recommended environment |
| SUPPORTED | Admitted for development and validation |
| DEPRECATED | Still admitted under an expressly documented retirement schedule |
| RETIRED | Outside active compatibility, provisioning and release maintenance |
| EXPERIMENTAL | Limited opt-in evaluation with a stated scope |
| NOT_VALIDATED | Unassessed version. Requires review before admission |

Outside the development exception below, only the baseline and explicitly supported versions are admitted. A newer OS or interpreter does not qualify by version ordering. Historical RAVEN policy included Ubuntu 22.04 and cp310 wheels. Ubuntu through 22.04 and Python through 3.11 retired from RAVEN on the effective date. Published artifacts retain their original support statements. Canonical's dates are independent. [Ubuntu release lifecycle](https://ubuntu.com/about/release-cycle)

## Installation and migration

### What changed on December 7, 2026

| Previous RAVEN behavior | Current owner and obligation |
| --- | --- |
| The development installer admitted Ubuntu 22.04 and 24.04 while native CI also tested 26.04. | The [installer](../../../../scripts/install-development.sh) checks the [policy reader](../../../../scripts/platform_support.py) before provisioning. The CI regression compares both native matrices with the same policy. |
| Linux releases built on Ubuntu 22.04 and declared a glibc 2.35 minimum. | The [package builder](../../../../scripts/release/build.py) requires the minimum x64 Ubuntu host. The [DEB definition](../../../../scripts/release/linux.py) reads the libc floor from the policy. |
| Python metadata, the Rust extension and the wheel checks targeted CPython 3.10. | The [binding metadata](../../../../bindings/python/pyproject.toml) and [Rust binding](../../../../bindings/python/Cargo.toml) declare the supported range and stable ABI. The [policy tests](../../../../tools/ci/test_platform_support.py) check both declarations, the static-analysis targets and the wheel test matrix. |

On the same date the existing [development](../../../../skills/raven-development/SKILL.md), [coding](../../../../skills/coding-style/SKILL.md) and [release](../../../../skills/raven-release/SKILL.md) skills adopted this policy for provisioning, interpreter selection and artifact acceptance. The canonical platform and codec requirements retain their earlier decisions and record this change.

### Migrating a checkout

On a retired host, use a supported Ubuntu installation or VM. The development installer checks the distribution, version, architecture and Python before apt or filesystem changes. Use a supported interpreter on PATH. To migrate an existing checkout, move the old ignored `local/python-qa` environment aside, then run `python3.12 tools/validation/python_qa.py --setup`. This recreates the pinned tools locally and preserves the OS interpreter. The checkout-local Rust channel and Qt SDK pins continue to govern native development.

## Acceptance and adoption

Build Ubuntu DEBs on the minimum x64 producer. The libc6 dependency floor corresponds to Noble's glibc 2.39. Before publishing, install and exercise the **same packages** on both Ubuntu releases. Test a single cp312 stable-ABI wheel on later supported interpreters. The manual Python workflow builds native wheels independently of the desktop. Record the tested artifacts, environment, commands and outcomes separately from supported status. Hosted runner names come from the [GitHub runner inventory](https://github.com/actions/runner-images).

RAVEN adopted the supplied policy directly at the pre-change repository revision `e06412cc5da9daff883abed9081398c50e7a48dd`. This checkout has no installed PDE revision manifest for this policy. For later adoption, compare the proposed revision, review installer checks, native dependencies, CI and package declarations, update the canonical ARC and existing skills, then run the policy regressions, full QA and representative installations. Preserve old receipts and separately record pending platform acceptance.

The installer rejects Ubuntu 22.04 by default. Only a dated, machine-bound development approval outside the checkout can admit the migrated VM. Release and Python baselines remain unchanged. A proposed exception requires an explicit RAVEN approval naming the version, scope, rationale, owner, compatibility obligations, tests, effective and review dates and retirement condition. Keep the shared policy free of VM-specific approvals. Record a reviewed VM exception outside the checkout with `project` set to `raven`, its `family`, exact `version`, `scope`, `approved_by`, `owner`, `justification`, `compatibility_obligations`, `validation`, `retirement_condition`, and ISO dates `effective` and `review`. The installer recognizes Ubuntu scope `development`. Python tooling recognizes `python-qa`. Admission ends after the review date. Release producers, deployment targets and wheel metadata continue to use the baseline. Record approval and its validation under the original ARC before enabling an exception.

## Local adoption evidence

The Noble x86_64 development check found every declared apt package, the pinned Rust 1.85.1 toolchain and the isolated Python tools. Resolute resolved the development package list, and its system CPython 3.14 ran Ruff and strict mypy. Qt remains pinned to 6.8.3.

One Ubuntu 24.04 wheel passed eleven capture decode and byte-exact re-encode cases on each of CPython 3.12, 3.13 and 3.14. The [validation record](validation.json) identifies the artifacts by SHA-256 and records installed Linux package checks separately from hosted release acceptance.
