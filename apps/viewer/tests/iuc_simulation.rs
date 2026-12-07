/*
 * Copyright 2026 PNM Viewer contributors
 * SPDX-License-Identifier: GPL-3.0-only
 */
//! Actual public upstream engine cases and strict source/association boundaries.
#![cfg(feature = "merlin-iuc")]
use std::{fs, path::Path, sync::Arc};
use viewer::{
    simulation::iuc::{engine, IucSession, IucSetup, MAX_SETUP_BYTES},
    Capture,
};
fn capture(name: &str) -> Arc<Capture> {
    Arc::new(
        Capture::read(&Path::new(pnm_fixtures::UPSTREAM_FOUNDATION_DIRECTORY).join(name)).unwrap(),
    )
}
fn setup() -> Vec<u8> {
    fs::read(pnm_fixtures::UPSTREAM_IUC_SETUP).unwrap()
}
#[test]
fn actual_per_iuc_fec_ber_and_full_carrier_export_preserve_source_truth() {
    let source = capture("rxmer-baseline.bin");
    let pre_eq = capture("pre-eq-a-current.bin");
    let mut session = IucSession::prepare(&setup(), source, Some(&pre_eq), vec![13, 12]).unwrap();
    assert_eq!(session.probe_chart(0, 0).unwrap().total, 3800);
    let zoom = session.probe_chart(50, 101).unwrap();
    assert_eq!((zoom.start, zoom.count), (50, 101));
    let results = session.run(&engine::RunControl::new());
    let summary = results.summary().unwrap();
    let report = viewer::reports::adapter::from_iuc_results(&results, 5).unwrap();
    assert_eq!(report["prepared_question_id"], "upstream-iuc-performance");
    assert_eq!(report["prepared_question_version"], "1.0");
    assert!(report.to_string().contains("Mean LDPC iterations"));
    assert_eq!(summary["entries"].as_array().unwrap().len(), 2);
    for entry in results.entries() {
        assert!(entry.started);
        assert!(matches!(entry.status, Some(engine::RunStatus::Completed)));
        assert!(entry.compared_source_bits.unwrap() > 0);
        assert_eq!(entry.bit_errors, Some(0));
        assert_eq!(entry.ber, Some(0.0));
        assert_eq!(entry.reference_recovered, Some(true));
        assert!(entry.error.is_none());
        let fec = entry.fec.as_ref().unwrap();
        assert!(fec.total_cw > 0);
        assert_eq!(fec.clean_cw + fec.ccw + fec.ufec, fec.total_cw);
        assert_eq!(fec.iterations_histogram.iter().sum::<usize>(), fec.total_cw);
        assert_eq!(fec.ufec, 0);
    }
    assert_ne!(
        summary["entries"][0]["compared_source_bits"],
        summary["entries"][1]["compared_source_bits"]
    );
    let directory = tempfile::tempdir().unwrap();
    let path = directory.path().join("full.json");
    results.write_json_new(&path).unwrap();
    assert!(results.write_json_new(&path).is_err());
    let full: serde_json::Value = serde_json::from_slice(&fs::read(path).unwrap()).unwrap();
    for entry in full["entries"].as_array().unwrap() {
        assert_eq!(
            entry["performance"]["carriers"].as_array().unwrap().len(),
            4096
        );
        assert!(entry["measurement_provenance_json"]
            .as_str()
            .unwrap()
            .contains("16909060"));
        assert!(entry.get("report").is_none());
    }
}
#[test]
fn cancelled_cases_are_not_started_and_never_fabricate_zero_error_fec() {
    let mut session =
        IucSession::prepare(&setup(), capture("rxmer-baseline.bin"), None, vec![12, 13]).unwrap();
    let control = engine::RunControl::new();
    control.cancel();
    let result = session.run(&control);
    for entry in result.entries() {
        assert!(!entry.started);
        assert!(entry.status.is_none());
        assert!(entry.fec.is_none());
        assert!(entry.ber.is_none());
        assert!(entry.compared_source_bits.is_none());
    }
}
#[test]
fn identity_time_geometry_selection_and_current_bank_role_are_strict() {
    let original = setup();
    let source = capture("rxmer-baseline.bin");
    for selected in [vec![], vec![12, 12], vec![255]] {
        assert!(IucSession::prepare(&original, source.clone(), None, selected).is_err());
    }
    assert!(IucSession::prepare(
        &original,
        source.clone(),
        Some(&capture("pre-eq-b-last-update.bin")),
        vec![12]
    )
    .is_err());
    assert!(
        IucSession::prepare(&original, capture("pre-eq-a-current.bin"), None, vec![12]).is_err()
    );
    for change in 0..7 {
        let mut setup = IucSetup::from_json(&original).unwrap();
        match change {
            0 => setup.association.if_index = Some(5),
            1 => setup.association.rpd_port = Some(7),
            2 => setup.association.ccap_id_raw.as_mut().unwrap()[0] = b'X',
            3 => setup.association.earliest_epoch_seconds += 1,
            4 => setup.configuration.presets[0].assignment.cm_mac[5] = 2,
            5 => setup.configuration.presets[0].channel.subcarrier_zero_hz += 25000,
            _ => setup.association.cmts_mac[5] = 2,
        }
        let bytes = serde_json::to_vec(&setup).unwrap();
        let failure = IucSession::prepare(
            &bytes,
            source.clone(),
            Some(&capture("pre-eq-a-current.bin")),
            vec![12],
        )
        .err()
        .expect("Native association boundary must reject");
        assert!(
            failure.field.is_some(),
            "boundary {change}: {}",
            failure.message
        );
    }
    assert!(IucSetup::from_json(&vec![b' '; MAX_SETUP_BYTES + 1]).is_err());
    let mut invalid: serde_json::Value = serde_json::from_slice(&original).unwrap();
    invalid["schema_version"] = 2.into();
    assert!(IucSetup::from_json(&serde_json::to_vec(&invalid).unwrap()).is_err());
}

