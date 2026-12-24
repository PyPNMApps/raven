/*
 * Copyright 2026 RAVEN contributors
 * SPDX-License-Identifier: Apache-2.0
 */
//! Search narrow lines near second and third order combinations.
use super::*;
use std::collections::BTreeSet;

fn combinations(tones: &[u32]) -> BTreeSet<u32> {
    let mut predictions = BTreeSet::new();
    for &x in tones {
        let a = i64::from(x);
        for &y in tones {
            let b = i64::from(y);
            for v in [a + b, a - b, 2 * a + b, 2 * a - b] {
                if let Ok(hz) = u32::try_from(v.abs()) {
                    if hz > 0 && !tones.contains(&hz) {
                        predictions.insert(hz);
                    }
                }
            }
        }
    }
    predictions
}

pub(super) fn measure(out: &mut Evidence, r: BinRange, hz: &[u32], data: &[f64]) {
    let s = &out.baseline.source;
    let tol = s.rbw_hz.max(s.spacing_hz / 2.);
    let threshold = out.baseline.config.min_change_db.max(6.);
    let prominence = |j: usize| data[j] - data[j - 1].max(data[j + 1]);
    let grid = &hz[r.first_bin..=r.last_bin];
    let mut tones = out.context.carriers_hz.clone();
    let inferred = tones.is_empty();
    if inferred {
        let mut peaks = [(f64::NEG_INFINITY, 0); 3];
        for j in 1..data.len() - 1 {
            if prominence(j) >= threshold && data[j] > peaks[2].0 {
                peaks[2] = (data[j], grid[j]);
                peaks.sort_by(|a, b| b.0.total_cmp(&a.0));
            }
        }
        if !peaks[2].0.is_finite() || peaks[1].0 - peaks[2].0 < threshold {
            return;
        }
        tones.extend([peaks[0].1, peaks[1].1]);
    }
    let mut hits = BTreeSet::new();
    for prediction in combinations(&tones) {
        let k = grid.partition_point(|&v| v < prediction);
        if let Some(j) = [k.saturating_sub(1), k]
            .into_iter()
            .filter(|&j| j > 0 && j + 1 < data.len())
            .min_by_key(|&j| grid[j].abs_diff(prediction))
        {
            if f64::from(grid[j].abs_diff(prediction)) <= tol
                && prominence(j) >= threshold
                && tones.iter().all(|&v| f64::from(grid[j].abs_diff(v)) > tol)
            {
                hits.insert(j);
            }
        }
    }
    if hits.len() < 2 {
        return;
    }
    for j in hits {
        let index = r.first_bin + j;
        let method = if inferred {
            "inferred_products"
        } else {
            "supplied_products"
        };
        out.add(
            Label::Additional(Signature::Product),
            vec![BinRange::new(hz, index, index)],
            prominence(j),
            threshold,
            method.into(),
        );
    }
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn sums_differences_and_overflow() {
        assert_eq!(
            combinations(&[64, 72]).into_iter().collect::<Vec<_>>(),
            [8, 56, 80, 128, 136, 144, 192, 200, 208, 216]
        );
        assert!(combinations(&[u32::MAX]).is_empty());
    }
}
