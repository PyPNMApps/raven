/*
 * Copyright 2026 PNM Viewer contributors
 * SPDX-License-Identifier: GPL-3.0-only
 */
//! Actual public upstream engine cases and strict source/association boundaries.
#![cfg(feature = "merlin-iuc")]
use std::{fs, path::Path, sync::Arc};
use viewer::{
    simulation::iuc::{engine, IucSession, IucSetup, PayloadAmount, PayloadUnit, MAX_SETUP_BYTES},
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
    assert_eq!(summary["payload_per_iuc"], serde_json::Value::Null);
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
fn exact_payload_applies_to_each_iuc_and_preserves_input_identity() {
    let amount = PayloadAmount {
        value: 32,
        unit: PayloadUnit::KiB,
    };
    let source = capture("rxmer-baseline.bin");
    let setup_bytes = setup();
    let mut session = IucSession::prepare(&setup_bytes, source, None, vec![12, 13])
        .unwrap()
        .with_payload(amount)
        .unwrap();
    let results = session.run(&engine::RunControl::new());
    let requested = amount.checked_bits().unwrap() as usize;
    for entry in results.entries() {
        assert_eq!(entry.generated_source_bits, Some(requested));
        assert_eq!(entry.compared_source_bits, Some(requested));
        assert_eq!(entry.bit_errors, Some(0));
        assert!(matches!(entry.status, Some(engine::RunStatus::Completed)));
    }
    let summary = results.summary().unwrap();
    let full = serde_json::to_value(&results).unwrap();
    assert_eq!(
        full["payload_per_iuc"],
        serde_json::json!({"value":32,"unit":"kib"})
    );
    assert_eq!(summary["payload_per_iuc"], full["payload_per_iuc"]);
    assert_eq!(
        full["setup_sha256"],
        format!("{:x}", <sha2::Sha256 as sha2::Digest>::digest(&setup_bytes))
    );
}

#[test]
fn nonbyte_target_and_unsupported_amounts_use_native_admission() {
    let prepare =
        || IucSession::prepare(&setup(), capture("rxmer-baseline.bin"), None, vec![12]).unwrap();
    for (value, unit) in [
        (0, PayloadUnit::Bits),
        (u64::MAX, PayloadUnit::MiB),
        (u64::MAX, PayloadUnit::Bits),
    ] {
        assert!(prepare()
            .with_payload(PayloadAmount { value, unit })
            .is_err());
    }
    let mut run = prepare()
        .with_payload(PayloadAmount {
            value: 13,
            unit: PayloadUnit::Bits,
        })
        .unwrap();
    let result = run.run(&engine::RunControl::new());
    assert_eq!(
        result.entries().next().unwrap().compared_source_bits,
        Some(13)
    );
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

#[test]
fn setup_json_identifies_modulation_before_a_probe_or_run() {
    use viewer::simulation::iuc::workspace::{InputRole, Inputs};
    let mut setup = IucSetup::from_json(&setup()).unwrap();
    let directory = tempfile::tempdir().unwrap();
    let path = directory.path().join("setup.json");
    let mut inputs = Inputs::default();
    for (bits, pilot, expected) in [(8, 8, "256QAM"), (4, 8, "MixModulation"), (0, 0, "256QAM")] {
        let mut config = setup.clone();
        let groups = config.configuration.presets[0].channel.bursts[0]
            .data_profile
            .as_mut()
            .unwrap();
        let mut second = groups[0].clone();
        second.additional_minislots = 0;
        second.modulation_index = bits;
        second.pilot_pattern = pilot;
        groups[0].additional_minislots -= 1;
        groups.push(second);
        fs::write(&path, serde_json::to_vec(&config).unwrap()).unwrap();
        let summary = inputs.select(InputRole::Setup, &path).unwrap();
        assert_eq!(
            summary["modulations"],
            serde_json::json!({"12":expected,"13":"16QAM"})
        );
        assert_eq!(summary["iucs"], serde_json::json!([12, 13]));
    }
    let empty = setup.configuration.presets[0].channel.bursts[1]
        .data_profile
        .as_mut()
        .unwrap();
    empty[0].modulation_index = 0;
    empty[0].pilot_pattern = 0;
    fs::write(&path, serde_json::to_vec(&setup).unwrap()).unwrap();
    assert_eq!(
        inputs.select(InputRole::Setup, &path).unwrap()["modulations"]["13"],
        "No data loading"
    );
}

#[test]
fn three_advertised_iucs_produce_separate_native_results() {
    let mut setup = IucSetup::from_json(&setup()).unwrap();
    let bursts = &mut setup.configuration.presets[0].channel.bursts;
    let mut extra = bursts[0].clone();
    extra.iuc = 9;
    extra.data_profile.as_mut().unwrap()[0].modulation_index = 6;
    bursts.push(extra);
    let bytes = serde_json::to_vec(&setup).unwrap();
    assert_eq!(
        IucSetup::from_json(&bytes).unwrap().iucs().unwrap(),
        vec![9, 12, 13]
    );
    let mut session =
        IucSession::prepare(&bytes, capture("rxmer-baseline.bin"), None, vec![13, 9, 12]).unwrap();
    let results = session.run(&engine::RunControl::new());
    let entries: Vec<_> = results.entries().collect();
    assert_eq!(
        entries.iter().map(|entry| entry.iuc).collect::<Vec<_>>(),
        vec![9, 12, 13]
    );
    for entry in entries {
        assert!(matches!(entry.status, Some(engine::RunStatus::Completed)));
        assert!(entry.fec.as_ref().unwrap().total_cw > 0);
    }
}

#[test]
fn configured_loading_and_receiver_share_physical_grid_before_running() {
    let mut setup = IucSetup::from_json(&setup()).unwrap();
    let groups = setup.configuration.presets[0].channel.bursts[0]
        .data_profile
        .as_mut()
        .unwrap();
    let mut first = groups[0].clone();
    first.additional_minislots = 0;
    first.modulation_index = 2;
    groups[0].additional_minislots -= 1;
    groups.insert(0, first);
    setup.configuration.simulation.estimator = "frame_pilot_linear".into();
    setup.configuration.simulation.maximum_pilot_gap = 17;
    setup.configuration.simulation.ldpc_iterations = 23;
    let session = IucSession::prepare(
        &serde_json::to_vec(&setup).unwrap(),
        capture("rxmer-baseline.bin"),
        None,
        vec![13, 12],
    )
    .unwrap();
    let chart = serde_json::to_value(session.performance_chart(0, 0).unwrap()).unwrap();
    let points = chart["profiles"][0]["points"].as_array().unwrap();
    assert_eq!(points.len(), 6);
    for (point, (hz, bits)) in points.iter().zip([
        (13_700_000, Some(2)),
        (14_075_000, Some(2)),
        (14_100_000, Some(8)),
        (108_475_000, Some(8)),
        (108_500_000, None),
        (108_675_000, None),
    ]) {
        assert_eq!(point["frequency_hz"], hz);
        assert_eq!(point["bits_per_symbol"].as_u64(), bits);
    }
    assert_eq!(chart["profiles"][0]["iuc"], 12);
    assert_eq!(chart["profiles"][1]["iuc"], 13);
    assert!(chart["profiles"][0]["uniform_bits_per_symbol"].is_null());
    assert_eq!(chart["profiles"][1]["uniform_bits_per_symbol"], 4);
    assert!((points[2]["shannon_mer_db"].as_f64().unwrap() - 24.0654).abs() < 0.0001);
    assert!(points.last().unwrap()["shannon_mer_db"].is_null());
    let second = &chart["profiles"][1]["points"][0];
    assert_eq!(second["bits_per_symbol"], 4);
    assert!((second["shannon_mer_db"].as_f64().unwrap() - 11.7609).abs() < 0.0001);
    let zoom = serde_json::to_value(session.performance_chart(15, 2).unwrap()).unwrap();
    assert_eq!(zoom["profiles"][0]["points"][0], points[1]);
    assert_eq!(zoom["profiles"][0]["points"][1], points[2]);
    let receiver = &chart["receiver"];
    assert_eq!(receiver["estimator"], "Frame pilot-linear");
    assert_eq!(receiver["maximum_pilot_gap"], 17);
    assert_eq!(receiver["pilot_gap_active"], true);
    assert_eq!(receiver["ldpc_iterations"], 23);
}
#[test]
fn demo_receiver_displays_accepted_flat_policy_and_inactive_gap() {
    let session =
        IucSession::prepare(&setup(), capture("rxmer-baseline.bin"), None, vec![13]).unwrap();
    let chart = serde_json::to_value(session.performance_chart(3799, 1).unwrap()).unwrap();
    assert_eq!(
        chart["receiver"],
        serde_json::json!({"estimator":"Frame-flat LS","maximum_pilot_gap":64,"pilot_gap_active":false,"reference_variance":0.02,"equalizer_power_floor":1e-12,"ldpc_iterations":50})
    );
    assert_eq!(chart["profiles"].as_array().unwrap().len(), 1);
    assert!(chart["profiles"][0]["points"][0]["bits_per_symbol"].is_null());
}

#[test]
fn dropped_iuc_files_are_identified_by_content_and_can_arrive_incrementally() {
    use viewer::simulation::iuc::workspace::Inputs;
    let directory = tempfile::tempdir().unwrap();
    let foundation = Path::new(pnm_fixtures::UPSTREAM_FOUNDATION_DIRECTORY);
    let setup = directory.path().join("probe.bin");
    let probe = directory.path().join("settings.json");
    let bank = directory.path().join("bank with spaces");
    fs::copy(pnm_fixtures::UPSTREAM_IUC_SETUP, &setup).unwrap();
    fs::copy(foundation.join("rxmer-baseline.bin"), &probe).unwrap();
    fs::copy(foundation.join("pre-eq-a-current.bin"), &bank).unwrap();

    let mut inputs = Inputs::default();
    let partial = inputs
        .select_files(std::slice::from_ref(&probe), false)
        .unwrap();
    assert_eq!(partial["drop_check"], "awaiting_inputs");
    assert!(partial["setup"].is_null());
    assert!(partial["iucs"].as_array().unwrap().is_empty());
    let combined = inputs
        .select_files(&[bank.clone(), setup.clone()], false)
        .unwrap();
    assert_eq!(combined["drop_check"], "compatible");
    assert_eq!(combined["iucs"], serde_json::json!([12, 13]));
    assert_eq!(combined["setup"], "probe.bin");
    assert_eq!(combined["rxmer"], "settings.json");
    assert_eq!(combined["pre_eq"], "bank with spaces");
    let mut together = Inputs::default();
    assert_eq!(
        together.select_files(&[bank, probe, setup], false).unwrap(),
        combined
    );
    together.prepare(vec![13], false).unwrap();
}

#[test]
fn rejected_iuc_drop_preserves_each_previously_selected_role() {
    use viewer::simulation::iuc::workspace::Inputs;
    let foundation = Path::new(pnm_fixtures::UPSTREAM_FOUNDATION_DIRECTORY);
    let mut inputs = Inputs::default();
    let baseline = inputs
        .select_files(
            &[
                pnm_fixtures::UPSTREAM_IUC_SETUP.into(),
                foundation.join("rxmer-baseline.bin"),
                foundation.join("pre-eq-a-current.bin"),
            ],
            false,
        )
        .unwrap();
    let bank = foundation.join("pre-eq-b-current.bin");
    let last_update = foundation.join("pre-eq-b-last-update.bin");
    let directory = tempfile::tempdir().unwrap();
    let broken = directory.path().join("malformed.json");
    fs::write(&broken, b"{invalid").unwrap();
    let oversized = directory.path().join("oversized.json");
    fs::write(&oversized, vec![b' '; MAX_SETUP_BYTES + 1]).unwrap();
    for (paths, expected) in [
        (vec![], "IucInputs"),
        (vec![bank.clone(); 4], "IucInputs"),
        (
            vec![bank.clone(), foundation.join("pre-eq-a-current.bin")],
            "IucDuplicateRole",
        ),
        (vec![bank.clone(), last_update], "IucSource"),
        (vec![bank.clone(), broken], "IucSetup"),
        (vec![bank.clone(), oversized], "IucSetupLimit"),
        (vec![bank, directory.path().into()], "IucInputs"),
    ] {
        assert_eq!(
            inputs.select_files(&paths, false).unwrap_err().code,
            expected
        );
        assert_eq!(inputs.summary().unwrap(), baseline);
    }
    inputs.prepare(vec![12], false).unwrap();
}

#[test]
fn mismatched_drop_does_not_publish_and_new_banks_are_checked_even_when_ignored() {
    use pnm::pnm::codec::{CodecDocument, CodecLimits};
    use viewer::simulation::iuc::workspace::Inputs;
    let foundation = Path::new(pnm_fixtures::UPSTREAM_FOUNDATION_DIRECTORY);
    let directory = tempfile::tempdir().unwrap();
    let bank = directory.path().join("later-unity-bank.bin");
    let limits = CodecLimits::default();
    let mut unity = CodecDocument::from_bytes(
        &fs::read(foundation.join("pre-eq-a-current.bin")).unwrap(),
        limits,
    )
    .unwrap();
    unity.header.capture_time = Some(unity.header.capture_time.unwrap() + 8);
    fs::write(&bank, unity.to_bytes(limits).unwrap()).unwrap();
    let mut inputs = Inputs::default();
    let baseline = inputs
        .select_files(
            &[
                pnm_fixtures::UPSTREAM_IUC_SETUP.into(),
                foundation.join("rxmer-baseline.bin"),
                bank.clone(),
            ],
            false,
        )
        .unwrap();

    let replacement = directory.path().join("replacement.json");
    let mut replacement_setup = IucSetup::from_json(&setup()).unwrap();
    replacement_setup.association.if_index = Some(5);
    fs::write(
        &replacement,
        serde_json::to_vec(&replacement_setup).unwrap(),
    )
    .unwrap();
    assert!(inputs
        .select_files(std::slice::from_ref(&replacement), false)
        .is_err());
    assert_eq!(inputs.summary().unwrap(), baseline);

    // The probe is in the new window; the retained current bank is eight seconds later.
    let mut narrow = IucSetup::from_json(&setup()).unwrap();
    narrow.association.latest_epoch_seconds = narrow.association.earliest_epoch_seconds;
    fs::write(&replacement, serde_json::to_vec(&narrow).unwrap()).unwrap();
    assert!(inputs
        .select_files(std::slice::from_ref(&replacement), false)
        .is_err());
    assert_eq!(inputs.summary().unwrap(), baseline);
    let accepted = inputs.select_files(&[replacement], true).unwrap();
    assert_eq!(accepted["drop_check"], "compatible_without_retained_bank");
    assert_eq!(accepted["pre_eq"], baseline["pre_eq"]);
    assert!(inputs.select_files(&[bank], true).is_err());
    assert_eq!(inputs.summary().unwrap(), accepted);
}
