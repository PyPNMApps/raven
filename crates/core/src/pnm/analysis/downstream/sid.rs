/*
 * Copyright 2026 RAVEN contributors
 * SPDX-License-Identifier: Apache-2.0
 */
//! Experimental downstream spectrum impairment detection (SID) preparation.
//! PNN9 alone does not establish direction or occupancy. The caller supplies
//! evidence for each bin. Original and derived levels always use source indices.
use crate::{
    common::signal_processing::spectrum::window_average_dbmv,
    pnm::{
        analysis::common::spectrum::GroupKey,
        data_type::{AmplitudeDb, CaptureTime, FrequencyHz, SampleCount},
        parser::{
            cm_spectrum_analysis::CmSpectrumAnalysis, parse_limits::ParseLimits,
            pnm_header::HasPnmHeader,
        },
    },
};

/// External context for an original bin. No encoded amplitude is a sentinel.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum BinUse {
    /// Known downstream sample eligible for local analysis.
    Downstream,
    /// Missing or invalid observation according to external evidence.
    Unavailable,
    /// Known exclusion, unoccupied gap or out-of-band sample.
    Excluded,
    /// Direction or suitability has not been established.
    Unknown,
}

/// Failure to prepare a spectrum. A lack of evidence is distinct from bad input.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum PreparationError {
    EmptyCapture,
    SampleLimit,
    InvalidGrid,
    InvalidBandwidth,
    MissingTime,
    MaskLength,
    ZeroSpan,
    InsufficientEvidence,
    NumericalFailure,
}

/// Experimental analysis buffers. All vectors retain the original bin order.
#[derive(Debug)]
pub struct PreparedSpectrum {
    /// Original identity, acquisition codes and sample count.
    pub acquisition: GroupKey,
    /// Original header timestamp, independent of file metadata.
    pub capture_time: CaptureTime,
    /// Canonical integer-Hz bin centers, including partial final segments.
    pub centers_hz: Vec<FrequencyHz>,
    /// Unmodified decoded values, including masked positions.
    pub measured_dbmv: Vec<AmplitudeDb>,
    /// Selection used for each source sample.
    pub selection: Vec<BinUse>,
    /// Local linear-power mean in dBmV, absent where the full window is unavailable.
    pub smoothed_dbmv: Vec<Option<AmplitudeDb>>,
    /// Odd number of original samples per complete window.
    pub window_bins: SampleCount,
}

/// Prepare a single decoded PNN9 capture for experimental downstream analysis.
///
/// # Arguments
/// * `capture` - A decoded spectrum. Its source bytes remain untouched.
/// * `selection` - One explicit eligibility decision per original bin.
/// * `span_hz` - Minimum distance between first and last window centers in Hz.
///
/// # Returns
/// Original samples and a separate centered trace. Use the smallest odd
/// window spanning at least the requested width and one RBW. No interpolation,
/// reflected edges, gap crossing or resampling contributes to the result.
///
/// # Errors
/// Rejects empty, excessive or inconsistent inputs and invalid acquisition
/// metadata. Returns insufficient evidence when no full window fits.
pub fn prepare(
    capture: &CmSpectrumAnalysis<'_>,
    selection: &[BinUse],
    span_hz: FrequencyHz,
) -> Result<PreparedSpectrum, PreparationError> {
    use PreparationError::*;
    let acquisition = GroupKey::from_capture(capture);
    let count = acquisition.sample_count;
    if count == 0 {
        return Err(EmptyCapture);
    }
    if count > ParseLimits::default().max_samples {
        return Err(SampleLimit);
    }
    if count != selection.len() {
        return Err(MaskLength);
    }
    if span_hz == 0 {
        return Err(ZeroSpan);
    }
    let capture_time = capture.capture_time().ok_or(MissingTime)?;
    let centers_hz = acquisition.frequencies_hz().map_err(|_| InvalidGrid)?;
    let rbw = acquisition
        .resolution_bandwidth_hz()
        .ok_or(InvalidBandwidth)?;
    let radius = (f64::from(span_hz).max(rbw) / (2.0 * acquisition.bin_spacing_hz())).ceil();
    if radius > ((count - 1) / 2) as f64 {
        return Err(InsufficientEvidence);
    }
    let radius = radius as usize;
    let window_bins = 2 * radius + 1;
    let measured_dbmv: Vec<_> = capture.amplitudes_db().collect();
    let mut smoothed_dbmv = vec![None; count];
    let mut start = 0;
    let mut supported = false;
    for run in selection.chunk_by(|a, b| a == b) {
        let end = start + run.len();
        if run[0] == BinUse::Downstream && run.len() >= window_bins {
            let samples: Vec<_> = measured_dbmv[start..end]
                .iter()
                .copied()
                .map(Some)
                .collect();
            let averages =
                window_average_dbmv(&samples, window_bins as u32).ok_or(NumericalFailure)?;
            // The shared viewer average reflects edges. Discard all values
            // whose window would use such a reflection as measurement evidence.
            let interior = &averages[radius..run.len() - radius];
            if interior.iter().any(Option::is_none) {
                return Err(NumericalFailure);
            }
            smoothed_dbmv[start + radius..end - radius].copy_from_slice(interior);
            supported = true;
        }
        start = end;
    }
    if !supported {
        return Err(InsufficientEvidence);
    }
    Ok(PreparedSpectrum {
        acquisition,
        capture_time,
        centers_hz,
        measured_dbmv,
        selection: selection.to_vec(),
        smoothed_dbmv,
        window_bins,
    })
}
