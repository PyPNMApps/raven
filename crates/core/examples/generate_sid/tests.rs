/*
 * Copyright 2026 RAVEN contributors
 * SPDX-License-Identifier: Apache-2.0
 */
//! Codec and numerical checks independent of any classifier.
use super::*;
use pnm::pnm::{
    analysis::spectrum::GroupKey,
    parser::{cm_spectrum_analysis::CmSpectrumAnalysis, parse_limits::ParseLimits},
};
use std::collections::BTreeSet;

#[test]
fn deterministic_corpus_survives_native_and_lossless_round_trips() -> Result<()> {
    let mut names = BTreeSet::new();
    for case in catalog() {
        assert!(names.insert(case.name));
        let (bytes, text) = generate(&case)?;
        assert_eq!(generate(&case)?, (bytes.clone(), text.clone()));
        let manifest: serde_json::Value = serde_json::from_slice(&text)?;
        let limits = CodecLimits::default();
        let doc = CodecDocument::from_bytes(&bytes, limits)?;
        let json = doc.to_json(limits)?;
        assert_eq!(
            CodecDocument::from_json(&json, limits)?.to_bytes(limits)?,
            bytes
        );
        let capture = CmSpectrumAnalysis::parse(&bytes, ParseLimits::default())?;
        let key = GroupKey::from_capture(&capture);
        let hz = key.frequencies_hz()?;
        assert_eq!(manifest["name"], case.name);
        assert_eq!(manifest["bin_count"], hz.len());
        assert_eq!(manifest["start_center_hz"], hz[0]);
        assert_eq!(manifest["stop_center_hz"], *hz.last().unwrap());
        assert_eq!(manifest["window_code"], key.window_function);
        assert!(
            (manifest["rbw_hz"].as_f64().unwrap() - key.resolution_bandwidth_hz().unwrap()).abs()
                < 1e-8
        );
        for group in ["injections", "context"] {
            for region in manifest[group].as_array().unwrap() {
                let first = region["first_bin"].as_u64().unwrap() as usize;
                let last = region["last_bin"].as_u64().unwrap() as usize;
                assert!(first < last);
                assert_eq!(region["first_center_hz"], hz[first]);
                assert_eq!(region["last_center_hz"], hz[last]);
            }
        }
    }
    assert_eq!(names.len(), 21);
    Ok(())
}

fn levels(name: &str) -> Vec<f64> {
    let c = catalog().into_iter().find(|c| c.name == name).unwrap();
    let (bytes, _) = generate(&c).unwrap();
    let capture = CmSpectrumAnalysis::parse(&bytes, ParseLimits::default()).unwrap();
    capture.amplitudes_db().collect()
}

#[test]
fn independent_injection_landmarks_and_controls() {
    let clean = levels("01-clean");
    assert_eq!(clean.len(), 4096);
    assert!(clean.iter().all(|x| (-22.15..=-21.85).contains(x)));
    for (name, bin, delta) in [
        ("02-positive-tilt", 4095, 9.),
        ("03-negative-tilt", 4095, -11.),
        ("04-roll-off", 4095, -17.),
        ("05-roll-on", 0, -16.),
        ("06-flat-loss", 2048, -8.),
        ("07-narrow-suckout", 1140, -12.),
        ("08-wide-suckout", 2000, -14.),
        ("09-resonant-peaking", 2800, 9.),
        ("10-ingress", 1910, -11.),
        ("11-floor-elevation", 1600, -30.),
        ("12-ripple", 128, -2.5),
        ("13-compound-ripple", 0, 3.9),
        ("14-filter", 2100, -25.),
        ("15-adjacency", 2048, 6.),
        ("17-gap", 1600, -48.),
        ("18-channel-plan", 1910, -46.),
    ] {
        assert!(
            (levels(name)[bin] - clean[bin] - delta).abs() < 1e-8,
            "{name}"
        );
    }
    assert_eq!(levels("19-expected-tilt"), levels("02-positive-tilt"));
    assert_eq!(levels("21-coarse-grid").len(), 2048);
    assert!(levels("20-noise").iter().any(|v| (*v + 22.).abs() > 0.5));
    let mixed = levels("16-mixed");
    let tilt = levels("02-positive-tilt");
    let notch = levels("08-wide-suckout");
    let ripple = levels("12-ripple");
    for i in 0..4096 {
        let expected = tilt[i] + notch[i] + ripple[i] - 2. * clean[i];
        assert!((mixed[i] - expected).abs() <= 0.030001);
    }
}

#[test]
fn controlled_shape_recovery_and_context_controls() -> Result<()> {
    use pnm::pnm::analysis::downstream::{
        impairments::{analyze, Config, Shape::*},
        sid::BinUse,
    };
    // Expectations are defined by the independent injection catalog, not a saved detector output.
    let cases = catalog();
    let expected = [
        vec![],
        vec![Tilt],
        vec![Tilt],
        vec![RollOff],
        vec![RollOn],
        vec![FlatLoss],
        vec![Suckout],
        vec![Suckout],
        vec![Peaking],
        vec![NarrowbandIngress],
        vec![FloorElevation],
        vec![Ripple],
        vec![CompoundRipple],
        vec![FilterLike],
        vec![Adjacency],
        vec![Tilt, Suckout, Ripple],
        vec![],
        vec![],
        vec![],
        vec![],
        vec![],
    ];
    assert_eq!(cases.len(), expected.len());
    for (case, mut labels) in cases.iter().zip(expected) {
        let (bytes, _) = generate(case)?;
        let source = CmSpectrumAnalysis::parse(&bytes, ParseLimits::default())?;
        let reference = match case.name {
            "06-flat-loss" => Some(generate(&cases[0])?.0),
            "11-floor-elevation" => Some(generate(&cases[16])?.0),
            _ => None,
        };
        let paired = reference
            .as_deref()
            .map(|b| CmSpectrumAnalysis::parse(b, ParseLimits::default()))
            .transpose()?;
        let mut mask = vec![BinUse::Downstream; case.count() as usize];
        let mut cfg = Config::default();
        if case.name == "18-channel-plan" {
            // Supplied boundaries and exclusions are known to the caller.
            for edge in [960, 3072] {
                mask[edge] = BinUse::Excluded;
            }
            mask[1900..=1980].fill(BinUse::Excluded);
        }
        if case.name == "19-expected-tilt" {
            cfg.expected_slope_db_per_mhz = 9. / 102.375;
        }
        let report = analyze(&source, Some(&mask), paired.as_ref(), cfg).unwrap();
        let mut actual: Vec<_> = report.candidates.iter().map(|c| c.shape).collect();
        actual.sort();
        labels.sort();
        assert_eq!(actual, labels, "{}", case.name);
    }
    Ok(())
}
