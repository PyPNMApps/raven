/*
 * Copyright 2026 RAVEN contributors
 * SPDX-License-Identifier: Apache-2.0
 */
//! Experimental revision 2 injection plans. Never consult a detector.
use super::*;
use pnm::pnm::{
    analysis::spectrum::GroupKey,
    parser::{cm_spectrum_analysis::CmSpectrumAnalysis, parse_limits::ParseLimits},
};
use std::{f64::consts::TAU, path::Path};

const SOURCE: &str = "db6c9e5b38eef9de5b36e25989f7d592191c8626c65e8d0c08c58af511e9a1a4";
const CASES: &[&str] = &[
    "clean",
    "chirp",
    "envelope",
    "excess",
    "floor",
    "low",
    "high",
    "pass",
    "stop",
    "planned",
    "adjacent",
    "aligned",
    "linear",
    "polynomial",
    "mixed",
    "thermal",
    "partial",
    "docsis31",
    "docsis40",
    "mild",
    "gain",
    "slope",
    "multiple",
    "gap",
];

#[derive(Serialize)]
struct Injection {
    observable: &'static str,
    first_bin: usize,
    last_bin: usize,
    first_center_hz: u32,
    last_center_hz: u32,
    change_db: Option<f64>,
}
#[derive(Serialize)]
struct Manifest {
    generator_revision: u8,
    synthetic: bool,
    split: &'static str,
    name: &'static str,
    source_sha256: &'static str,
    seed: u32,
    bin_count: usize,
    spacing_hz: f64,
    first_hz: u32,
    window_code: u16,
    rbw_hz: f64,
    model: String,
    ambiguity: &'static str,
    injections: Vec<Injection>,
    controls: Vec<Injection>,
    carriers_hz: Vec<u32>,
    expected_step_db: Option<f64>,
    reference: Option<&'static str>,
}

// Direct rectangular DFT on coherent tone bins. Power-add a -70 dBmV floor.
fn waveform(carriers: &[u32], step: u32, start: u32, n: usize, nonlinear: bool) -> Vec<f64> {
    let signal: Vec<_> = (0..4096)
        .map(|j| {
            let x = carriers
                .iter()
                .map(|&f| (TAU * f64::from(f / step) * f64::from(j) / 4096.).cos())
                .sum::<f64>()
                * 0.4;
            if nonlinear {
                x + 0.4 * x * x + 0.2 * x * x * x
            } else {
                x
            }
        })
        .collect();
    (0..n)
        .map(|bin| {
            let (s, c) = (TAU * (f64::from(start / step) + bin as f64) / 4096.).sin_cos();
            let (mut a, mut b, mut x, mut y) = (0., 0., 1., 0.);
            for sample in &signal {
                a += sample * x;
                b += sample * y;
                (x, y) = (x * c - y * s, x * s + y * c);
            }
            10. * ((a * a + b * b) * 2. / 4096_f64.powi(2) + 1e-7).log10()
        })
        .collect()
}

