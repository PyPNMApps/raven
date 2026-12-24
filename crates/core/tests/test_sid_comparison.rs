/*
 * Copyright 2026 RAVEN contributors
 * SPDX-License-Identifier: Apache-2.0
 */
//! Experimental SID comparison on independent in-memory rectangular attenuations.
//! The two-means comparator sees levels only, never the injection parameters.
use pnm::pnm::{
    analysis::downstream::impairments::{analyze, Config, Shape},
    codec::{model::MeasurementFields, CodecDocument, CodecLimits},
    parser::{cm_spectrum_analysis::CmSpectrumAnalysis, parse_limits::ParseLimits},
};

const COUNT: usize = 768;

fn two_means(samples: &[i16]) -> Vec<bool> {
    let mut lower = f64::from(*samples.iter().min().unwrap());
    let mut upper = f64::from(*samples.iter().max().unwrap());
    for _ in 0..32 {
        let midpoint = (lower + upper) / 2.;
        let mut sums = [0.; 2];
        let mut counts = [0_u32; 2];
        for &sample in samples {
            let group = usize::from(f64::from(sample) > midpoint);
            sums[group] += f64::from(sample);
            counts[group] += 1;
        }
        if counts.contains(&0) {
            return vec![false; samples.len()];
        }
        let next = (
            sums[0] / f64::from(counts[0]),
            sums[1] / f64::from(counts[1]),
        );
        if (lower, upper) == next {
            break;
        }
        (lower, upper) = next;
    }
    // Raw PNN9 amplitudes are hundredths of a dBmV.
    samples
        .iter()
        .map(|&sample| upper - lower >= 300. && f64::from(sample) <= (lower + upper) / 2.)
        .collect()
}

fn native(samples: &[i16]) -> Vec<bool> {
    let limits = CodecLimits::default();
    let mut model = CodecDocument::from_bytes(pnm_fixtures::SPECTRUM, limits).unwrap();
    let MeasurementFields::Spectrum(spectrum) = &mut model.measurement else {
        panic!("expected spectrum")
    };
    spectrum.raw_amplitudes = samples.iter().flat_map(|v| v.to_be_bytes()).collect();
    let bytes = model.to_bytes(limits).unwrap();
    let capture = CmSpectrumAnalysis::parse(&bytes, ParseLimits::default()).unwrap();
    let report = analyze(&capture, None, None, Config::default()).unwrap();
    let mut flags = vec![false; samples.len()];
    for candidate in report.candidates {
        if candidate.shape == Shape::FilterLike {
            for r in candidate.ranges {
                flags[r.first_bin..=r.last_bin].fill(true);
            }
        }
    }
    flags
}

fn background(mut seed: u32, peak: i16) -> Vec<i16> {
    (0..COUNT)
        .map(|_| {
            seed ^= seed << 13;
            seed ^= seed >> 17;
            seed ^= seed << 5;
            let offset = seed % u32::try_from(2 * peak + 1).unwrap();
            -1860 + i16::try_from(offset).unwrap() - peak
        })
        .collect()
}

#[test]
fn compare_on_unseen_intervals_and_matched_controls() {
    assert_eq!(two_means(&[-3000; 8]), [false; 8]);
    assert_eq!(two_means(&[-2000, -500, -500]), [true, false, false]);
    let mut counts = [[[0_usize; 4]; 2]; 2];
    for seed in 1_usize..=24 {
        let noise = seed % 2;
        let peak = [20, 120][noise];
        let clean = background(seed as u32, peak);
        assert_eq!(clean, background(seed as u32, peak));
        let first = 70 + (seed * 47) % 420;
        let end = first + 29 + seed * 13 % 110;
        for injected in [false, true] {
            let mut levels = clean.clone();
            let mut truth = vec![false; COUNT];
            if injected {
                truth[first..end].fill(true);
                for sample in &mut levels[first..end] {
                    *sample -= [500, 900, 1500][seed % 3];
                }
            }
            for (method, observed) in [native(&levels), two_means(&levels)].iter().enumerate() {
                if noise == 0 {
                    assert_eq!(observed, &truth, "seed {seed}, method {method}");
                }
                for (&expected, &actual) in truth.iter().zip(observed) {
                    counts[noise][method][match (expected, actual) {
                        (true, true) => 0,
                        (false, true) => 1,
                        (true, false) => 2,
                        (false, false) => 3,
                    }] += 1;
                }
            }
        }
    }
    println!("Rows by noise, then SID and two-means. TP FP FN TN {counts:?}");
    for row in counts.into_iter().flatten() {
        assert_eq!(row.iter().sum::<usize>(), 24 * COUNT);
    }
}