#[test]
fn live_cancel_retains_the_native_partial_case_and_skips_later_iucs() {
    let mut settings = IucSetup::from_json(&setup()).unwrap();
    settings.configuration.simulation.grants = 8;
    let bytes = serde_json::to_vec(&settings).unwrap();
    let mut session =
        IucSession::prepare(&bytes, capture("rxmer-baseline.bin"), None, vec![12, 13]).unwrap();
    let control = engine::RunControl::new();
    let worker_control = control.clone();
    let worker = std::thread::spawn(move || session.run(&worker_control));
    let deadline = std::time::Instant::now() + std::time::Duration::from_secs(10);
    while matches!(control.progress().status, engine::RunStatus::Idle)
        && std::time::Instant::now() < deadline
    {
        std::thread::yield_now();
    }
    control.cancel();
    let result = worker.join().unwrap();
    let entries: Vec<_> = result.entries().collect();
    assert_eq!(entries.len(), 2);
    assert!(entries[0].started);
    assert!(matches!(
        entries[0].status,
        Some(engine::RunStatus::Cancelled)
    ));
    assert!(!entries[1].started);
    assert!(entries[1].fec.is_none());
    assert!(entries[1].ber.is_none());
}

#[test]
fn input_replacement_and_ignored_bank_provenance_remain_explicit() {
    use viewer::simulation::iuc::workspace::{InputRole, Inputs};
    let mut inputs = Inputs::default();
    inputs
        .select(
            InputRole::Setup,
            Path::new(pnm_fixtures::UPSTREAM_IUC_SETUP),
        )
        .unwrap();
    let foundation = Path::new(pnm_fixtures::UPSTREAM_FOUNDATION_DIRECTORY);
    inputs
        .select(InputRole::RxMer, &foundation.join("rxmer-baseline.bin"))
        .unwrap();
    inputs
        .select(
            InputRole::PreEqualization,
            &foundation.join("pre-eq-a-current.bin"),
        )
        .unwrap();
    let before = inputs.summary().unwrap();
    assert!(inputs
        .select(InputRole::RxMer, &foundation.join("pre-eq-a-current.bin"))
        .is_err());
    assert_eq!(inputs.summary().unwrap(), before);
    assert!(InputRole::try_from("downstream").is_err());
    let mut session = inputs.prepare(vec![12], true).unwrap();
    let control = engine::RunControl::new();
    control.cancel();
    let summary = session.run(&control).summary().unwrap();
    assert!(summary["pre_eq_sha256"].is_null());
    assert_eq!(
        summary["ignored_pre_eq_sha256"],
        "dc1fc18de2fe28e2632c04e4bccf4341b8e6049b96480b2bac4a9983712dab24"
    );
}