fn make(split: &'static str, name: &'static str) -> Result<(Vec<u8>, Manifest)> {
    let held = split == "held";
    let measured = split == "measured";
    let mut doc = CodecDocument::from_bytes(pnm_fixtures::SPECTRUM, CodecLimits::default())?;
    let MeasurementFields::Spectrum(f) = &mut doc.measurement else {
        return Err("spectrum".into());
    };
    let (start, step, count) = if name == "docsis40" {
        (1_300_000_000, 250_000, 1024)
    } else if name == "docsis31" {
        (600_000_000, 250_000, 1024)
    } else if held {
        (50_000_000u32, 200_000u32, 1536usize)
    } else {
        (25_000_000, 250_000, 1024)
    };
    let seed = if held { 743991u32 } else { 8743 };
    let mut state = seed;
    let wave = matches!(name, "linear" | "polynomial");
    let carriers = if !wave {
        vec![]
    } else if held {
        vec![83_000_000, 95_000_000]
    } else {
        vec![64_000_000, 72_000_000]
    };
    let mut levels = if measured {
        let raw = CmSpectrumAnalysis::parse(pnm_fixtures::SPECTRUM, ParseLimits::default())?;
        raw.amplitudes_db().collect::<Vec<_>>()
    } else {
        f.bins_per_segment = 256;
        f.segment_span_hz = 256 * step;
        f.first_center_hz = start + f.segment_span_hz / 2 - step / 2;
        f.last_center_hz = f.first_center_hz + (count as u32 - 256) * step;
        f.window_code = if held && !wave { 2 } else { 1 };
        f.encoded_enbw = if held && !wave { 150 } else { 100 };
        if wave {
            waveform(&carriers, step, start, count, name == "polynomial")
        } else {
            (0..count - usize::from(name == "partial") * 37)
                .map(|_| {
                    state = state.wrapping_mul(1664525).wrapping_add(1013904223);
                    -55. + (f64::from(state) / f64::from(u32::MAX) - 0.5)
                        * if name == "thermal" { 1.8 } else { 0.12 }
                })
                .collect()
        }
    };
    let n = levels.len();
    let (lo, hi) = if measured { (5500, 17800) } else { (0, n) };
    let (left, right) = if measured {
        (500, 2100)
    } else if held {
        (421, 1111)
    } else {
        (256, 768)
    };
    let depth = if held { 11. } else { 16. };
    let mut plan = Vec::new();
    let mut fill = |kind, first: usize, end: usize, db: f64| {
        for v in &mut levels[first..end] {
            *v += db;
        }
        plan.push((kind, first, end, Some(db)));
    };
    match name {
        "excess" | "mixed" | "multiple" => {
            fill("excess_band", left, left + if held { 93 } else { 48 }, 8.);
            if name == "multiple" {
                fill("excess_band", right, right + 32, 5.)
            }
        }
        "docsis31" | "docsis40" => {
            fill("sc_qam_control", 16, 40, 32.);
            fill("ofdm_control", 96, 864, 29.);
        }
        "mild" => fill("weak_control", left, right, 1.5),
        "floor" => fill("floor_rise", left, right, 6.),
        "gain" => fill("gain_control", 0, n, 4.),
        "low" => fill("low_pass", right, n, -depth),
        "high" => fill("high_pass", 0, left, -depth),
        "stop" => fill("band_stop", left, right, -depth),
        "planned" => fill("intentional_control", left, right, -depth),
        "gap" => fill("gap_control", left, right, -42.),
        "pass" => {
            fill("band_pass", 0, left, -depth);
            fill("band_pass", right, n, -depth)
        }
        "aligned" | "adjacent" => fill(
            if name == "aligned" {
                "plan_control"
            } else {
                "level_mismatch"
            },
            n / 2,
            n,
            if name == "aligned" { 4. } else { 10. },
        ),
        "polynomial" => {
            let (a, b) = (carriers[0], carriers[1]);
            for hz in [
                2 * a,
                2 * b,
                3 * a,
                3 * b,
                a + b,
                2 * a + b,
                2 * b + a,
                2 * a - b,
                2 * b - a,
            ] {
                let bin = ((hz - start) / step) as usize;
                plan.push(("product", bin, bin + 1, None));
            }
        }
        _ => (),
    }
    let cycles = if held { 30. } else { 20. };
    if matches!(name, "chirp" | "envelope" | "mixed" | "slope") {
        for (i, v) in levels[lo..hi].iter_mut().enumerate() {
            let x = i as f64 / (hi - lo) as f64;
            *v += match name {
                "envelope" => (1.5 + 4. * x) * (TAU * cycles * x).cos(),
                "slope" => 8. * x,
                _ => 3.5 * (TAU * cycles * (x + 0.7 * x * x)).cos() - 6. * x,
            };
        }
        plan.push((
            if name == "slope" {
                "slope_control"
            } else {
                "irregular_wave"
            },
            lo,
            hi,
            None,
        ));
    }
    let window_code = f.window_code;
    let rbw = f.encoded_enbw;
    f.raw_amplitudes = levels
        .iter()
        .flat_map(|v| ((v * 100.).round() as i16).to_be_bytes())
        .collect();
    let bytes = doc.to_bytes(CodecLimits::default())?;
    let raw = CmSpectrumAnalysis::parse(&bytes, ParseLimits::default())?;
    let hz = GroupKey::from_capture(&raw).frequencies_hz()?;
    let spacing_hz = f64::from(raw.segment_frequency_span) / f64::from(raw.num_bins_per_segment);
    let (controls, injections) = plan
        .into_iter()
        .map(|(observable, a, b, change_db)| Injection {
            observable,
            first_bin: a,
            last_bin: b - 1,
            first_center_hz: hz[a],
            last_center_hz: hz[b - 1],
            change_db,
        })
        .partition(|r| r.observable.ends_with("_control"));
    let model = if wave {
        format!("4096 rectangular samples, Fs={} Hz, 0.4 mV peak per cosine, quadratic and cubic coefficients {:?}, -70 dBmV floor",step*4096,if name=="linear"{(0.,0.)}else{(0.4,0.2)})
    } else {
        format!("Add dB over listed support. Normalized x=i/N, {cycles} cycles. Chirp phase in turns C(x+0.7x²), 3.5 dB peak and -6x dB slope. Envelope 1.5+4x dB. Slope control 8x dB. Synthetic baseline -55 dBmV with LCG noise ±{} dB. Measured split retains original background.",if name=="thermal"{0.9}else{0.06})
    };
    Ok((bytes,Manifest{
generator_revision:2,synthetic:true,name,split,seed,source_sha256:SOURCE,bin_count:n,first_hz:hz[0],spacing_hz,rbw_hz:spacing_hz*f64::from(rbw)/100.,window_code,model,injections,controls,
carriers_hz:carriers,expected_step_db:matches!(name,"aligned"|"adjacent").then_some(4.),reference:(name=="floor").then_some("clean.bin"),
ambiguity:"Injection truth only. Magnitude alone cannot identify equipment, water, service or distortion source."
}))
}

