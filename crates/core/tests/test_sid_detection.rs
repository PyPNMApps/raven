/*
 * Copyright 2026 RAVEN contributors
 * SPDX-License-Identifier: Apache-2.0
 */
//! Experimental SID tests with independent synthetic profiles on a fractional-Hz grid.
use pnm::pnm::{
    analysis::downstream::{
        impairments::{analyze, analyze_cancelable, AnalysisError, Config, Report, Shape, Status},
        sid::BinUse,
    },
    codec::{model::MeasurementFields, CodecDocument, CodecLimits},
    parser::{cm_spectrum_analysis::CmSpectrumAnalysis, parse_limits::ParseLimits},
};
use std::sync::atomic::AtomicBool;

fn fixture(levels: impl IntoIterator<Item = i16>) -> Vec<u8> {
    let limits = CodecLimits::default();
    let mut model = CodecDocument::from_bytes(pnm_fixtures::SPECTRUM, limits).unwrap();
    let MeasurementFields::Spectrum(s) = &mut model.measurement else {
        panic!("fixture family")
    };
    s.raw_amplitudes = levels.into_iter().flat_map(i16::to_be_bytes).collect();
    model.to_bytes(limits).unwrap()
}
fn decode(bytes: &[u8]) -> CmSpectrumAnalysis<'_> {
    CmSpectrumAnalysis::parse(bytes, ParseLimits::default()).unwrap()
}
fn run(bytes: &[u8]) -> Report {
    analyze(&decode(bytes), None, None, Config::default()).unwrap()
}

#[test]
fn clean_unknown_and_unpaired_loss_are_distinct() {
    let bytes = fixture([-3200; 128]);
    assert_eq!(run(&bytes).status, Status::NoCandidates);
    assert_eq!(
        analyze(
            &decode(&bytes),
            Some(&[BinUse::Unknown; 128]),
            None,
            Config::default()
        )
        .unwrap()
        .status,
        Status::InsufficientEvidence
    );
    let reference = fixture([-2200; 128]);
    let mut mask = [BinUse::Downstream; 128];
    mask[40..60].fill(BinUse::Unavailable);
    let report = analyze(
        &decode(&bytes),
        Some(&mask),
        Some(&decode(&reference)),
        Config::default(),
    )
    .unwrap();
    assert_eq!(report.unique_affected_bins, 108);
    assert_eq!(report.candidates.len(), 1);
    let c = &report.candidates[0];
    assert_eq!(c.shape, Shape::FlatLoss);
    assert_eq!(c.change_db, -10.);
    assert_eq!(c.ranges.len(), 2);
    assert_eq!((c.ranges[0].last_bin, c.ranges[1].first_bin), (39, 60));
}

#[test]
fn exact_plateau_edges_and_gap_controls() {
    let bytes = fixture((0..256).map(|i| {
        if (61..=127).contains(&i) {
            -3900
        } else {
            -2000
        }
    }));
    let report = run(&bytes);
    let c = &report.candidates[0];
    assert_eq!(c.shape, Shape::FilterLike);
    assert_eq!(report.unique_affected_bins, 67);
    let r = c.ranges[0];
    assert_eq!((r.first_bin, r.last_bin), (61, 127));
    assert_eq!(
        (r.first_center_hz, r.last_center_hz),
        (298051757, 299985351)
    );
    let mut mask = [BinUse::Downstream; 256];
    mask[61..=127].fill(BinUse::Excluded);
    assert_eq!(
        analyze(&decode(&bytes), Some(&mask), None, Config::default())
            .unwrap()
            .status,
        Status::NoCandidates
    );
}

#[test]
fn trend_reference_and_overlapping_periods() {
    let trend = fixture((0..512).map(|i| -2400 + 2 * i));
    let slope = run(&trend).candidates[0].slope_db_per_mhz.unwrap();
    assert!((slope - 0.6826666666666666).abs() < 1e-10);
    let cfg = Config {
        expected_slope_db_per_mhz: slope,
        ..Config::default()
    };
    assert_eq!(
        analyze(&decode(&trend), None, None, cfg).unwrap().status,
        Status::NoCandidates
    );
    let bytes = fixture((0..1024).map(|i| {
        let t = std::f64::consts::TAU * i as f64;
        (-2500. + i as f64 + 310. * (t / 128.).cos() + 200. * (t / 64.).sin()).round() as i16
    }));
    let r = run(&bytes);
    assert!(r.candidates.iter().any(|c| c.shape == Shape::Tilt));
    let peaks = &r
        .candidates
        .iter()
        .find(|c| c.shape == Shape::CompoundRipple)
        .unwrap()
        .periods_hz;
    assert!((peaks[0] - 3_750_000.).abs() < 1.);
    assert!((peaks[1] - 1_875_000.).abs() < 1.);
    assert_eq!(r.unique_affected_bins, 1024);
}

#[test]
fn stable_report_vocabulary_nonfinite_rejection_and_cancellation() {
    let bytes = fixture((0..256).map(|i| if i < 120 { -2200 } else { -1600 }));
    let source = decode(&bytes);
    let mut report = run(&bytes);
    let text = report.to_json().unwrap();
    assert_eq!(text, run(&bytes).to_json().unwrap());
    assert_eq!(report, serde_json::from_str::<Report>(&text).unwrap());
    assert!(text.contains("\"maturity\":\"experimental\""));
    assert!(serde_json::from_str::<Report>(&text.replace("\"1.0\"", "\"2.0\"")).is_err());
    report.candidates[0].change_db = f64::NAN;
    assert!(report.to_json().is_err());
    let mut other = source.clone();
    other.channel_id = other.channel_id.wrapping_add(1);
    assert_eq!(
        analyze(&source, None, Some(&other), Config::default()).unwrap_err(),
        AnalysisError::IncompatibleReference
    );
    assert_eq!(
        analyze(
            &source,
            None,
            None,
            Config {
                min_change_db: f64::INFINITY,
                ..Config::default()
            }
        )
        .unwrap_err(),
        AnalysisError::InvalidConfiguration
    );
    assert_eq!(
        analyze_cancelable(
            &source,
            None,
            None,
            Config::default(),
            &AtomicBool::new(true)
        )
        .unwrap_err(),
        AnalysisError::Canceled
    );
}

#[test]
fn no_unbounded_candidate_growth() {
    let bytes = fixture((0..8192).map(|i| if (i / 16) % 2 == 0 { -2200 } else { -1200 }));
    let r = run(&bytes);
    assert_eq!(r.status, Status::Truncated);
    assert_eq!(r.candidates.len(), 128);
    assert!(r.unique_affected_bins <= 8192);
}
