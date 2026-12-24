/*
 * Copyright 2026 RAVEN contributors
 * SPDX-License-Identifier: Apache-2.0
 */
//! Development-only experimental FBC corpus. Injection plans precede synthesis.
//! Run with a new destination directory. No detector or application dependency.
mod expansion;
mod plan;
use plan::{catalog, measured, Case};
use pnm::pnm::codec::{model::MeasurementFields, CodecDocument, CodecLimits};
use serde::Serialize;
use std::{error::Error, fs, path::PathBuf};

type Result<T> = std::result::Result<T, Box<dyn Error>>;
const START_HZ: u32 = 300_000_000;
const SPAN_HZ: u32 = 6_400_000;
const SEGMENTS: u32 = 16;
const BASE_DBMV: f64 = -22.0;
const SEED: u32 = 240404;

#[derive(Serialize)]
struct Truth<'a> {
    generator_revision: u16,
    synthetic: bool,
    measurement: &'a str,
    seed: u32,
    baseline_dbmv: f64,
    start_center_hz: u32,
    stop_center_hz: u32,
    bin_count: u32,
    spacing_hz: u32,
    rbw_hz: f64,
    window_code: u16,
    segment_span_hz: u32,
    capture_time: Option<u32>,
    #[serde(flatten)]
    case: &'a Case,
}

fn generate(case: &Case) -> Result<(Vec<u8>, Vec<u8>)> {
    let limits = CodecLimits::default();
    // Preserve the sanitized fixture's signature, version, MAC and window.
    let mut doc = CodecDocument::from_bytes(pnm_fixtures::SPECTRUM, limits)?;
    let MeasurementFields::Spectrum(fields) = &mut doc.measurement else {
        return Err("Expected a spectrum template".into());
    };
    let count = case.count();
    let spacing = case.spacing();
    fields.first_center_hz = START_HZ + SPAN_HZ / 2;
    fields.last_center_hz = fields.first_center_hz + (SEGMENTS - 1) * SPAN_HZ;
    fields.segment_span_hz = SPAN_HZ;
    fields.bins_per_segment = case.bins;
    let truth = Truth {
        generator_revision: 1,
        synthetic: true,
        measurement: "PNN9",
        seed: SEED,
        baseline_dbmv: BASE_DBMV,
        start_center_hz: case.center(0),
        stop_center_hz: case.center(count - 1),
        bin_count: count,
        spacing_hz: spacing,
        rbw_hz: f64::from(spacing) * f64::from(fields.encoded_enbw) / 100.0,
        window_code: fields.window_code,
        segment_span_hz: SPAN_HZ,
        capture_time: doc.header.capture_time,
        case,
    };
    let manifest = serde_json::to_vec_pretty(&truth)?;
    let mut state = SEED;
    fields.raw_amplitudes.clear();
    for bin in 0..count {
        // Fixed integer sequence, shared by reference and impairment pairs.
        state = state.wrapping_mul(1664525).wrapping_add(1013904223);
        let noise = (f64::from(state) / f64::from(u32::MAX) * 2.0 - 1.0) * case.noise_peak_db;
        let delta: f64 = case
            .injections
            .iter()
            .chain(&case.context)
            .map(|s| s.value(bin))
            .sum();
        let raw = ((BASE_DBMV + noise + delta) * 100.0).round();
        if !(f64::from(i16::MIN)..=f64::from(i16::MAX)).contains(&raw) {
            return Err("Unrepresentable PNN9 level".into());
        }
        fields.raw_amplitudes.extend((raw as i16).to_be_bytes());
    }
    Ok((doc.to_bytes(limits)?, manifest))
}

fn main() -> Result<()> {
    let path = PathBuf::from(
        std::env::args_os()
            .nth(1)
            .ok_or("Supply a new output directory")?,
    );
    let mut args = std::env::args_os().skip(2);
    let mode = args.next();
    if mode.as_deref() == Some(std::ffi::OsStr::new("--expansion")) {
        if args.next().is_some() {
            return Err("Unexpected argument".into());
        }
        return expansion::write(&path);
    }
    let measured = match mode.as_deref() {
        None => false,
        Some(arg) if arg == "--measured" && args.next().is_none() => true,
        _ => return Err("Expected a new output directory and optional --measured".into()),
    };
    fs::create_dir(&path)?;
    if measured {
        return measured::write(&path);
    }
    for case in catalog() {
        let (capture, manifest) = generate(&case)?;
        fs::write(path.join(format!("{}.bin", case.name)), capture)?;
        fs::write(path.join(format!("{}.truth.json", case.name)), manifest)?;
    }
    Ok(())
}

#[cfg(test)]
mod tests;
