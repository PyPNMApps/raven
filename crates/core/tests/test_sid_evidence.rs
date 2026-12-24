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
#[test]
fn paired_rise_preserves_bins_and_optional_allocation() {
    use pnm::pnm::analysis::downstream::sid::BinUse;
    let mut v = [-3500; 256];
    v[92..128].fill(-2900);
    let bytes = fixture(v);
    let clean = fixture([-3500; 256]);
    let mut mask = [BinUse::Downstream; 256];
    mask[..32].fill(BinUse::Excluded);
    let ctx = Context {
        bands: vec![evidence::Band {
            start_hz: 0,
            stop_hz: u32::MAX,
            name: "example".into(),
        }],
        ..Context::default()
    };
    let run = |b: &[u8]| {
        evidence::analyze(
            &decode(b),
            Some(&mask),
            Some(&decode(&clean)),
            Config::default(),
            ctx.clone(),
            &AtomicBool::new(false),
        )
        .unwrap()
    };
    let r = run(&bytes);
    for s in [Signature::ExcessBand, Signature::FloorRise] {
        let f = r
            .findings
            .iter()
            .find(|f| f.shape == Label::Additional(s))
            .unwrap();
        assert_eq!((f.ranges[0].first_bin, f.bin_count), (92, 36));
        assert_eq!(f.overlapping_bands, ["example"]);
        assert!((f.change_db - 6.).abs() < 0.01);
    }
    assert_eq!(count(&run(&fixture([-2900; 256])), Signature::FloorRise), 0);
    assert_eq!(count(&result(&bytes, ctx), Signature::FloorRise), 0);
}
#[test]
fn disjoint_stop_regions_and_planned_step() {
    let mut v = [-3500; 256];
    v[64..192].fill(-2300);
    let r = result(&fixture(v), Context::default());
    let f = r
        .findings
        .iter()
        .find(|f| f.shape == Label::Additional(Signature::BandPass))
        .unwrap();
    assert_eq!(
        (f.bin_count, f.ranges.len(), f.transitions.len()),
        (128, 2, 2)
    );
    assert!(f.center_hz.is_none());
    assert_eq!(f.depth_db, Some(12.));
    assert!(f.transitions[0].slope_db_per_mhz > 0.);
    let plan = Context {
        expected_step_db: Some(4.),
        ..Context::default()
    };
    v[64..].fill(-3100);
    assert_eq!(
        count(&result(&fixture(v), plan.clone()), Signature::LevelMismatch),
        0
    );
    v[64..].fill(-2500);
    let r = result(&fixture(v), plan);
    assert_eq!(
        r.findings
            .iter()
            .find(|f| f.shape == Label::Additional(Signature::LevelMismatch))
            .unwrap()
            .change_db,
        6.
    );
}
