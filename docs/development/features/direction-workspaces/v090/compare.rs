/*
 * Copyright 2026 RAVEN contributors
 * SPDX-License-Identifier: GPL-3.0-only
 */
//! Standalone reference and viewer comparison using the same published inputs.
use merlin::{downstream as ds, upstream as us};
#[cfg(not(feature = "adapter"))]
use serde_json::{json, Value};

/// Reads a trusted regression fixture from the RAVEN checkout.
fn read(name: &str) -> Vec<u8> {
    std::fs::read(format!("tests/fixtures/{name}")).unwrap()
}

/// Emits one native downstream report and two comparable upstream entries.
fn main() {
    let profile = read("pypnm/tests/files/modulation_profile.bin");
    let rx = read("pypnm/tests/files/rxmer.bin");
    let ce = read("pypnm/tests/files/channel_estimation.bin");
    let mut options = ds::EvaluationOptions::default()
        .with_profile_tolerance(ds::AssociationTolerance::new(90000).unwrap());
    options.observation = ds::ObservationDuration::new(1).unwrap();
    options.limits.runtime = ds::RuntimeLimit::new(300000).unwrap();
    let protocol = ds::ProtocolScope::Docsis31;
    let t = std::time::Instant::now();
    #[cfg(not(feature = "adapter"))]
    let downstream = {
        let source = |name: &str, bytes: Vec<u8>| {
            let decoded = pnm::pnm::parser::pnm_file::PnmFile::from_bytes(&bytes)
                .decode(Default::default())
                .unwrap()
                .to_json(16 << 20)
                .unwrap();
            (
                ds::NamedCapture::new(name, bytes).unwrap(),
                ds::NamedCapture::new(format!("{name}.json"), decoded.into_bytes()).unwrap(),
            )
        };
        let (p, pj) = source("profile.bin", profile);
        let (m, mj) = source("rxmer.bin", rx);
        let (c, cj) = source("channel.bin", ce);
        let mut sim = ds::Simulation::new();
        sim.load_profiles_with_options(
            protocol,
            vec![ds::Dpd::from_decoded(&p, &pj, ds::ProfileId::new(0).unwrap(), None).unwrap()],
            Default::default(),
        )
        .unwrap();
        let mer = sim
            .add_rxmer(ds::RxMer::from_decoded(&m, &mj, None).unwrap())
            .unwrap();
        let channel = sim
            .add_channel_estimate(ds::ChannelEstimate::from_decoded(&c, &cj, None).unwrap())
            .unwrap();
        sim.set_options(
            options
                .with_rxmer_selection(ds::RxMerSelection::Individual(mer))
                .with_channel_selection(ds::ChannelSelection::Explicit(channel)),
        )
        .unwrap();
        sim.prepare().unwrap();
        sim.run_with_control(&ds::RunControl::new()).unwrap()
    };
    #[cfg(feature = "adapter")]
    let downstream = {
        use viewer::simulation::fec::{FecExperiment, FecSettings};
        let cap = |name: &str, b| viewer::Capture::from_bytes(b, name.into()).unwrap();
        FecExperiment::new(
            &cap("profile.bin", profile),
            &cap("rxmer.bin", rx),
            &cap("channel.bin", ce),
            FecSettings {
                profile_id: 0,
                protocol,
                ocd_overrides: Default::default(),
                options,
            },
        )
        .unwrap()
        .run(&ds::RunControl::new())
        .unwrap()
    };
    eprintln!("DS {:?}", t.elapsed());
    println!("{}", downstream.to_json().unwrap());
    let wide = std::env::var_os("WIDE");
    let setup = if let Some(path) = &wide {
        std::fs::read(path).unwrap()
    } else {
        read("synthetic/upstream-iuc/setup.json")
    };
    let rx = if wide.is_some() {
        std::fs::read(std::env::var_os("WIDE_RXMER").unwrap()).unwrap()
    } else {
        read("synthetic/upstream-foundation/rxmer-baseline.bin")
    };
    let eq = read("synthetic/upstream-foundation/pre-eq-a-current.bin");
    let t = std::time::Instant::now();
    for iuc in [12u8, 13] {
        #[cfg(not(feature = "adapter"))]
        let result = {
            let settings: Value = serde_json::from_slice(&setup).unwrap();
            let config: us::ConfigurationDocument =
                serde_json::from_value(settings["configuration"].clone()).unwrap();
            #[derive(serde::Serialize)]
            struct MeasuredInput<'setup> {
                format: &'static str,
                schema_version: u32,
                configuration: &'setup us::ConfigurationDocument,
                ucd_fragments: Vec<us::inputs::CaptureSource>,
                association: &'setup us::inputs::CaptureAssociation,
                rxmer: Vec<us::inputs::CaptureSource>,
                rxmer_policy: &'static str,
                rxmer_offsets: Option<Vec<usize>>,
                pre_eq_initial: Option<us::inputs::CaptureSource>,
                pre_eq_initial_id: u64,
                pre_eq_events: Vec<us::inputs::CaptureEvent>,
                probes: Vec<us::inputs::CaptureProbe>,
            }

            let configuration = config.with_synthetic_transmit_iuc(iuc).unwrap();
            let association = serde_json::from_value(settings["association"].clone()).unwrap();
            let original = MeasuredInput {
                format: "merlin.upstream.measured-experiment",
                schema_version: 1,
                configuration: &configuration,
                association: &association,
                ucd_fragments: vec![],
                rxmer: vec![us::inputs::CaptureSource {
                    id: 2,
                    bytes: rx.clone(),
                }],
                rxmer_policy: "single",
                rxmer_offsets: None,
                pre_eq_initial: wide.is_none().then_some(us::inputs::CaptureSource {
                    id: 1,
                    bytes: eq.clone(),
                }),
                pre_eq_initial_id: 1,
                pre_eq_events: vec![],
                probes: vec![],
            };
            let measured =
                us::inputs::MeasuredExperiment::from_json(&serde_json::to_vec(&original).unwrap())
                    .unwrap()
                    .admit()
                    .unwrap();
            let mut sim = us::Simulation::new(us::ExperimentOptions::default()).unwrap();
            sim.configure_measured(measured).unwrap();
            let r = sim.run_with_control(&us::RunControl::new()).unwrap();
            assert!(matches!(r.status, us::RunStatus::Completed));
            assert!(r.failure.is_none());
            let performance = r.iuc_performance(0, 0).unwrap();
            json!({
                "summary": {
                    "iuc": iuc,
                    "started": true,
                    "status": r.status,
                    "generated_source_bits": r.generated_source_bits,
                    "compared_source_bits": r.compared_source_bits,
                    "unverified_source_bits": r.unverified_source_bits,
                    "bit_errors": r.bit_errors,
                    "ber": r.ber,
                    "reference_recovered": r.reference_recovered,
                    "fec": performance.fec,
                    "error": null
                },
                "performance": performance,
                "source_configuration_json": r.source_configuration_json,
                "measurement_provenance_json": r.measurement_provenance_json,
                "noise_generator": r.noise_generator
            })
        };
        #[cfg(feature = "adapter")]
        let result = {
            let cap = |b| viewer::Capture::from_bytes(b, "source.bin".into()).unwrap();
            let mut session = viewer::simulation::iuc::IucSession::prepare(
                &setup,
                cap(rx.clone()).into(),
                wide.is_none().then_some(&cap(eq.clone())),
                vec![iuc],
            )
            .unwrap();
            let r = session.run(&us::RunControl::new());
            serde_json::to_value(r).unwrap()["entries"][0].clone()
        };
        println!("{}", result);
    }
    eprintln!("US {:?}", t.elapsed());
}
