/*
 * Copyright 2026 RAVEN contributors
 * SPDX-License-Identifier: GPL-3.0-only
 */
//! Native OFDM workspace contracts, independent of Qt and chart rendering.
#![cfg(feature = "merlin-fec")]
use std::sync::Arc;
use viewer::{
    simulation::fec::{
        engine,
        workspace::{Inputs, Session},
    },
    Capture,
};

fn capture(bytes: &[u8], name: &str) -> Arc<Capture> {
    Arc::new(Capture::from_bytes(bytes.to_vec(), name.into()).unwrap())
}
fn inputs(channel: bool) -> Inputs {
    Inputs {
        profile: Some(capture(pnm_fixtures::MODULATION_PROFILE, "profile.bin")),
        rxmer: Some(capture(pnm_fixtures::RXMER, "rxmer.bin")),
        channel: channel.then(|| capture(pnm_fixtures::CHANNEL_ESTIMATE, "channel.bin")),
    }
}
#[test]
fn admits_unity_or_supplied_channel_and_bounds_the_overlay() {
    for channel in [false, true] {
        let session = Session::prepare(inputs(channel), 0, false, 86_400).unwrap();
        let chart = session.chart(0, 0).unwrap();
        assert_eq!(chart["supplied_channel"], channel);
        assert_eq!(chart["mce"], false);
        assert_eq!(chart["profile_id"], 0);
        let measured = chart["viewport"]["points"].as_array().unwrap();
        let profile = chart["profile"]["points"].as_array().unwrap();
        assert!(!measured.is_empty() && measured.len() <= viewer::MAX_VIEW_SAMPLES);
        assert!(!profile.is_empty() && profile.len() <= viewer::MAX_VIEW_SAMPLES);
        assert_eq!(
            measured.first().unwrap()["frequency_hz"],
            profile.first().unwrap()["frequency_hz"]
        );
        assert_eq!(
            measured.last().unwrap()["frequency_hz"],
            profile.last().unwrap()["frequency_hz"]
        );
        assert_eq!(
            chart["plc"][0]["last_hz"].as_u64().unwrap()
                - chart["plc"][0]["first_hz"].as_u64().unwrap(),
            6_000_000
        );
        assert!(session.chart(usize::MAX, 50).is_err());
        let zoomed = session.chart(100, 50).unwrap();
        assert_eq!(zoomed["viewport"]["start"], 100);
        assert_eq!(zoomed["viewport"]["count"], 50);
    }
}
#[test]
fn requires_sources_matching_identity_grid_and_explicit_time_tolerance() {
    assert!(Session::prepare(Inputs::default(), 0, false, 86_400).is_err());
    assert!(Session::prepare(inputs(false), 0, true, 86_400).is_err());
    assert!(Session::prepare(inputs(true), 0, true, 86_400)
        .unwrap()
        .chart(0, 0)
        .unwrap()["mce"]
        .as_bool()
        .unwrap());
    assert!(Session::prepare(inputs(false), 0, false, 0).is_err());
    assert!(Session::prepare(inputs(false), 15, false, 86_400).is_err());
    let source = pnm_fixtures::RXMER;
    let offset = pnm::pnm::parser::pnm_file::PnmFile::from_bytes(source)
        .header()
        .unwrap()
        .payload_offset();
    // Measurement payload: channel byte, six MAC bytes, then zero frequency.
    for position in [offset, offset + 1, offset + 7] {
        let mut bytes = source.to_vec();
        bytes[position] ^= 1;
        let mut request = inputs(false);
        request.rxmer = Some(capture(&bytes, "mismatched.bin"));
        assert!(Session::prepare(request, 0, false, 86_400).is_err());
    }
}
#[test]
fn role_selection_is_transactional_and_discovers_profile_ids() {
    let directory = tempfile::tempdir().unwrap();
    let wrong = directory.path().join("not-a-profile.bin");
    std::fs::write(&wrong, pnm_fixtures::RXMER).unwrap();
    let mut selected = Inputs::default();
    assert!(selected.select("profile", &wrong).is_err());
    assert!(selected.profile.is_none());
    let profile = directory.path().join("profile.bin");
    std::fs::write(&profile, pnm_fixtures::MODULATION_PROFILE).unwrap();
    assert_eq!(
        selected.select("profile", &profile).unwrap()["profiles"],
        serde_json::json!([0, 1, 2, 3])
    );
    assert!(selected.select("profile", &wrong).is_err());
    assert_eq!(selected.catalog().unwrap()["profile"], "profile.bin");
}
#[test]
fn cancelled_run_never_invents_zero_fec_or_ldpc_counters() {
    let mut session = Session::prepare(inputs(false), 0, false, 86_400).unwrap();
    let control = engine::RunControl::new();
    control.cancel();
    let result = session.run(&control).unwrap();
    assert_eq!(result["status"], "NotStarted");
    assert!(result["fec"].is_null());
    assert!(result["ldpc"].is_null());
}

