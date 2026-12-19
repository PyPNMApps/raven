# Independent Rust consumer footprint

Requirement: [REQ-CODEC-01](../../../../development/requirements.md#arc-req-codec-01)
Release gate: [PNM-RUST-ACCEPT-01](../../../../development/checklist.md#arc-pnm-rust-accept-01)
Baseline: efb533c429d653f8aaca830b3f5c392eedba0224
Candidate observations: Inapplicable
Candidate platforms: Inapplicable

| Area | Owner | Classification | Verification | Observation | Evidence or plan | Limitations |
|---|---|---|---|---|---|---|
| Scope and applicability | Consumer | Measured | Verified | Linux x86_64 release example | [Run](#procedure) | Two fixtures |
| Architecture and resource ownership | Core | Inapplicable | Reviewed | No resident service | Caller owns I/O and input | Host policy applies |
| Source-code footprint | Core | Calculated | Verified | Zero changed core files | [Comparison](#procedure) | Documentation acceptance |
| Build and packaging footprint | Consumer | Measured | Verified | 1,917,928 byte executable and 6,851,910 byte rlib | [Sizes](#procedure) | Separate artifacts, profile dependent |
| Dependency inventory | Core | Calculated | Verified | Three normal, one build, fourteen indirect | [Graph](#procedure) | Excludes dev edges |
| Runtime memory | Consumer | Open | Planned | Unknown | Measure peak RSS for intended workload | Build size cannot establish RSS |
| Allocation and scalability | Core | Estimated | Reviewed | Linear sample storage for owned RxMER, plus text and output | Compare input, raw arrays and output buffers | Borrowed samples alias input |
| Processes, threads and tasks | Consumer | Inapplicable | Reviewed | Synchronous caller | No required daemon | Host controls concurrency |
| CPU utilization and scheduling | Consumer | Open | Planned | Unknown | Time parsing and serialization separately | No timing target |
| Resource lifecycle | Consumer | Calculated | Verified | 7,810 input bytes and equal reconstruction bytes across both calls | [Lengths](#procedure) | Excludes allocations and JSON |
| Operational stability and soak testing | Consumer | Open | Planned | Unknown | Test repeated loads in integration | Single run only |
| Resource budgets | Core | Measured | Verified | One-sample limit rejected both measurements | [Run](#procedure) | Caller sets separate JSON and I/O caps |
| Optimization history | Core | Inapplicable | Reviewed | No optimization | Compare unchanged source | No performance claim |
| Measurement reproduction | QA | Measured | Verified | Rust 1.100.1 | [Run](#procedure) | Local Git transport |
| Release candidate reconciliation | Release | Inapplicable | Reviewed | No distribution created | No package changes | Development baseline |
| Outstanding verification gaps | Consumer | Open | Planned | Unknown | Profile production captures and other hosts | No MERLIN execution |

## Procedure

Run the [independent example](../../rust.md#reproduce-the-independent-check) with a fresh target and the baseline Git revision. Compare `git diff --stat efb533c -- crates/core`. Sum the [manifest](../../../../tests/fixtures/codec/golden.json) lengths for PNN4 and PNN105 (7,508 + 302). Each loop keeps the original, analysis text, owned document, codec text and reconstructed output until scope exit. Inspect the executable and libpnm rlib under target/release with `stat -c %s`. Linux `ldd target/release/pnm-check` found libc, libm, libgcc_s and the system loader/vDSO.

Count distinct packages in `cargo tree --frozen -e normal,build`, excluding the example and pnm. The consumer lock resolved serde 1.0.228, serde_json 1.0.145, tracing 0.1.41 and build-only delaunator 1.0.2. Indirect packages were serde_core and serde_derive 1.0.228, proc-macro2 1.0.107, quote 1.0.47, syn 2.0.119, unicode-ident 1.0.27, itoa 1.0.19, memchr 2.8.4, ryu 1.0.23, pin-project-lite 0.2.19, tracing-attributes 0.1.31, tracing-core 0.1.36, once_cell 1.21.4 and robust 0.2.3. All 18 came from the crates.io registry. No desktop, Qt, Python, PyO3, sibling path or MERLIN edge occurred. The repository's locked tree selects itoa 1.0.18, memchr 2.8.3 and pin-project-lite 0.2.17 instead. Retain the consumer lock for reproducibility.
