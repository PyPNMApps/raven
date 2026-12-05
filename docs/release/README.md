# Release documentation

[Documentation index](../README.md) · [Developer guide](../development/README.md) ·
[Install or remove RAVEN](../install/README.md)

These documents describe delivery contracts and contributor procedures.
Use a published release's actual assets and OS install guide for installation.

## Policy and workflow

- [Maturity: development below 1.0, stable from 1.0](maturity.md)
- [Version ownership and bump commands](versioning.md)
- [Release preparation and recovery](../development/releasing.md)
- [Native packaging, budgets and installer contracts](packaging.md)
- [CI ordering and platform validation](../development/ci.md)
- [Ubuntu package troubleshooting](ubuntu-deb-testing.md) — current manual-only
  scope plus explicitly historical successful tags

## Publication templates

- [Complete release](release-notes.md)
- [Partial release](partial-notes.md)
- [Manual Ubuntu-only troubleshooting build](ubuntu-deb-notes.md)

The publisher consumes these templates; `{{TAG}}`, `{{SOURCE_URL}}` and other
tokens are substituted during rendering. Template links are validated against
their local source destinations without treating placeholders as real paths.
Self-contained install instructions are intentional publication content, not
an accidental copy of the OS guide to remove during a docs refactor.

Historical CI investigations remain labeled in the [CI guide](../development/ci.md);
[earlier migration records](../history/README.md) are not current install policy.
No documentation reorganization changes packaging or publication behavior.