#[test]
fn multi_selection_uses_contents_in_any_order_and_clears_omitted_channel() {
    let directory = tempfile::tempdir().unwrap();
    let paths: Vec<_> = [
        ("rxmer.txt", pnm_fixtures::CHANNEL_ESTIMATE),
        ("channel.txt", pnm_fixtures::MODULATION_PROFILE),
        ("profile.txt", pnm_fixtures::RXMER),
    ]
    .into_iter()
    .map(|(name, bytes)| {
        let path = directory.path().join(name);
        std::fs::write(&path, bytes).unwrap();
        path
    })
    .collect();
    let mut selected = Inputs::default();
    let catalog = selected.select_many(&paths, 86_400).unwrap();
    assert_eq!(catalog["profile"], "channel.txt");
    assert_eq!(catalog["rxmer"], "profile.txt");
    assert_eq!(catalog["channel"], "rxmer.txt");
    let catalog = selected
        .select_many(&[paths[2].clone(), paths[1].clone()], 86_400)
        .unwrap();
    assert!(catalog["channel"].is_null());
    assert!(selected.channel.is_none());
}

#[test]
fn multi_selection_rejects_invalid_sets_without_replacing_inputs() {
    let directory = tempfile::tempdir().unwrap();
    let mut selected = inputs(true);
    let original = selected.catalog().unwrap();
    let profile = directory.path().join("profile");
    let rxmer = directory.path().join("rxmer");
    let channel = directory.path().join("channel");
    let invalid = directory.path().join("invalid");
    let unsupported = directory.path().join("unsupported");
    std::fs::write(&profile, pnm_fixtures::MODULATION_PROFILE).unwrap();
    std::fs::write(&rxmer, pnm_fixtures::RXMER).unwrap();
    std::fs::write(&channel, pnm_fixtures::CHANNEL_ESTIMATE).unwrap();
    std::fs::write(&invalid, b"not a capture").unwrap();
    std::fs::write(&unsupported, pnm_fixtures::HISTOGRAM).unwrap();
    for paths in [
        vec![],
        vec![profile.clone()],
        vec![
            profile.clone(),
            rxmer.clone(),
            channel.clone(),
            invalid.clone(),
        ],
        vec![profile.clone(), profile.clone()],
        vec![profile.clone(), channel.clone()],
        vec![profile.clone(), invalid],
        vec![profile.clone(), unsupported],
        vec![profile.clone(), directory.path().join("missing")],
    ] {
        assert!(selected.select_many(&paths, 86_400).is_err());
        assert_eq!(selected.catalog().unwrap(), original);
    }
    assert!(selected
        .select_many(&[profile.clone(), rxmer.clone()], 0)
        .is_err());
    assert_eq!(selected.catalog().unwrap(), original);
    let offset = pnm::pnm::parser::pnm_file::PnmFile::from_bytes(pnm_fixtures::RXMER)
        .header()
        .unwrap()
        .payload_offset();
    for position in [offset, offset + 1, offset + 7] {
        let mut bytes = pnm_fixtures::RXMER.to_vec();
        bytes[position] ^= 1;
        std::fs::write(&rxmer, bytes).unwrap();
        assert!(selected
            .select_many(&[profile.clone(), rxmer.clone()], 86_400)
            .is_err());
        assert_eq!(selected.catalog().unwrap(), original);
    }
}

