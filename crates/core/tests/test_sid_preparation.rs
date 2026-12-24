/*
 * Copyright 2026 RAVEN contributors
 * SPDX-License-Identifier: Apache-2.0
 */
//! Independent numerical checks for experimental downstream SID input preparation.
use pnm::pnm::{
    analysis::downstream::sid::{prepare, BinUse::*, PreparationError::*},
    codec::{model::MeasurementFields, CodecDocument, CodecLimits},
    parser::{cm_spectrum_analysis::CmSpectrumAnalysis, parse_limits::ParseLimits},
};

fn spectrum(levels: &[i16], span: u32, enbw: u16) -> Vec<u8> {
    let limits = CodecLimits::default();
    let mut doc = CodecDocument::from_bytes(pnm_fixtures::SPECTRUM, limits).unwrap();
    let MeasurementFields::Spectrum(fields) = &mut doc.measurement else {
        panic!("PNN9 fixture")
    };
    fields.first_center_hz = 400_000_000;
    fields.last_center_hz = 400_000_000 + span;
    fields.segment_span_hz = span;
    fields.bins_per_segment = 4;
    fields.encoded_enbw = enbw;
    fields.raw_amplitudes = levels.iter().flat_map(|v| v.to_be_bytes()).collect();
    doc.to_bytes(limits).unwrap()
}

fn decode(bytes: &[u8]) -> CmSpectrumAnalysis<'_> {
    CmSpectrumAnalysis::parse(bytes, ParseLimits::default()).unwrap()
}

#[test]
fn fractional_spacing_partial_segment_and_linear_power() {
    // Two complete windows separated by an excluded sample. 10/4 = 2.5 Hz.
    let bytes = spectrum(&[0, 1000, 0, i16::MAX, -1000, -1000, -1000], 10, 110);
    let untouched = bytes.clone();
    let capture = decode(&bytes);
    let mut mask = [Downstream; 7];
    mask[3] = Excluded;
    let out = prepare(&capture, &mask, 5).unwrap();
    assert_eq!(out.window_bins, 3);
    assert_eq!(
        out.centers_hz,
        [399999996, 399999998, 400000001, 400000003, 400000006, 400000008, 400000011]
    );
    assert_eq!(out.measured_dbmv, [0., 10., 0., 327.67, -10., -10., -10.]);
    assert_eq!(out.selection, mask);
    // 10 log10((1 + 10 + 1)/3), allowing floating log roundoff only.
    assert!((out.smoothed_dbmv[1].unwrap() - 6.020599913279624).abs() < 1e-12);
    assert!((out.smoothed_dbmv[5].unwrap() + 10.).abs() < 1e-12);
    for i in [0, 2, 3, 4, 6] {
        assert_eq!(out.smoothed_dbmv[i], None);
    }
    assert_eq!(bytes, untouched);
}

#[test]
fn gaps_do_not_mix_levels_or_create_edge_evidence() {
    for gap in [Unavailable, Excluded, Unknown] {
        let mut mask = [Downstream; 8];
        mask[2] = gap;
        for value in [i16::MIN, i16::MAX] {
            let bytes = spectrum(
                &[2500, 2500, value, -2000, -2000, -2000, -2000, -2000],
                100,
                110,
            );
            let out = prepare(&decode(&bytes), &mask, 50).unwrap();
            assert!(out.smoothed_dbmv[..4].iter().all(Option::is_none));
            assert!(out.smoothed_dbmv[4..7]
                .iter()
                .all(|v| (v.unwrap() + 20.).abs() < 1e-12));
            assert_eq!(out.smoothed_dbmv[7], None);
            assert_eq!(out.measured_dbmv[2], f64::from(value) / 100.);
        }
    }
}

#[test]
fn window_span_and_rbw_control_support_independently() {
    let mask = [Downstream; 7];
    for (enbw, width, points) in [(100, 50, 3), (100, 51, 5), (300, 50, 5), (100, 101, 7)] {
        let bytes = spectrum(&[0; 7], 100, enbw);
        let out = prepare(&decode(&bytes), &mask, width).unwrap();
        assert_eq!(out.window_bins, points);
        assert_eq!(out.smoothed_dbmv.iter().flatten().count(), 8 - points);
    }
}

