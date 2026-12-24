/*
 * Copyright 2026 RAVEN contributors
 * SPDX-License-Identifier: Apache-2.0
 */
//! Relative levels on one uninterrupted run of original bins.
use super::*;

pub(super) fn median(data: &[f64]) -> f64 {
    let mut v = data.to_vec();
    let k = v.len() / 2;
    *v.select_nth_unstable_by(k, f64::total_cmp).1
}

pub(super) fn measure(
    out: &mut Evidence,
    range: BinRange,
    hz: &[u32],
    data: &[f64],
    other: Option<&[f64]>,
) {
    let t = out.baseline.config.min_change_db;
    let s = &out.baseline.source;
    let guard = ((s.rbw_hz / s.spacing_hz).ceil() as usize).clamp(1, data.len());
    let n = data.len();
    if n < 16 * guard {
        return;
    }
    let bins = |a, b| {
        vec![BinRange::new(
            hz,
            range.first_bin + a,
            range.first_bin + b - 1,
        )]
    };
    let mut start = None;
    for j in 2 * guard..=n - 2 * guard {
        let step = data[j] - data[j - 1];
        if step >= t {
            start = Some(j)
        }
        if step > -t {
            continue;
        }
        let Some(i) = start.take() else { continue };
        if j - i < 4 * guard || j - i > n / 5 {
            continue;
        }
        let rise = ((median(&data[i..i + 2 * guard]) - median(&data[i - 2 * guard..i]))
            + (median(&data[j - 2 * guard..j]) - median(&data[j..j + 2 * guard])))
            / 2.;
        // Deep gaps and occupied blocks require a channel plan.
        if (t..24.).contains(&rise) {
            out.add(
                Label::Additional(Signature::ExcessBand),
                bins(i, j),
                rise,
                t,
                "paired_edges".into(),
            );
        }
    }
    let Some(reference) = other else { return };
    let delta: Vec<_> = data.iter().zip(reference).map(|(x, y)| x - y).collect();
    let shoulder = (median(&delta[..4 * guard]) + median(&delta[n - 4 * guard..])) / 2.;
    let mut i = 0;
    while i < n {
        if delta[i] - shoulder < t {
            i += 1;
            continue;
        }
        let a = i;
        while i < n && delta[i] - shoulder >= t {
            i += 1
        }
        if a >= 4 * guard && n - i >= 4 * guard && i - a >= 8 * guard {
            let q = (i - a) / 4;
            let slope = (median(&delta[i - q..i]) - median(&delta[a..a + q])) * 1e6
                / ((i - a - q) as f64 * out.baseline.source.spacing_hz);
            if let Some(f) = out.add(
                Label::Additional(Signature::FloorRise),
                bins(a, i),
                median(&delta[a..i]) - shoulder,
                t,
                "paired_reference".into(),
            ) {
                f.slope_db_per_mhz = Some(slope);
            }
        }
    }
}