pub(super) fn write(path: &Path) -> Result<()> {
    fs::create_dir(path)?;
    for split in ["dev", "held", "measured"] {
        let dir = path.join(split);
        fs::create_dir(&dir)?;
        for &name in CASES {
            if split == "measured"
                && !matches!(
                    name,
                    "clean" | "chirp" | "envelope" | "excess" | "mixed" | "floor"
                )
            {
                continue;
            }
            let (bytes, m) = make(split, name)?;
            fs::write(dir.join(format!("{name}.bin")), bytes)?;
            fs::write(
                dir.join(format!("{name}.truth.json")),
                serde_json::to_vec_pretty(&m)?,
            )?;
        }
    }
    Ok(())
}

#[test]
fn expansion_round_trips() -> Result<()> {
    for split in ["dev", "held", "measured"] {
        for &name in CASES {
            if split == "measured"
                && !matches!(
                    name,
                    "clean" | "chirp" | "envelope" | "excess" | "mixed" | "floor"
                )
            {
                continue;
            }
            let (bytes, m) = make(split, name)?;
            let limits = CodecLimits::default();
            assert_eq!(
                CodecDocument::from_bytes(&bytes, limits)?.to_bytes(limits)?,
                bytes
            );
            assert!(m
                .injections
                .iter()
                .all(|r| r.first_bin <= r.last_bin && r.last_bin < m.bin_count));
            if split == "measured" && name == "clean" {
                assert_eq!(bytes, pnm_fixtures::SPECTRUM);
            }
        }
    }
    Ok(())
}