#[test]
fn abstains_on_unknown_or_insufficient_observations() {
    let bytes = spectrum(&[0; 7], 100, 100);
    let capture = decode(&bytes);
    for mask in [
        [Unknown; 7],
        [Excluded; 7],
        [Unavailable; 7],
        [
            Downstream,
            Downstream,
            Unknown,
            Downstream,
            Unavailable,
            Downstream,
            Downstream,
        ],
    ] {
        assert_eq!(
            prepare(&capture, &mask, 1).unwrap_err(),
            InsufficientEvidence
        );
    }
    assert_eq!(
        prepare(&capture, &[Downstream; 7], u32::MAX).unwrap_err(),
        InsufficientEvidence
    );
    assert_eq!(
        prepare(&capture, &[Downstream; 6], 50).unwrap_err(),
        MaskLength
    );
    assert_eq!(
        prepare(&capture, &[Downstream; 7], 0).unwrap_err(),
        ZeroSpan
    );
}

#[test]
fn rejects_bad_acquisition_and_overlong_segment_data() {
    for (span, enbw, error) in [(3, 110, InvalidGrid), (100, 0, InvalidBandwidth)] {
        let bytes = spectrum(&[0; 7], span, enbw);
        assert_eq!(
            prepare(&decode(&bytes), &[Downstream; 7], 50).unwrap_err(),
            error
        );
    }
    let bytes = spectrum(&[0; 9], 100, 110);
    assert_eq!(
        prepare(&decode(&bytes), &[Downstream; 9], 50).unwrap_err(),
        InvalidGrid
    );
}

#[test]
fn existing_capture_preserves_metadata_and_original_order() {
    let capture = decode(pnm_fixtures::SPECTRUM);
    let mut mask = vec![Unknown; 20736];
    mask[5070..=11568].fill(Downstream);
    let out = prepare(&capture, &mask, 150_000).unwrap();
    assert_eq!(out.window_bins, 7);
    assert_eq!(out.acquisition.window_function, capture.window_function);
    assert_eq!(out.acquisition.mac_address, capture.mac_address);
    assert_eq!(out.acquisition.bin_spacing_hz(), 29296.875);
    assert_eq!(out.capture_time, 5071269);
    assert_eq!(out.centers_hz[5070], 444799804);
    assert_eq!(out.centers_hz[20735], 903735351);
    assert_eq!(
        out.measured_dbmv,
        capture.amplitudes_db().collect::<Vec<_>>()
    );
    assert_eq!(
        out.smoothed_dbmv.iter().position(Option::is_some),
        Some(5073)
    );
    assert_eq!(
        out.smoothed_dbmv.iter().rposition(Option::is_some),
        Some(11565)
    );
}

#[test]
fn sample_budget_is_checked_before_allocating_the_grid() {
    let limits = CodecLimits {
        max_samples: 65_537,
        ..CodecLimits::default()
    };
    let mut doc = CodecDocument::from_bytes(pnm_fixtures::SPECTRUM, limits).unwrap();
    let MeasurementFields::Spectrum(fields) = &mut doc.measurement else {
        panic!("PNN9 fixture")
    };
    fields.raw_amplitudes.resize(65_537 * 2, 0);
    fields.last_center_hz = fields.first_center_hz + 256 * fields.segment_span_hz;
    let bytes = doc.to_bytes(limits).unwrap();
    let capture = CmSpectrumAnalysis::parse(
        &bytes,
        ParseLimits {
            max_samples: 65_537,
        },
    )
    .unwrap();
    assert_eq!(prepare(&capture, &[], 1000).unwrap_err(), SampleLimit);
}

#[test]
fn window_codes_are_preserved_without_inferring_a_new_bandwidth() {
    let bytes = spectrum(&[0; 7], 100, 110);
    let mut capture = decode(&bytes);
    let mask = [Downstream; 7];
    let first = prepare(&capture, &mask, 50).unwrap();
    // Metadata-only perturbation. No physical window is assigned to this code.
    capture.window_function = u16::MAX;
    let other = prepare(&capture, &mask, 50).unwrap();
    assert_ne!(
        first.acquisition.window_function,
        other.acquisition.window_function
    );
    assert_eq!(other.acquisition.window_function, u16::MAX);
    assert_eq!(first.smoothed_dbmv, other.smoothed_dbmv);
}
