/*
 * Copyright 2026 RAVEN contributors
 * SPDX-License-Identifier: Apache-2.0
 */
//! Experimental robust shape extraction on contiguous, eligible source bins.
use super::super::sid::PreparedSpectrum;
use super::{check, periodic, AnalysisError, BinRange, Candidate, Method, Report, Shape};
use std::{ops::Range, sync::atomic::AtomicBool};

fn median(mut v: Vec<f64>) -> f64 {
    let n = v.len();
    *v.select_nth_unstable_by(n / 2, f64::total_cmp).1
}

/// Robust trend from a bounded set of block medians and pairwise slopes.
/// The slope is dB per original bin. No noisy end-point subtraction.
fn trend(data: &[f64]) -> (f64, f64) {
    let width = data.len().div_ceil(32);
    let levels: Vec<f64> = data
        .chunks_exact(width)
        .map(|b| median(b.to_vec()))
        .collect();
    let mut slopes = Vec::new();
    for (i, x) in levels.iter().enumerate() {
        for (j, level) in levels.iter().enumerate().skip(i + 1) {
            slopes.push((level - x) / ((j - i) * width) as f64);
        }
    }
    let slope = median(slopes);
    let intercept = median(
        data.iter()
            .enumerate()
            .map(|(i, x)| x - slope * i as f64)
            .collect(),
    );
    (slope, intercept)
}

struct Run<'a> {
    input: &'a PreparedSpectrum,
    first: usize,
    threshold: f64,
}
impl Run<'_> {
    fn candidate(
        &self,
        shape: Shape,
        method: Method,
        range: Range<usize>,
        change_db: f64,
    ) -> Candidate {
        Candidate {
            shape,
            method,
            ranges: vec![BinRange::new(
                &self.input.centers_hz,
                self.first + range.start,
                self.first + range.end - 1,
            )],
            change_db,
            threshold_db: self.threshold,
            slope_db_per_mhz: None,
            periods_hz: vec![],
        }
    }
}

pub(super) fn scan(
    input: &PreparedSpectrum,
    range: Range<usize>,
    reference: Option<&[f64]>,
    out: &mut Report,
    cancel: &AtomicBool,
) -> Result<(), AnalysisError> {
    let raw = &input.measured_dbmv[range.clone()];
    let n = raw.len();
    let spacing = out.source.spacing_hz;
    let changes: Vec<_> = raw
        .iter()
        .enumerate()
        .map(|(i, &v)| {
            v - reference.map_or(0., |r| r[range.start + i])
                - out.config.expected_slope_db_per_mhz * (i as f64 * spacing / 1e6)
        })
        .collect();
    let diffs: Vec<_> = changes.windows(2).map(|w| w[1] - w[0]).collect();
    let center = median(diffs.clone());
    let mad = median(diffs.iter().map(|d| (d - center).abs()).collect());
    // Gaussian-consistent noise estimate for first differences. No confidence percentage.
    let sigma = mad * 1.4826 / std::f64::consts::SQRT_2;
    let threshold = out.config.min_change_db.max(5. * sigma);
    let run = Run {
        input,
        first: range.start,
        threshold,
    };
    let baseline = median(changes.clone());
    if reference.is_some()
        && baseline <= -threshold
        && changes
            .iter()
            .all(|v| (v - baseline).abs() < threshold / 2.)
    {
        let region = run.candidate(Shape::FlatLoss, Method::ReferenceDifference, 0..n, baseline);
        if let Some(previous) = out
            .candidates
            .iter_mut()
            .find(|c| c.shape == Shape::FlatLoss && (c.change_db - baseline).abs() < 0.005)
        {
            previous.ranges.extend(region.ranges);
        } else {
            out.add(region);
        }
        return Ok(());
    }
    // Segment only sustained abrupt changes. Keep both sides in source coordinates.
    let guard = (input.window_bins / 2).clamp(3, 31);
    let reference_level = reference.map(|r| median(r[range.clone()].to_vec()));
    let mut edges = Vec::new();
    for (i, &d) in diffs.iter().enumerate() {
        let j = i + 1;
        if d.abs() < threshold || j < guard || j + guard > n {
            continue;
        }
        if edges
            .last()
            .is_some_and(|&(at, _): &(usize, f64)| j - at < guard)
        {
            continue;
        }
        let delta = median(changes[j..j + guard].to_vec()) - median(changes[j - guard..j].to_vec());
        if delta * d > 0. && delta.abs() >= threshold && d.abs() >= 0.6 * delta.abs() {
            edges.push((j, delta));
        }
    }
    let mut k = 0;
    while k < edges.len() {
        check(cancel)?;
        let (start, d) = edges[k];
        if let Some(&(end, back)) = edges.get(k + 1) {
            if d * back < 0. && (d + back).abs() < threshold.max(d.abs() * 0.25) {
                if d < 0. && d.abs() < 30. {
                    out.add(run.candidate(Shape::FilterLike, Method::LevelStep, start..end, d));
                } else if let (true, Some(r), Some(level)) = (d > 0., reference, reference_level) {
                    let base = median(r[range.start + start..range.start + end].to_vec());
                    if level - base >= threshold {
                        out.add(run.candidate(
                            Shape::FloorElevation,
                            Method::ReferenceDifference,
                            start..end,
                            d,
                        ));
                    }
                }
                if d > 0. && d < 30. && reference.is_none() {
                    out.add(run.candidate(Shape::Adjacency, Method::LevelStep, start..end, d));
                }
                k += 2;
                continue;
            }
        }
        if d.abs() < 30. {
            let end = edges.get(k + 1).map_or(n, |e| e.0);
            out.add(run.candidate(Shape::Adjacency, Method::LevelStep, start..end, d));
        }
        k += 1;
    }
    let mut start = 0;
    for end in edges.iter().map(|e| e.0).chain(std::iter::once(n)) {
        check(cancel)?;
        if end - start >= input.window_bins.max(12) {
            let floor =
                reference.is_none() && median(changes[start..end].to_vec()) < baseline - 30.;
            continuous(&run, start, &changes[start..end], floor, out, cancel)?;
        }
        start = end;
    }
    Ok(())
}

