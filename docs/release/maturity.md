# Release maturity

RAVEN's product maturity follows the policy confirmed on 2026-12-04:

| Product version | Maturity |
| --- | --- |
| Below `1.0.0` | In development |
| `1.0.0` and later | Stable |

Use **development** and **stable** for these stages. “Legacy” does not mean
stable and is not assigned automatically at a version threshold.

The next minor release from `0.6.1` is `0.7.0`, which remains a development
version. Reaching `1.0.0` is an intentional stable milestone, with the existing
scientific, native-platform, packaging and installed-lifecycle acceptance gates.
A version number alone does not establish unexecuted platform support.

Product maturity and GitHub publication state are separate. A complete passing
`0.x` release can retain the existing normal/latest publication behavior while
being labeled under development. Partial platform releases remain prereleases
and are never selected as latest. This policy does not change those delivery
rules or weaken required checks.

Canonical ownership: [ARCH-DELIVERY](../../development/architecture.md#arc-arch-delivery),
[REQ-RELEASE-01](../../development/requirements.md#arc-req-release-01) and
[RELEASE-01](../../development/checklist.md#arc-release-01).
See [versioning](versioning.md) for bump commands and
[release preparation](../development/releasing.md) for publication gates.
