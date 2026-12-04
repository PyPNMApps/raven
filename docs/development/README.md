# Developer guide

[Documentation index](../README.md) · [Desktop user guide](../ui/README.md)

RAVEN is under development. Start with setup, then use the guide
for the component you are changing. End-user controls belong in `docs/ui/`;
CLI behavior belongs in `docs/cli/`.

| Work | Guide |
| --- | --- |
| Plan, change or remove functionality | [Original ARC governance](arc.md) |
| Launch from VS Code, clean caches and use routine commands | [Common commands](common-command.md) |
| Set up local dependencies | [Development environment](../install/development.md) |
| Build, launch and check native Qt | [Qt setup](qt.md) |
| Understand charts and Rust/QML ownership | [Qt measurement internals](qt-measurements.md) |
| Understand spectrum integration and range tabs | [dBmV integration math](spectrum-power.md) |
| Build the multi-file OFDM profile workspace | [OFDM Profile Performance](ofdm-profile-performance.md) |
| Use or update MERLIN for three-capture FEC simulation | [Rust FEC adapter](merlin-fec.md) |
| Work on core APIs, parsers and math | [Rust development](rust.md) |
| Change compiled QAM resources | [QAM conversion and geometry](qam-resources.md) |
| Review future IPC and retrieval plans | [API contract](api-contract.md) |
| Save and push changes | [Git workflow](git.md) |
| Understand required OS checks | [CI and platform matrix](ci.md) |
| Reclaim development cache space | [Guarded manual cleanup](disk-cleanup.md) and [95% build guard](maintenance.md) |
| Bump versions or prepare the first tag | [Release preparation](releasing.md) |
| Refresh README and gallery pictures | [Screenshots](screenshots.md) |

The root `VERSION` is the single version source. Generated consumers must agree;
run `python3 tools/release/versions.py` before release preparation. Keep detailed
working plans and private specification evidence ignored under root `development/`.
Its original architecture, requirements and checklist are the sole tracked ARC;
feature notes are supporting material. The ARC guide defines history retention,
traceability and acceptance checks.

[RAVEN migration](rebranding.md) records naming, compatibility and repository cutover.

- [AI Assistance](ai-assistance.md) — session credentials, OpenAI OFDM evidence/approval, read-only reports and local validation.

- [Multi-capture channel estimation](channel-estimation-collections.md): complex averaging, delay math, ownership and validation.

- [Persistent checkout-root environment](project-environment.md) · [Common commands](common-command.md)