fn continuous(
    run: &Run<'_>,
    offset: usize,
    values: &[f64],
    floor: bool,
    out: &mut Report,
    cancel: &AtomicBool,
) -> Result<(), AnalysisError> {
    let n = values.len();
    let spacing = out.source.spacing_hz;
    // A bounded local median rejects isolated noisy bins without blending across a step.
    let radius = (run.input.window_bins / 2).min(15);
    let filtered: Vec<_> = (0..n)
        .map(|i| median(values[i.saturating_sub(radius)..(i + radius + 1).min(n)].to_vec()))
        .collect();
    let values = &filtered;
    let scatter = median(values.windows(2).map(|w| (w[1] - w[0]).abs()).collect());
    let adjusted = Run {
        input: run.input,
        first: run.first,
        threshold: out
            .config
            .min_change_db
            .max(4. * scatter)
            .max(run.threshold * 0.6),
    };
    let run = &adjusted;
    let (slope, intercept) = trend(values);
    let total = slope * (n - 1) as f64;
    if total.abs() >= run.threshold && !floor {
        let mut candidate =
            run.candidate(Shape::Tilt, Method::RobustTrend, offset..offset + n, total);
        candidate.slope_db_per_mhz = Some(slope * 1e6 / spacing);
        out.add(candidate);
    }
    let mut residual: Vec<_> = values
        .iter()
        .enumerate()
        .map(|(i, &v)| v - intercept - i as f64 * slope)
        .collect();
    let harmonics = periodic::extract(
        &mut residual,
        spacing,
        out.source.rbw_hz,
        run.threshold * 0.4,
        cancel,
    )?;
    if !harmonics.is_empty() {
        let mut c = run.candidate(
            if harmonics.len() > 1 {
                Shape::CompoundRipple
            } else {
                Shape::Ripple
            },
            Method::PeriodicFit,
            offset..offset + n,
            harmonics[0].1,
        );
        c.threshold_db = run.threshold * 0.4;
        c.periods_hz = harmonics.iter().map(|v| v.0).collect();
        out.add(c);
    }
    let mut i = 0;
    while i < n {
        if residual[i].abs() < run.threshold / 3. {
            i += 1;
            continue;
        }
        let start = i;
        let mut extreme = residual[i];
        while i < n
            && residual[i].signum() == extreme.signum()
            && residual[i].abs() >= run.threshold / 3.
        {
            if residual[i].abs() > extreme.abs() {
                extreme = residual[i];
            }
            i += 1;
        }
        if extreme.abs() < run.threshold
            || i - start < radius.max(2)
            || ((i - start) as f64 * spacing) < out.source.rbw_hz
        {
            continue;
        }
        let edge = run.input.window_bins / 2;
        let shape = if extreme < 0. {
            if start <= edge {
                Shape::RollOn
            } else if i + edge >= n {
                Shape::RollOff
            } else {
                Shape::Suckout
            }
        } else if floor {
            Shape::NarrowbandIngress
        } else {
            Shape::Peaking
        };
        out.add(run.candidate(shape, Method::Residual, offset + start..offset + i, extreme));
    }
    Ok(())
}
