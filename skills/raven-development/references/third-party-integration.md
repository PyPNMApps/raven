# Reviewing an external component in RAVEN

Start with the consuming component, its manifest and its existing provenance record.
Apply the same review when RAVEN and the upstream project share a maintainer.

## Choose the source boundary

- **Linked dependency.** Keep a Cargo-managed component in Cargo. For MERLIN, review
  the [viewer manifest](../../../apps/viewer/Cargo.toml), both Cargo lockfiles,
  [bundled revision and notices](../../../LICENSES/merlin/SOURCE.txt) and the
  [project-owned simulation adapters](../../../apps/viewer/src/simulation).
  MERLIN owns its FEC and DSP implementation.
- **Direct import.** Give each upstream its own identifiable directory. A dedicated
  resource or fixture directory is appropriate, as with the [PyPNM QAM tables](../../../crates/core/resources/qam-table/README.md).
  For new vendored source without an existing owner, use `third-party/<upstream>/`
  and preserve meaningful upstream paths. Keep adapters in the consuming project
  module and generated files in build output.
- **Adapted source.** Keep original attribution and record RAVEN's changes relative
  to the imported revision. For an existing tool with callers, such as the
  [MAC sanitizer](../../../tools/security/README.md) or [disk cleaner](../../../docs/development/disk-cleanup.md),
  document its upstream and entry point before considering a move.

## Import or update

1. Identify the authoritative upstream URL, exact release or commit, source paths,
   consumers and compatibility constraints. Inspect the existing dependency,
   local modifications and tests before selecting what to import.
2. In the existing manifest or component README record the import date, upstream
   and local paths, purpose, applicable license, original holders, file-specific
   terms, modifications and repeatable update steps. Retain required LICENSE,
   SPDX and NOTICE material in the distributed artifact. Use the existing
   [project NOTICE](../../../NOTICE) for distribution attribution.
3. Compare the previous upstream revision, local copy and proposed upstream
   revision. Review patches and merge intentional local changes explicitly.
   For the [MERLIN updater](../../../tools/development/update-merlin.py), inspect
   staged and unstaged changes to its manifests, revision and notice files first.
   Its failure rollback does not protect a local edit on a successful refresh.
4. Compare imported bytes to upstream hashes, then run the consumer's compatibility
   tests and inspect affected package notices. Register new regression checks
   with the existing test discovery or [central validation gate](../../../tools/validation/check.py).
   Scope project formatting and lint to owned adapters and local edits. Preserve
   unchanged upstream bytes.
5. For a flat or mixed directory, first map each file to a revision, license,
   local modification and caller. Move one reviewed upstream at a time. Preserve
   entry points and update imports, packaging and tests together. Record adoption
   and remaining gaps in RAVEN's [canonical ARC](../../../docs/development/arc.md).
