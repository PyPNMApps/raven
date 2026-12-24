/*
 * Copyright 2026 RAVEN contributors
 * SPDX-License-Identifier: Apache-2.0
 */
//! Controlled dB changes to copies of the single sanitized spectrum example.
//! Background features have no diagnostic labels. Only the injected deltas are known.
use super::{regions, Profile, Region};
use crate::Result;
use pnm::pnm::{
    analysis::spectrum::GroupKey,
    codec::{model::MeasurementFields, CodecDocument, CodecLimits},
    parser::{cm_spectrum_analysis::CmSpectrumAnalysis, parse_limits::ParseLimits},
};
use serde::Serialize;
use std::{fs, path::Path};

#[derive(Serialize)]
struct Plan {
    name: &'static str,
    interpretation: &'static str,
    injections: Vec<Region>,
}

fn plans(hz: &[u32]) -> Vec<Plan> {
    use Profile::*;
    let shape = regions(|i| hz[i as usize]);
    // Fixed source-specific supports. The low and high edges are in the large
    // occupied block. Place ingress and raised floor in separate quiet regions.
    let tilt = || shape("positive tilt", Ramp, 5070, 18117, 12., None);
    let notch = || shape("suckout", Bell, 8000, 9600, -18., None);
    let ripple = || shape("ripple", Cosine, 11726, 18117, 5., Some(15_000_000));
    let mut cases = Vec::new();
    let mut add = |name, interpretation, injections| {
        cases.push(Plan {
            name,
            interpretation,
            injections,
        })
    };
    add(
        "01-reference",
        "Original sanitized example with no injection. Background condition unknown.",
        vec![],
    );
    add(
        "02-positive-tilt",
        "Rising offset across the main occupied band and its internal gap.",
        vec![tilt()],
    );
    add(
        "03-negative-tilt",
        "Falling offset across the same span.",
        vec![shape("negative tilt", Ramp, 5070, 18117, -12., None)],
    );
    add(
        "04-roll-off",
        "Attenuation toward the upper occupied edge.",
        vec![shape("roll-off", Ramp, 15700, 18117, -20., None)],
    );
    add(
        "05-roll-on",
        "Attenuation toward the lower occupied edge.",
        vec![shape("roll-on", ReverseRamp, 5070, 7300, -20., None)],
    );
    add(
        "06-flat-loss",
        "Uniform attenuation across the whole capture. Compare the level axis to the original.",
        vec![shape("flat loss", Step, 0, 20735, -8., None)],
    );
    add(
        "07-narrow-suckout",
        "Localized notch in the lower occupied block.",
        vec![shape("suckout", Bell, 7200, 7400, -22., None)],
    );
    add(
        "08-wide-suckout",
        "Broad notch in the lower occupied block.",
        vec![notch()],
    );
    add(
        "09-resonant-peaking",
        "Smooth peak on the upper block.",
        vec![shape("peaking", Bell, 13000, 13800, 14., None)],
    );
    add(
        "10-ingress",
        "Narrow peak in the low-frequency floor.",
        vec![shape("narrowband ingress", Bell, 2800, 2912, 40., None)],
    );
    add(
        "11-floor-elevation",
        "Raised floor beyond the upper occupied edge.",
        vec![shape("floor elevation", Step, 18400, 20400, 16., None)],
    );
    add(
        "12-ripple",
        "One periodic component on the upper block.",
        vec![ripple()],
    );
    add(
        "13-compound-ripple",
        "Two overlapping periods on the upper block.",
        vec![
            ripple(),
            shape("ripple", Cosine, 11726, 18117, 3., Some(6_000_000)),
        ],
    );
    add(
        "14-filter",
        "Bounded attenuation inside an occupied block.",
        vec![shape(
            "filter-like attenuation",
            Step,
            8400,
            10400,
            -28.,
            None,
        )],
    );
    add(
        "15-adjacency",
        "Level step within the upper block. The precise channel plan is unknown.",
        vec![shape("adjacency", Step, 15100, 18117, 8., None)],
    );
    add(
        "16-mixed",
        "Slope across both blocks, a broad depression below the gap and ripple above it.",
        vec![tilt(), notch(), ripple()],
    );
    cases
}

#[derive(Serialize)]
struct Manifest<'a> {
    generator_revision: u16,
    source: &'static str,
    synthetic: bool,
    measurement: &'static str,
    capture_time: Option<u32>,
    acquisition: &'a GroupKey,
    bin_count: usize,
    spacing_hz: f64,
    rbw_hz: f64,
    #[serde(flatten)]
    plan: &'a Plan,
}

fn inject(doc: &CodecDocument, plan: &Plan) -> Result<Vec<u8>> {
    let mut copy = doc.clone();
    let MeasurementFields::Spectrum(fields) = &mut copy.measurement else {
        return Err("Expected PNN9".into());
    };
    for (i, raw) in fields
        .raw_amplitudes
        .as_chunks_mut::<2>()
        .0
        .iter_mut()
        .enumerate()
    {
        let delta: f64 = plan.injections.iter().map(|r| r.value(i as u32)).sum();
        let original = i16::from_be_bytes(*raw);
        let value = i16::try_from(i32::from(original) + (delta * 100.).round() as i32)?;
        raw.copy_from_slice(&value.to_be_bytes());
    }
    Ok(copy.to_bytes(CodecLimits::default())?)
}

