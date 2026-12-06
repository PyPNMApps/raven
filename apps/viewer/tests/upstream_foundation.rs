/*
 * Copyright 2026 PNM Viewer contributors
 * SPDX-License-Identifier: GPL-3.0-only
 */
//! Curated synthetic inputs exercise existing viewer and comparison contracts.
use std::path::Path;
use viewer::{
    capture::Capture, measurements::upstream_pre_equalization::comparison::CorrectionMode,
};

#[test]
fn coherent_upstream_demos_plot_and_only_pnn7_can_be_a_last_update() {
    let root = Path::new(pnm_fixtures::UPSTREAM_FOUNDATION_DIRECTORY);
    for name in [
        "rxmer-baseline.bin",
        "pre-eq-a-current.bin",
        "pre-eq-b-current.bin",
        "pre-eq-b-last-update.bin",
    ] {
        let capture = Capture::read(&root.join(name)).unwrap();
        let metadata = capture.chart_metadata().unwrap();
        assert_eq!(metadata.sample_count, 3800);
        let viewport = capture.chart_range(0, 3800).unwrap();
        assert!(viewport.points.len() <= 1024);
        assert_eq!(viewport.points[0].frequency_hz, 13_700_000);
        assert_eq!(viewport.points.last().unwrap().frequency_hz, 108_675_000);
    }
    let original = Capture::read(&root.join("pre-eq-a-current.bin")).unwrap();
    let other_current = Capture::read(&root.join("pre-eq-b-current.bin")).unwrap();
    let last = Capture::read(&root.join("pre-eq-b-last-update.bin")).unwrap();
    assert!(original.pre_eq_precheck(&other_current).is_err());
    assert!(original.pre_eq_precheck(&last).is_ok());
    let result = original.pre_eq_compare(&last, CorrectionMode::Set).unwrap();
    assert_eq!(result.points.len(), 3800);
    assert!(result.summary.original_magnitude_span_db.unwrap().abs() < 1e-12);
}
