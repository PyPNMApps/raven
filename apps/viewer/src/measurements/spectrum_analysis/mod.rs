/*
 * Copyright 2026 RAVEN contributors
 * SPDX-License-Identifier: GPL-3.0-only
 */
//! DOCSIS spectrum fields mapped to reusable bandwidth math and derived JSON.
use crate::capture::Diagnostic;
use pnm::{
    common::signal_processing::spectrum::{
        resolution_bandwidth_hz, BandwidthHz, NoiseBandwidthFactor,
    },
    pnm::parser::cm_spectrum_analysis::CmSpectrumAnalysis,
};
use serde::Serialize;

// CM-OSSI Table 57: ENBW is encoded in hundredths of bin spacing.
use pnm::pnm::analysis::common::spectrum::ENBW_UNITS_PER_FACTOR;

/// Derived spectrum values, distinct from the unchanged decoded fields.
#[derive(Debug, Serialize)]
pub struct SpectrumAnalysis {
    pub bin_spacing_hz: BandwidthHz,
    pub equivalent_noise_bandwidth_factor: NoiseBandwidthFactor,
    pub resolution_bandwidth_hz: BandwidthHz,
}
impl SpectrumAnalysis {
    /// Converts encoded DOCSIS bandwidth fields and calculates fractional-Hz RBW.
    ///
    /// # Arguments
    /// * `capture` - Parsed spectrum header, including span, bins and ENBW.
    /// # Returns
    /// Numeric values for chart metadata and the spectrum_analysis export section.
    /// # Errors
    /// Rejects zero or otherwise invalid bandwidth inputs instead of guessing.
    pub fn from_capture(capture: &CmSpectrumAnalysis<'_>) -> Result<Self, Diagnostic> {
        let bin_spacing_hz =
            f64::from(capture.segment_frequency_span) / f64::from(capture.num_bins_per_segment);
        let equivalent_noise_bandwidth_factor =
            f64::from(capture.equivalent_noise_bandwidth) / ENBW_UNITS_PER_FACTOR;
        let resolution_bandwidth_hz =
            resolution_bandwidth_hz(bin_spacing_hz, equivalent_noise_bandwidth_factor).ok_or_else(
                || {
                    Diagnostic::new(
                "InvalidBandwidth",
                "Spectrum bin spacing and equivalent noise bandwidth must be positive and finite.",
            )
                },
            )?;
        Ok(Self {
            bin_spacing_hz,
            equivalent_noise_bandwidth_factor,
            resolution_bandwidth_hz,
        })
    }
}

#[derive(Serialize)]
pub(crate) struct SpectrumExport<'capture, 'input> {
    #[serde(flatten)]
    pub capture: &'capture CmSpectrumAnalysis<'input>,
    pub spectrum_analysis: SpectrumAnalysis,
}

/// Bounded averaged trace sharing the source frequency axis and sample indices.
#[derive(Serialize)]
pub struct WindowAverageView {
    pub window_points: pnm::common::signal_processing::moving_average::WindowPointCount,
    pub points: Vec<crate::capture::chart::ChartPoint>,
}

/// Smooths the full spectrum before selecting and bounding a zoomed display.
/// # Arguments
/// * `samples` - Complete, ordered source spectrum points in dBmV.
/// * `window_points` - Positive centered window length; not a pixel count.
/// * `start`, `end` - Validated source range with an exclusive end.
/// # Returns
/// Original and averaged traces with at most MAX_VIEW_SAMPLES combined points.
/// The average uses linear power, converted back to dBmV; it is not integrated
/// channel power or a change to the instrument resolution bandwidth.
/// # Errors
/// Rejects invalid window lengths or ranges without modifying the capture.
pub(crate) fn window_average_view(
    samples: &[crate::capture::chart::ChartPoint],
    window_points: pnm::common::signal_processing::moving_average::WindowPointCount,
    start: usize,
    end: usize,
) -> Result<crate::capture::chart::ChartViewport, Diagnostic> {
    use crate::capture::{
        chart::{overview_with_limit, ChartViewport},
        MAX_VIEW_SAMPLES,
    };
    use pnm::common::signal_processing::spectrum::window_average_dbmv;
    let values: Vec<_> = samples.iter().map(|point| point.value).collect();
    let averages = window_average_dbmv(&values, window_points).ok_or_else(|| {
        Diagnostic::new("InvalidWindow", "Window size must be a positive integer.")
    })?;
    if start > end || end > samples.len() {
        return Err(Diagnostic::new(
            "InvalidRange",
            "Window range is outside this capture.",
        ));
    }
    let averaged: Vec<_> = samples
        .iter()
        .zip(averages)
        .map(|(point, value)| {
            let mut point = point.clone();
            point.value = value;
            point
        })
        .collect();
    Ok(ChartViewport {
        spectrum_average: Some(WindowAverageView {
            window_points,
            points: overview_with_limit(&averaged[start..end], MAX_VIEW_SAMPLES / 2),
        }),
        constellation: None,
        modulation_profiles: None,
        fec_summary: None,
        histogram: None,
        iq_density: None,
        start,
        count: end - start,
        total: samples.len(),
        points: overview_with_limit(&samples[start..end], MAX_VIEW_SAMPLES / 2),
    })
}