pub(crate) fn write(path: &Path) -> Result<()> {
    let source = pnm_fixtures::SPECTRUM;
    let doc = CodecDocument::from_bytes(source, CodecLimits::default())?;
    let capture = CmSpectrumAnalysis::parse(source, ParseLimits::default())?;
    let key = GroupKey::from_capture(&capture);
    let hz = key.frequencies_hz()?;
    if (
        hz.len(),
        key.first_segment_center_hz,
        key.last_segment_center_hz,
        key.segment_span_hz,
        key.bins_per_segment,
    ) != (20736, 300_000_000, 900_000_000, 7_500_000, 256)
    {
        return Err("Recheck the injection supports against the changed FBC fixture".into());
    }
    for plan in plans(&hz) {
        let truth = Manifest {
            generator_revision: 1,
            source: "pypnm/tests/files/spectrum_analyzer.bin",
            synthetic: !plan.injections.is_empty(),
            measurement: "PNN9",
            capture_time: doc.header.capture_time,
            acquisition: &key,
            bin_count: hz.len(),
            spacing_hz: key.bin_spacing_hz(),
            rbw_hz: key.resolution_bandwidth_hz().ok_or("Invalid RBW")?,
            plan: &plan,
        };
        let binary = inject(&doc, &plan)?;
        fs::write(path.join(format!("{}.bin", plan.name)), binary)?;
        fs::write(
            path.join(format!("{}.truth.json", plan.name)),
            serde_json::to_vec_pretty(&truth)?,
        )?;
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn preserves_original_fields_and_samples_outside_support() -> Result<()> {
        let source = pnm_fixtures::SPECTRUM;
        let limits = CodecLimits::default();
        let doc = CodecDocument::from_bytes(source, limits)?;
        let capture = CmSpectrumAnalysis::parse(source, ParseLimits::default())?;
        let hz = GroupKey::from_capture(&capture).frequencies_hz()?;
        let cases = plans(&hz);
        assert_eq!(cases.len(), 16);
        for plan in cases {
            let bytes = inject(&doc, &plan)?;
            assert_eq!(bytes, inject(&doc, &plan)?);
            assert_eq!(bytes == source, plan.injections.is_empty());
            let decoded = CodecDocument::from_bytes(&bytes, limits)?;
            assert_eq!(decoded.to_bytes(limits)?, bytes);
            assert_eq!(
                CodecDocument::from_json(&decoded.to_json(limits)?, limits)?.to_bytes(limits)?,
                bytes
            );
            let mut restored = decoded;
            let MeasurementFields::Spectrum(fields) = &mut restored.measurement else {
                panic!("wrong measurement")
            };
            for (i, (before, after)) in capture
                .raw_values()
                .as_chunks::<2>()
                .0
                .iter()
                .zip(fields.raw_amplitudes.as_chunks::<2>().0.iter())
                .enumerate()
            {
                if !plan
                    .injections
                    .iter()
                    .any(|r| (r.first_bin..=r.last_bin).contains(&(i as u32)))
                {
                    assert_eq!(before, after, "{} bin {i}", plan.name);
                }
            }
            assert_eq!(fields.raw_amplitudes.len(), capture.raw_values().len());
            fields.raw_amplitudes.copy_from_slice(capture.raw_values());
            assert_eq!(restored, doc);
        }
        Ok(())
    }

    #[test]
    fn known_offsets_relative_to_measured_levels() -> Result<()> {
        let source = pnm_fixtures::SPECTRUM;
        let doc = CodecDocument::from_bytes(source, CodecLimits::default())?;
        let original = CmSpectrumAnalysis::parse(source, ParseLimits::default())?;
        let hz = GroupKey::from_capture(&original).frequencies_hz()?;
        let cases = plans(&hz);
        for (name, index, db) in [
            ("02-positive-tilt", 18117, 12.),
            ("03-negative-tilt", 18117, -12.),
            ("04-roll-off", 18117, -20.),
            ("05-roll-on", 5070, -20.),
            ("06-flat-loss", 0, -8.),
            ("07-narrow-suckout", 7300, -22.),
            ("08-wide-suckout", 8800, -18.),
            ("09-resonant-peaking", 13400, 14.),
            ("10-ingress", 2856, 40.),
            ("11-floor-elevation", 19000, 16.),
            ("12-ripple", 11726, 5.),
            ("13-compound-ripple", 11726, 8.),
            ("14-filter", 9400, -28.),
            ("15-adjacency", 15100, 8.),
            ("16-mixed", 8800, -14.57),
        ] {
            let plan = cases.iter().find(|p| p.name == name).unwrap();
            let bytes = inject(&doc, plan)?;
            let modified = CmSpectrumAnalysis::parse(&bytes, ParseLimits::default())?;
            let change = modified.amplitudes_db().nth(index).unwrap()
                - original.amplitudes_db().nth(index).unwrap();
            assert!((change - db).abs() < 1e-9, "{name} {change}");
        }
        Ok(())
    }
}