#[test]
fn dropped_roles_merge_atomically_and_use_the_current_tolerance() {
    let directory = tempfile::tempdir().unwrap();
    let paths = [
        ("a", pnm_fixtures::CHANNEL_ESTIMATE),
        ("b", pnm_fixtures::RXMER),
        ("c", pnm_fixtures::MODULATION_PROFILE),
    ]
    .map(|(name, bytes)| {
        let path = directory.path().join(name);
        std::fs::write(&path, bytes).unwrap();
        path
    });
    let mut selected = Inputs::default();
    let partial = selected.drop_files(&paths[..2], 86_400, false).unwrap();
    assert!(partial["profile"].is_null());
    assert_eq!(partial["rxmer"], "b");
    assert_eq!(partial["channel"], "a");
    assert!(selected.drop_files(&paths[2..], 0, false).is_err());
    assert_eq!(selected.catalog().unwrap(), partial);
    let complete = selected.drop_files(&paths[2..], 86_400, false).unwrap();
    assert_eq!(complete["profile"], "c");
    assert_eq!(complete["channel"], "a");
    assert_eq!(
        Inputs::default().drop_files(&paths, 86_400, false).unwrap(),
        complete
    );
    assert_eq!(
        selected.drop_files(&paths[1..], 86_400, false).unwrap(),
        complete
    );

    let invalid = directory.path().join("unrelated");
    std::fs::write(&invalid, pnm_fixtures::HISTOGRAM).unwrap();
    for files in [
        vec![],
        vec![paths[2].clone(), paths[2].clone()],
        vec![paths[0].clone(), invalid],
    ] {
        assert!(selected.drop_files(&files, 86_400, false).is_err());
        assert_eq!(selected.catalog().unwrap(), complete);
    }
}

#[test]
fn a_drop_checks_a_new_channel_even_when_a_retained_channel_is_ignored() {
    let directory = tempfile::tempdir().unwrap();
    let channel = directory.path().join("foreign.bin");
    let mut foreign_channel = pnm_fixtures::CHANNEL_ESTIMATE.to_vec();
    let channel_offset = pnm::pnm::parser::pnm_file::PnmFile::from_bytes(&foreign_channel)
        .header()
        .unwrap()
        .payload_offset();
    foreign_channel[channel_offset] ^= 1;
    std::fs::write(&channel, foreign_channel).unwrap();
    let rxmer = directory.path().join("fresh.bin");
    std::fs::write(&rxmer, pnm_fixtures::RXMER).unwrap();

    let mut selected = inputs(false);
    assert!(selected
        .drop_files(std::slice::from_ref(&channel), 86_400, true)
        .is_err());
    assert!(selected.channel.is_none());
    selected.select("channel", &channel).unwrap();
    assert!(selected
        .drop_files(std::slice::from_ref(&rxmer), 86_400, false)
        .is_err());
    let catalog = selected.drop_files(&[rxmer], 86_400, true).unwrap();
    assert_eq!(catalog["channel"], "foreign.bin");
    assert_eq!(catalog["rxmer"], "fresh.bin");
}

#[test]
fn ignored_channel_uses_unity_without_detaching_the_capture() {
    let selected = inputs(true);
    let ignored = selected.for_evaluation(true);
    assert!(ignored.channel.is_none());
    assert!(selected.channel.is_some());
    assert!(Arc::ptr_eq(
        selected.profile.as_ref().unwrap(),
        ignored.profile.as_ref().unwrap()
    ));
    assert!(Arc::ptr_eq(
        selected.rxmer.as_ref().unwrap(),
        ignored.rxmer.as_ref().unwrap()
    ));
    let chart = Session::prepare(ignored, 0, false, 86_400)
        .unwrap()
        .chart(0, 0)
        .unwrap();
    assert_eq!(chart["supplied_channel"], false);
    let restored = selected.for_evaluation(false);
    assert!(Arc::ptr_eq(
        selected.channel.as_ref().unwrap(),
        restored.channel.as_ref().unwrap()
    ));
    let chart = Session::prepare(restored, 0, true, 86_400)
        .unwrap()
        .chart(0, 0)
        .unwrap();
    assert_eq!(chart["supplied_channel"], true);
    assert_eq!(chart["mce"], true);
}

#[test]
fn preflight_diagnostics_keep_engine_categories_and_capture_locations() {
    let error = match Session::prepare(inputs(false), 0, false, 0) {
        Err(error) => error,
        Ok(_) => panic!("fixture epochs require explicit tolerance"),
    };
    assert_eq!(error.code, "AssociationFailed");
    let original = viewer::Diagnostic {
        code: "FixtureParserError".into(),
        message: "field failure".into(),
        field: Some("sample_count".into()),
        offset: Some(17),
    };
    let retained = viewer::Diagnostic::from(viewer::simulation::fec::FecError::Capture(original));
    assert_eq!(retained.field.as_deref(), Some("sample_count"));
    assert_eq!(retained.offset, Some(17));
}
