# Documentation ownership and placement

[Developer guide](README.md) · [Documentation index](../README.md) ·
[Review and migration map](documentation-review.md)

## Choose the audience and owner

| Primary responsibility | Location |
| --- | --- |
| Install, update or remove by OS | `docs/install/` |
| Use a workspace/control; see actual screenshots | `docs/ui/`, grouped by measurement |
| Run the CLI; inspect complete exported examples | `docs/cli/` |
| Interpret formats, APIs, schemas, units or math | `docs/reference/` |
| Change a component or follow a contributor workflow | `docs/development/` |
| Prepare delivery, packages, versions or release text | `docs/release/` |
| Read a dated investigation or migration record | `docs/history/`, or an explicitly indexed original evidence directory |

Choose the primary responsibility when a guide serves more than one audience.
Link the existing owner instead of copying its calculations, commands or policy.
User controls and developer ownership are complementary guides, not duplicates.
Publication templates deliberately carry self-contained installation text.

## Keep governance and evidence distinct

The only ARC is the original root
[architecture](../../development/architecture.md),
[requirements](../../development/requirements.md) and
[checklist](../../development/checklist.md). Follow the [ARC guide](arc.md);
this page and feature design docs do not create replacement baselines.

Current MERLIN implementation guides and pinned historical review/migration
records have different roles. The [history catalog](../history/README.md)
explains both without moving evidence. Preserve source-bound JSON, scientific
outcomes, vectors, schemas, provenance and actual screenshots. A similar filename
or matching JSON body is insufficient reason to delete a record with a different
task identity. Keep private working evidence explicitly local and unavailable
in clones; do not make it a live public documentation link.

## Make small, justified moves

Inspect content and inbound Markdown, HTML, code, skill and ARC references first.
Record the original/proposed paths, audience, reason and freshness constraints in
a supporting migration map. Keep top-level user-facing directories stable.
Source-bound guides often benefit more from an index than a move.

For a useful move, update active consumers and retain a small old-URL page with
its original section anchors. Put substantive content in one authoritative
destination. Leave protected ARC history untouched; compatibility pages let its
older links continue to resolve. Append historical context instead of silently
rewriting old findings to look current.

## Validate navigation and freshness

Every guide should be discoverable through an audience/topic index. Add new
guides to the relevant index, and keep top-level indexes linked from docs/README.
Documentation tests check local links and fragments, HTML image targets,
index reachability, preserved section URLs and separate MERLIN receipt identity.
Known release-template tokens are checked as template destinations, without
network requests or execution of install examples.

Run the existing ARC and changed-document checks, validate affected skills
through canonical and discovery paths, and run applicable tooling tests. Refresh
an evidence fingerprint only after its relevant checks pass; preserve the
previous attestation and scope. Use the documented Git helper for an authorized
local commit and verify its actual SHA/message. A commit request is separate
from push, tag, merge or publication authorization.
