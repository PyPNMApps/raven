/*
 * Copyright 2026 RAVEN contributors
 * SPDX-License-Identifier: Apache-2.0
 */
//! Frequency-axis harmonic fit to level residuals. No phase reconstruction.
use super::{check, AnalysisError};
use std::{f64::consts::TAU, sync::atomic::AtomicBool};

/// Search a bounded, block-averaged representation. Require repeated support
/// in both halves to suppress localized peaks and step leakage.
pub(super) fn extract(
    values: &mut [f64],
    spacing: f64,
    rbw: f64,
    threshold: f64,
    cancel: &AtomicBool,
) -> Result<Vec<(f64, f64)>, AnalysisError> {
    let stride = values.len().div_ceil(512);
    let mut peaks = Vec::new();
    if values.len() < 24 {
        return Ok(peaks);
    }
    for _ in 0..2 {
        let blocks: Vec<_> = values
            .chunks_exact(stride)
            .map(|b| b.iter().sum::<f64>() / stride as f64)
            .collect();
        let n = blocks.len();
        let half = n / 2;
        let mut best = (0., 0., 0., 0.);
        for q in 16..=n {
            if q % 32 == 0 {
                check(cancel)?;
            }
            let cycles = q as f64 / 4.;
            let period = n as f64 * stride as f64 * spacing / cycles;
            if period < 4. * rbw {
                break;
            }
            let w = TAU * cycles / n as f64;
            let (s, c) = w.sin_cos();
            let (mut x, mut y) = (1., 0.);
            let mut a = [0.; 2];
            let mut b = [0.; 2];
            for (j, &v) in blocks.iter().enumerate() {
                let part = usize::from(j >= half);
                a[part] += x * v;
                b[part] += y * v;
                (x, y) = (x * c - y * s, x * s + y * c);
            }
            // Consistency between halves rejects a single localized excursion.
            let score = a[0] * a[1] + b[0] * b[1];
            if score > best.0 {
                best = (
                    score,
                    w,
                    2. * (a[0] + a[1]) / n as f64,
                    2. * (b[0] + b[1]) / n as f64,
                );
            }
        }
        let (score, w, a, b) = best;
        let amp = a.hypot(b);
        if amp < threshold || 4. * score.sqrt() / (n as f64) < 0.85 * amp {
            break;
        }
        let period = TAU * stride as f64 * spacing / w;
        if peaks
            .iter()
            .any(|&(previous, _): &(f64, f64)| (previous / period - 1.).abs() < 0.12)
        {
            break;
        }
        for (i, value) in values.iter_mut().enumerate() {
            let phase = w * ((i as f64 + 0.5) / stride as f64 - 0.5);
            let (s, c) = phase.sin_cos();
            *value -= a * c + b * s;
        }
        peaks.push((period, amp));
    }
    Ok(peaks)
}