pub mod range;

pub mod collection;

use crate::capture::Capture;
use pnm::pnm::{analysis::downstream::impairments, parser::pnm_file::DecodedPnm};
use std::{path::Path, sync::atomic::AtomicBool};

/// Immutable experimental result shared by the chart, report and export.
pub struct SidAnalysis {
    pub(crate) source_digest: String,
    pub(crate) report: impairments::Report,
    pub(crate) expanded: Option<Expanded>,

    json: String,
}
pub(crate) struct Expanded {
    pub findings: Vec<impairments::evidence::Finding>,
    pub status: impairments::Status,
    pub unique: usize,
}
impl SidAnalysis {
    /// Borrows the original Rust analysis serialization.
    /// # Returns
    /// Experimental report, independent of the measurement JSON.
    pub fn json(&self) -> &str {
        &self.json
    }

    /// Saves the unmodified analysis serialization.
    /// # Arguments
    /// * `path` - New local file.
    /// # Returns
    /// Success after syncing the complete report.
    /// # Errors
    /// Existing destination or write failure.
    pub fn write_new(&self, path: &Path) -> Result<(), Diagnostic> {
        Capture::write_export_new(path, &self.json)
    }
}
impl Capture {
    /// Runs exploratory SID without assuming a known channel plan or paired reference.
    /// # Arguments
    /// * `minimum` - Minimum change in dB.
    /// * `cancel` - Worker cancellation signal.
    /// # Returns
    /// Typed experimental report and its exact JSON.
    /// # Errors
    /// Invalid measurement or settings, cancellation or serialization failure.
    pub fn analyze_sid(
        &self,
        minimum: f64,
        cancel: &AtomicBool,
    ) -> Result<SidAnalysis, Diagnostic> {
        self.sid_analysis(minimum, cancel, false)
    }

    /// Runs exploratory experimental evidence for the Spectrum Analyzer.
    /// # Arguments
    /// * `minimum` - Minimum change in dB.
    /// * `cancel` - Worker cancellation signal.
    /// # Returns
    /// Typed evidence with its exact schema 2 serialization.
    /// # Errors
    /// Unsupported input, invalid settings, cancellation or serialization failure.
    pub fn analyze_sid_evidence(
        &self,
        minimum: f64,
        cancel: &AtomicBool,
    ) -> Result<SidAnalysis, Diagnostic> {
        self.sid_analysis(minimum, cancel, true)
    }

    fn sid_analysis(
        &self,
        minimum: f64,
        cancel: &AtomicBool,
        expanded: bool,
    ) -> Result<SidAnalysis, Diagnostic> {
        let DecodedPnm::SpectrumAnalysis(source) = self.decoded()? else {
            return Err(Diagnostic::new(
                "SidUnsupported",
                "SID requires a spectrum capture.",
            ));
        };
        let config = impairments::Config {
            min_change_db: minimum,
            ..Default::default()
        };
        let (report, expanded, json) = if expanded {
            let result = impairments::evidence::analyze(
                &source,
                None,
                None,
                config,
                Default::default(),
                cancel,
            )
            .map_err(|error| Diagnostic::new("SidAnalysis", format!("{error:?}")))?;
            let json = result
                .to_json()
                .map_err(|error| Diagnostic::new("SidJson", error))?;
            (
                result.baseline,
                Some(Expanded {
                    findings: result.findings,
                    unique: result.unique_affected_bins,
                    status: result.status,
                }),
                json,
            )
        } else {
            let report = impairments::analyze_cancelable(&source, None, None, config, cancel)
                .map_err(|error| Diagnostic::new("SidAnalysis", format!("{error:?}")))?;
            let json = report
                .to_json()
                .map_err(|error| Diagnostic::new("SidJson", error))?;
            (report, None, json)
        };
        Ok(SidAnalysis {
            expanded,
            report,
            json,
            source_digest: crate::ai::protocol::digest(self.original_source().1),
        })
    }
}
