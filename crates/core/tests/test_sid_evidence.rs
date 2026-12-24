/*
 * Copyright 2026 RAVEN contributors
 * SPDX-License-Identifier: Apache-2.0
 */
//! Experimental SID tests with independent synthetic profiles on a fractional-Hz grid.
use pnm::pnm::{
    analysis::downstream::impairments::{
        analyze,
        evidence::{self, Context, Evidence, Label, Signature},
        AnalysisError, Config,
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
fn result(bytes: &[u8], ctx: Context) -> Evidence {
    evidence::analyze(
        &decode(bytes),
        None,
        None,
        Config::default(),
        ctx,
        &AtomicBool::new(false),
    )
    .unwrap()
}
fn count(r: &Evidence, s: Signature) -> usize {
    r.findings
        .iter()
        .filter(|f| f.shape == Label::Additional(s))
        .count()
}

#[test]
fn changing_period_requires_repeat_support() {
    for drift in [0., 0.7] {
        let bytes = fixture((0..1024).map(|i| {
            let x = i as f64 / 1024.;
            (-3000. - 600. * x + 350. * (std::f64::consts::TAU * 20. * (x + drift * x * x)).cos())
                .round() as i16
        }));
        let r = result(&bytes, Context::default());
        assert_eq!(count(&r, Signature::IrregularWave), usize::from(drift > 0.));
        assert_eq!(
            r.baseline.to_json().unwrap(),
            analyze(&decode(&bytes), None, None, Config::default())
                .unwrap()
                .to_json()
                .unwrap()
        );
        assert_eq!(
            r.to_json().unwrap(),
            result(&bytes, Context::default()).to_json().unwrap()
        );
    }
}
#[test]
fn malformed_context_and_cancellation() {
    let bytes = fixture([-3000; 128]);
    let run = |ctx, c| {
        evidence::analyze(
            &decode(&bytes),
            None,
            None,
            Config::default(),
            ctx,
            &AtomicBool::new(c),
        )
    };
    assert!(matches!(
        run(
            Context {
                carriers_hz: vec![0],
                ..Context::default()
            },
            false
        ),
        Err(AnalysisError::InvalidConfiguration)
    ));
    assert!(run(Context::default(), true).is_err());
}
