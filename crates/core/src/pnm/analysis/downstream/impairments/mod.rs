/*
 * Copyright 2026 RAVEN contributors
 * SPDX-License-Identifier: Apache-2.0
 */
//! Experimental downstream spectrum candidates. This is a separate analysis
//! contract. A spectral shape alone does not identify a physical fault.
//!
//! Supply a downstream mask when the channel plan is known. Without one,
//! results are exploratory and direction is unverified. References must be
//! explicitly paired by the caller. No time-based matching is inferred.
mod detect;
pub mod evidence;
mod periodic;
mod report;
use super::sid::{prepare, BinUse, PreparationError};
use crate::pnm::{
    analysis::common::spectrum::GroupKey,
    parser::{
        cm_spectrum_analysis::CmSpectrumAnalysis, parse_limits::ParseLimits,
        pnm_header::HasPnmHeader,
    },
};
pub use report::*;
use std::sync::atomic::{AtomicBool, Ordering};

/// A malformed input or a stopped analysis never yields a partial diagnosis.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum AnalysisError {
    InvalidConfiguration,
    IncompatibleReference,
    Preparation(PreparationError),
    Canceled,
}

/// Analyze a decoded spectrum with optional independently selected context.
///
/// # Arguments
/// * `capture` - Original PNN9 measurement.
/// * `selection` - Optional eligibility decisions in original bin order.
/// * `reference` - Optional caller-confirmed comparison on the identical grid.
/// * `config` - Experimental physical thresholds and expected slope.
/// # Returns
/// A versioned candidate report, including insufficient evidence when applicable.
/// # Errors
/// Returns typed configuration, acquisition or reference errors.
pub fn analyze(
    capture: &CmSpectrumAnalysis<'_>,
    selection: Option<&[BinUse]>,
    reference: Option<&CmSpectrumAnalysis<'_>>,
    config: Config,
) -> Result<Report, AnalysisError> {
    analyze_cancelable(
        capture,
        selection,
        reference,
        config,
        &AtomicBool::new(false),
    )
}

/// Worker variant of [analyze]. Cancellation discards the entire result.
///
/// # Arguments
/// * `capture`, `selection`, `reference`, `config` - See [analyze].
/// * `cancel` - Checked between runs and during the periodicity search.
/// # Returns
/// The same report as [analyze] when the worker finishes.
/// # Errors
/// Returns [AnalysisError::Canceled] on cancellation or the errors of [analyze].
pub fn analyze_cancelable(
    capture: &CmSpectrumAnalysis<'_>,
    selection: Option<&[BinUse]>,
    reference: Option<&CmSpectrumAnalysis<'_>>,
    config: Config,
    cancel: &AtomicBool,
) -> Result<Report, AnalysisError> {
    check(cancel)?;
    if !config.valid() {
        return Err(AnalysisError::InvalidConfiguration);
    }
    let key = GroupKey::from_capture(capture);
    if key.sample_count > ParseLimits::default().max_samples {
        return Err(AnalysisError::Preparation(PreparationError::SampleLimit));
    }
    if reference.is_some_and(|r| GroupKey::from_capture(r) != key) {
        return Err(AnalysisError::IncompatibleReference);
    }
    let implicit;
    let mask = match selection {
        Some(s) => s,
        None => {
            implicit = vec![BinUse::Downstream; key.sample_count];
            &implicit
        }
    };
    let input = prepare(capture, mask, config.span_hz);
    let mut result = Report::new(
        &key,
        capture.capture_time(),
        reference.and_then(|r| r.capture_time()),
        config,
        selection.is_some(),
    );
    let input = match input {
        Ok(value) => value,
        Err(PreparationError::InsufficientEvidence) => return Ok(result),
        Err(error) => return Err(AnalysisError::Preparation(error)),
    };
    let comparison = reference.map(|r| r.amplitudes_db().collect::<Vec<_>>());
    let mut start = 0;
    for run in mask.chunk_by(|a, b| a == b) {
        check(cancel)?;
        let end = start + run.len();
        if run[0] == BinUse::Downstream && run.len() >= input.window_bins.max(12) {
            let region = BinRange::new(&input.centers_hz, start, end - 1);
            result.analyzed_ranges.push(region);
            detect::scan(
                &input,
                start..end,
                comparison.as_deref(),
                &mut result,
                cancel,
            )?;
        }
        start = end;
    }
    check(cancel)?;
    result.finish();
    Ok(result)
}
fn check(cancel: &AtomicBool) -> Result<(), AnalysisError> {
    if cancel.load(Ordering::Relaxed) {
        Err(AnalysisError::Canceled)
    } else {
        Ok(())
    }
}
