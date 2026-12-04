/*
 * Copyright 2026 RAVEN contributors
 * SPDX-License-Identifier: Apache-2.0
 */
//! Disposable review probe; never linked into RAVEN or used as an adapter.
use serde_json::{json, Value};

fn decoded(bytes: &[u8]) -> Vec<u8> {
    pnm::pnm::parser::pnm_file::PnmFile::from_bytes(bytes)
        .decode(Default::default())
        .unwrap()
        .to_json(16 * 1024 * 1024)
        .unwrap()
        .into_bytes()
}

macro_rules! review {
    ($name:ident, $api:path) => {
        mod $name {
            use super::*;
            use $api as api;

            fn simulation(profile_id: u8, quality: &str, channel: bool, mce: bool) -> api::Simulation {
                let original =
                    api::NamedCapture::new("profile.bin", pnm_fixtures::MODULATION_PROFILE.to_vec())
                        .unwrap();
                let profile_json =
                    api::NamedCapture::new("profile.json", decoded(pnm_fixtures::MODULATION_PROFILE))
                        .unwrap();
                let dpd = api::Dpd::from_decoded(
                    &original,
                    &profile_json,
                    api::ProfileId::new(profile_id).unwrap(),
                    None,
                )
                .unwrap();
                let (original, intermediate) = if quality == "captured" {
                    (
                        api::NamedCapture::new("rxmer.bin", pnm_fixtures::RXMER.to_vec()).unwrap(),
                        api::NamedCapture::new("rxmer.json", decoded(pnm_fixtures::RXMER)).unwrap(),
                    )
                } else {
                    let mut value: Value = serde_json::from_slice(&decoded(pnm_fixtures::RXMER)).unwrap();
                    for sample in value["values"].as_array_mut().unwrap() {
                        *sample = json!(if quality == "degraded" { 20.0 } else { 42.0 });
                    }
                    if quality == "notch" {
                        for sample in &mut value["values"].as_array_mut().unwrap()[2840..3160] {
                            *sample = json!(10.0);
                        }
                    }
                    if quality == "missing" {
                        for sample in value["values"].as_array_mut().unwrap() {
                            *sample = Value::Null;
                        }
                    }
                    if quality == "wrong_grid" {
                        value["subcarrier_zero_frequency"] = json!(123);
                    }
                    let bytes = serde_json::to_vec(&value).unwrap();
                    (
                        api::NamedCapture::new(format!("synthetic-{quality}.json"), bytes.clone()).unwrap(),
                        api::NamedCapture::new(format!("synthetic-{quality}.json"), bytes).unwrap(),
                    )
                };
                let rxmer = api::RxMer::from_decoded(&original, &intermediate, None).unwrap();
                let mut sim = api::Simulation::new();
                sim.load_profiles_with_options(
                    api::ProtocolScope::Docsis31,
                    vec![dpd],
                    api::OcdOverrides::default(),
                )
                .unwrap();
                let rxmer = sim.add_rxmer(rxmer).unwrap();
                let response = if channel {
                    let original =
                        api::NamedCapture::new("channel.bin", pnm_fixtures::CHANNEL_ESTIMATE.to_vec())
                            .unwrap();
                    let intermediate =
                        api::NamedCapture::new("channel.json", decoded(pnm_fixtures::CHANNEL_ESTIMATE))
                            .unwrap();
                    let response =
                        api::ChannelEstimate::from_decoded(&original, &intermediate, None).unwrap();
                    api::ChannelSelection::Explicit(sim.add_channel_estimate(response).unwrap())
                } else {
                    api::ChannelSelection::Unity
                };
                let mut options = api::EvaluationOptions::default()
                    .with_rxmer_selection(api::RxMerSelection::Individual(rxmer))
                    .with_channel_selection(response)
                    .with_profile_tolerance(api::AssociationTolerance::new(90_000).unwrap());
                options.observation = api::ObservationDuration::new(1).unwrap();
                options.limits.runtime = api::RuntimeLimit::new(60_000).unwrap();
                options.receiver_mode = if mce {
                    api::ReceiverMode::MerlinChannelEstimated
                } else {
                    api::ReceiverMode::CmChannelEstimated
                };
                sim.set_options(options).unwrap();
                sim
            }

            fn execute(case: &str, profile: u8, quality: &str, channel: bool, mce: bool) -> Value {
                let mut sim = simulation(profile, quality, channel, mce);
                sim.prepare().unwrap();
                let batch = sim.run_with_control(&api::RunControl::new()).unwrap();
                let report = batch.iter().next().unwrap().report().unwrap();
                let raw = serde_json::to_value(report).unwrap();
                let fec = report.all_completed_fec();
                assert_eq!(
                    fec.total_codewords().value(),
                    fec.clean_codewords().value()
                        + fec.corrected_codewords().value()
                        + fec.uncorrectable_codewords().value()
                );
                let summary = &raw["diagnostics"]["summary"];
                let histogram = summary["payload_ldpc_iterations"].as_array().unwrap();
                let words: u64 = histogram.iter().map(|n| n.as_u64().unwrap()).sum();
                let sum: u64 = histogram
                    .iter()
                    .enumerate()
                    .map(|(i, n)| i as u64 * n.as_u64().unwrap())
                    .sum();
                assert_eq!(words, fec.total_codewords().value());
                assert_eq!(sum, summary["payload_ldpc_iteration_sum"].as_u64().unwrap());
                if let Some(performance) = report.profile() {
                    assert!(performance.bit_errors().value() <= performance.compared_bits().value());
                }
                json!({"case":case, "profile_id":profile, "status":report.status(),
                            "fec":raw["fec"], "profile":raw["profile"], "all_completed_fec":raw["all_completed_fec"],
                            "ldpc_mean":summary["payload_mean_ldpc_iterations"], "ldpc_histogram":histogram,
                            "ldpc_iteration_sum":sum, "ldpc_failures":summary["payload_ldpc_failures"],
                            "bch_failures":summary["payload_bch_failures"], "error":raw["diagnostics"]["error"],
                            "elapsed_ms":report.elapsed().value()})
            }

            /// Executes the same bounded scenarios through one public API revision.
            /// # Returns
            /// Owned measured outcomes from the disposable review process.
            pub(super) fn run() -> Value {
                let mut rows = Vec::new();
                for (case, profile, quality, channel, mce) in [
                    ("clean", 0, "clean", false, false),
                    ("degraded", 0, "degraded", false, false),
                    ("notch", 3, "notch", false, false),
                    ("supplied_ce", 0, "captured", true, false),
                    ("mce", 0, "captured", true, true),
                ] {
                    eprintln!("{}: {case}", stringify!($name));
                    rows.push(execute(case, profile, quality, channel, mce));
                }
                let mut sim = simulation(0, "clean", false, false);
                let mut options = sim.options().unwrap().clone();
                options.observation = api::ObservationDuration::new(100).unwrap();
                options.limits.runtime = api::RuntimeLimit::new(1).unwrap();
                sim.set_options(options).unwrap();
                let batch = sim.run_with_control(&api::RunControl::new()).unwrap();
                let entry = batch.iter().next().unwrap();
                assert_eq!(entry.status(), api::RunStatus::RuntimeExceeded);
                rows.push(json!({"case":"runtime_limit", "status":entry.status(), "profile_available":entry.report().unwrap().profile().is_some()}));

                let mut sim = simulation(0, "clean", false, false);
                let control = api::RunControl::new();
                let worker_control = control.clone();
                let cancel = std::thread::spawn(move || {
                    std::thread::sleep(std::time::Duration::from_millis(250));
                    worker_control.cancel();
                });
                let batch = sim.run_with_control(&control).unwrap();
                cancel.join().unwrap();
                assert_eq!(batch.status(), api::BatchStatus::Cancelled);
                rows.push(json!({"case":"during_cancel", "status":batch.iter().next().unwrap().status()}));

                let mut sim = simulation(0, "clean", false, false);
                let dpd = api::NamedCapture::new("profile.json", decoded(pnm_fixtures::MODULATION_PROFILE))
                    .unwrap();
                let mut profiles = Vec::new();
                for id in [0, 1, 2, 3] {
                    profiles.push(api::Dpd::from_bytes(&dpd, api::ProfileId::new(id).unwrap()).unwrap());
                }
                sim.load_profiles_with_options(api::ProtocolScope::Docsis31, profiles, Default::default())
                    .unwrap();
                let stop = api::RunControl::new();
                stop.cancel();
                let batch = sim.run_all_profiles_with_control(&stop).unwrap();
                assert_eq!(batch.iter().count(), 4);
                assert!(batch
                    .iter()
                    .all(|entry| entry.status() == api::RunStatus::NotStarted && entry.report().is_none()));
                rows.push(json!({"case":"multi_profile_precancel", "status":batch.status(), "profiles":batch.iter().map(|entry|entry.profile_id().value()).collect::<Vec<_>>()}));

                assert!(api::ObservationDuration::new(0).is_err());
                assert!(api::IterationLimit::new(0).is_err());
                let missing = simulation(0, "missing", false, false)
                    .prepare()
                    .err()
                    .expect("missing carriers must reject");
                assert!(simulation(0, "wrong_grid", false, false).prepare().is_err());
                rows.push(json!({"case":"invalid", "zero_duration":"rejected", "zero_iterations":"rejected", "missing_carriers":missing.code(), "wrong_grid":"rejected"}));
                json!(rows)
            }
        }
    };
}
review!(baseline, old::api);
review!(candidate, next::downstream);

fn main() {
    let baseline = baseline::run();
    println!("{}", json!({"baseline":baseline}));
    let candidate = candidate::run();
    println!("{}", json!({"candidate":candidate}));
}
