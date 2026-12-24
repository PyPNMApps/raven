/*
 * Copyright 2026 RAVEN contributors
 * SPDX-License-Identifier: Apache-2.0
 */
//! Single and paired abrupt responses. Smooth skirts remain v1 roll observations.
use super::{energy::median, *};

/// Sampled boundary between neighboring bin centers, not a sub-bin fit.
#[derive(Debug, Serialize)]
pub struct Transition {
    pub midpoint_hz: f64,
    pub width_hz: f64,
    pub slope_db_per_mhz: f64,
}

pub(super) fn measure(out: &mut Evidence, r: BinRange, hz: &[u32], data: &[f64]) {
    let n = data.len();
    let t = out.baseline.config.min_change_db;
    let s = &out.baseline.source;
    let guard = (4. * s.rbw_hz / s.spacing_hz).ceil().max(8.) as usize;
    let edges: Vec<_> = data
        .windows(2)
        .enumerate()
        .filter_map(|(k, w)| ((w[1] - w[0]).abs() >= t).then_some(k + 1))
        .take(3)
        .collect();
    let bins = |a, b| BinRange::new(hz, r.first_bin + a, r.first_bin + b - 1);
    let stable = |x: &[f64]| {
        if x.len() < guard {
            return None;
        }
        let m = median(x);
        x.iter().all(|v| (v - m).abs() < t / 2.).then_some(m)
    };
    let Some(&a) = edges.first() else { return };
    if edges.len() > 2 {
        return;
    }
    let b = edges.get(1).copied().unwrap_or(n);
    let (Some(left), Some(mid)) = (stable(&data[..a]), stable(&data[a..b])) else {
        return;
    };
    let jump = mid - left;
    let filter_min = t.max(9.);
    let (kind, ranges, db, threshold, method) = if b == n {
        if let Some(expected) = out.context.expected_step_db {
            if (jump - expected).abs() < t {
                return;
            }
            (
                Signature::LevelMismatch,
                vec![bins(a, n)],
                jump - expected,
                t,
                "plan_residual",
            )
        } else if (filter_min..24.).contains(&jump.abs()) {
            if jump > 0. {
                (
                    Signature::HighPass,
                    vec![bins(0, a)],
                    -jump,
                    filter_min,
                    "single_edge",
                )
            } else {
                (
                    Signature::LowPass,
                    vec![bins(a, n)],
                    jump,
                    filter_min,
                    "single_edge",
                )
            }
        } else {
            return;
        }
    } else {
        let Some(right) = stable(&data[b..]) else {
            return;
        };
        let change = mid - (left + right) / 2.;
        if (left - right).abs() >= t || !(filter_min..24.).contains(&change.abs()) {
            return;
        }
        if change > 0. {
            (
                Signature::BandPass,
                vec![bins(0, a), bins(b, n)],
                -change,
                filter_min,
                "double_edge",
            )
        } else {
            (
                Signature::BandStop,
                vec![bins(a, b)],
                change,
                filter_min,
                "double_edge",
            )
        }
    };
    if let Some(f) = out.add(
        Label::Additional(kind),
        ranges,
        db,
        threshold,
        method.into(),
    ) {
        for k in edges {
            let j = r.first_bin + k;
            let width_hz = f64::from(hz[j] - hz[j - 1]);
            if width_hz > 0. {
                f.transitions.push(Transition {
                    midpoint_hz: f64::from(hz[j - 1]) + width_hz / 2.,
                    width_hz,
                    slope_db_per_mhz: (data[k] - data[k - 1]) * 1e6 / width_hz,
                });
            }
        }
    }
}
