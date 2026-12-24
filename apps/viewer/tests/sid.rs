/*
 * Copyright 2026 RAVEN contributors
 * SPDX-License-Identifier: GPL-3.0-only
 */
//! Verify that SID stays separate from original measurements and raw export.
use std::sync::atomic::AtomicBool;
use viewer::{reports::adapter::from_capture_with_sid, Capture};

fn capture(name: &str) -> Capture {
    let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
        .join("../../tests/fixtures/pypnm/tests/files")
        .join(name);
    Capture::from_bytes(std::fs::read(path).unwrap(), name.into()).unwrap()
}

#[test]
fn report_and_exclusive_export_use_the_same_candidates() {
    let source = capture("spectrum_analyzer.bin");
    let before = source.json().unwrap();
    let sid = source.analyze_sid(3., &AtomicBool::new(false)).unwrap();
    let data: serde_json::Value = serde_json::from_str(sid.json()).unwrap();
    let regions = data["candidates"].as_array().unwrap();
    assert!(!regions.is_empty());
    assert_eq!(
        from_capture_with_sid(&capture("rxmer.bin"), 7, Some(&sid))
            .unwrap_err()
            .code,
        "SidSource"
    );
    let view = from_capture_with_sid(&source, 7, Some(&sid)).unwrap();
    let table = view["blocks"]
        .as_array()
        .unwrap()
        .iter()
        .find(|b| b["id"] == "sid-regions-0")
        .unwrap();
    let rows = table["rows"].as_array().unwrap();
    assert_eq!(rows.len(), regions.len());
    for (row, candidate) in rows.iter().zip(regions) {
        for (index, key) in ["first_center_hz", "last_center_hz", "first_bin", "last_bin"]
            .iter()
            .enumerate()
        {
            assert_eq!(row[index + 1], candidate["ranges"][0][key].to_string());
        }
    }
    let temp = tempfile::tempdir().unwrap();
    let path = temp.path().join("report.json");
    sid.write_new(&path).unwrap();
    assert_eq!(sid.write_new(&path).unwrap_err().code, "Export");
    assert_eq!(source.write_json_new(&path).unwrap_err().code, "Export");
    assert_eq!(std::fs::read_to_string(path).unwrap(), sid.json());
    assert_eq!(before, source.json().unwrap());
}

#[test]
fn invalid_settings_cancellation_and_unrelated_sources_preserve_capture() {
    let source = capture("spectrum_analyzer.bin");
    assert!(source.analyze_sid(3., &AtomicBool::new(true)).is_err());
    assert!(source.analyze_sid(0., &AtomicBool::new(false)).is_err());
    assert!(capture("rxmer.bin")
        .analyze_sid(3., &AtomicBool::new(false))
        .is_err());
    assert!(source.chart_range(0, 100).is_ok());
}

#[test]
fn expanded_report_includes_both_attenuated_ranges() {
    let source = capture("../../../demos/spectrum-sid/expansion/dev/pass.bin");
    let sid = source
        .analyze_sid_evidence(3., &AtomicBool::new(false))
        .unwrap();
    let data: serde_json::Value = serde_json::from_str(sid.json()).unwrap();
    assert_eq!(data["schema_version"], "2.0");
    let report = from_capture_with_sid(&source, 7, Some(&sid)).unwrap();
    let rows = report["blocks"]
        .as_array()
        .unwrap()
        .iter()
        .find(|b| b["id"] == "sid-regions-0")
        .unwrap()["rows"]
        .as_array()
        .unwrap();
    assert_eq!(rows.iter().filter(|r| r[0] == "BandPass").count(), 2);
    assert!(source
        .analyze_sid_evidence(3., &AtomicBool::new(true))
        .is_err());
}
