# Cross-direction validation review

[Direction design](design.md) owns the implementation;
[RAVEN-P5](../../../../development/checklist.md#arc-raven-p5) owns acceptance.
This is a coverage/evidence map, not another requirements or checklist baseline.

## Existing regression owners

| Concern | Executed through the central full gate |
| --- | --- |
| DS RxMER and temporal statistics | [core aggregation](../../../../crates/core/tests/test_rxmer_aggregate.rs), [viewer collections](../../../../apps/viewer/tests/rxmer_collection.rs) |
| DS channel estimation, gaps and mean-derived delay | [core aggregate](../../../../crates/core/tests/test_channel_estimation_aggregate.rs), [viewer](../../../../apps/viewer/tests/channel_estimation_collection.rs) |
| Modulation profiles, QAM and FEC | [profile parser](../../../../crates/core/tests/test_cm_ds_ofdm_modulation_profile.rs), [FEC adapter](../../../../apps/viewer/tests/fec_simulation.rs), [multi-profile](../../../../apps/viewer/tests/fec_profile_batch.rs) |
| CMTS RxMER units, raw bytes and collections | [parser](../../../../crates/core/tests/test_cmts_us_ofdma_rxmer.rs), [aggregation](../../../../crates/core/tests/test_cmts_rxmer_aggregate.rs), [imports/playback/export](../../../../apps/viewer/tests/cmts_rxmer_collection.rs) |
| Current and last-update Pre-EQ | [parser](../../../../crates/core/tests/test_cm_us_ofdma_pre_eq.rs), [correction/delta](../../../../crates/core/tests/test_pre_eq_comparison.rs), [viewer](../../../../apps/viewer/tests/pre_eq_comparison.rs) |
| IUC admission, identity, geometry, execution and cancellation | [native adapter](../../../../apps/viewer/tests/iuc_simulation.rs), [Qt workspace](../../../../apps/qt/tests/tst_iuc_performance.qml) |
| Rust/Python/CLI JSON and exact binary cycles | [immutable codec goldens](../../../../crates/core/tests/test_pnm_codec.rs), [installed parity](../../../../bindings/python/tests/test_codec.py), [foundation](../../../../bindings/python/tests/test_upstream_foundation.py), [collection fixtures](../../../../bindings/python/tests/test_cmts_collection_fixtures.py) |
| Routing, state and lifecycle | [typed identity](../../../../apps/viewer/tests/measurement_identity.rs), [navigation](../../../../apps/qt/tests/tst_direction_navigation.qml), Qt generation guards and independent native IUC/CMTS smoke workers |
| Reports, AI compatibility and hostile inputs | [report validation](../../../../apps/viewer/tests/engineering_reports.rs), [AI contracts](../../../../apps/viewer/tests/ai_analysis.rs), existing QML report/approval suites |
| Work, archive, output and cancellation limits | Existing collection, IUC, FEC, report and codec boundary tests; unavailable outcomes stay null rather than zero |

The full gate also runs Rustfmt/Clippy, pinned Ruff/strict mypy, fresh native
wheel installation, hygiene, tooling and Qt builds. It remains one authoritative
runner, with a serial Cargo writer lane. Native smoke flags suppress update
checks and provider actions; passing report tests does not authorize an AI call.

## Native integration scope

The Phase 4 acceptance ran the real IUC workspace, the shared CMTS collection
workspace and four downstream profiles with MCE. Phase 5 additionally opens all
nine bundled single-capture families and the synthetic full-channel CMTS source
through the native Qt/Rust shell, plus the existing report renderer smoke.
Independent sessions and transactional bad replacements are exercised by the
IUC/CMTS smokes; QML unit tests alone are not substituted for that integration.
Screenshots are examples of tested Ubuntu presentation, not other-platform proof.

All ten exported native captures were compared with the actual release CLI:
every canonical CLI field matches. The existing desktop channel-estimation and
spectrum exports additionally contain `channel_estimation_analysis` and
`spectrum_analysis`. Their existing Rust owners and dedicated tests validate
those sections; whole desktop and CLI documents are not claimed byte-identical.

## Performance methodology and limits

Reuse the existing [codec benchmark methodology](../pnm-codec/design.md#performance-and-private-history)
and `tools.validation.codec_benchmark --full` with the configured local QA
interpreter. It executes equivalent public operations sequentially, Rust then
installed Python, for all eleven reviewed goldens. Detailed distributions,
RSS windows, machine identity and histories stay under ignored
`local/benchmarks/pnm-codec/`; no new benchmark framework or baseline is created.

The run completed with comparison **unestablished**: there is no accepted
compatible baseline. This does not establish either a regression or an
improvement. The existing bounded memory classification is descriptive;
RSS overlap is not proof of leak-free operation, and native allocation counts
are unavailable. This codec suite does not benchmark full OFDMA simulation or
long-duration GUI retention. Those are remaining performance/soak-test gaps.

## Acceptance boundaries

The original RAVEN-P5 record links its source-bound receipt after acceptance.
Synthetic closed loops and preserved historical baselines do not establish
instrument/CMTS interoperability. No provider was contacted, no API credentials
changed, no Windows/macOS installation ran, and no release was prepared or
published. Native standalone Python acceptance remains Ubuntu-only; no new
Python simulation or temporal-aggregation API is claimed.
