/*
 * Copyright 2026 RAVEN contributors
 * SPDX-License-Identifier: GPL-3.0-only
 */
//! Original capture ownership, bounded file I/O and full-resolution exports.
use super::Diagnostic;
use crate::measurements::{channel_estimation, spectrum_analysis};
use pnm::pnm::data_type::{ChannelId, FrequencyHz, RxMerDb, SubcarrierSpacingKhz};
use pnm::pnm::parser::{
    cm_ds_ofdm_rx_mer::{CmDsOfdmRxMer, ParseLimits},
    pnm_file::{DecodedPnm, PnmFile},
};
use serde::Serialize;
use std::{
    fs::File,
    io::{Read, Write},
    path::Path,
};

pub const MAX_INPUT_BYTES: usize = 16 * 1024 * 1024;
pub const MAX_VIEW_SAMPLES: usize = 1024;

#[derive(Serialize)]
pub struct Metadata {
    pub filename: String,
    pub channel_id: ChannelId,
    pub mac_address: String,
    pub sample_count: usize,
    pub spacing_khz: SubcarrierSpacingKhz,
}
#[derive(Clone, Serialize)]
pub struct Point {
    pub sample_index: usize,
    pub frequency_hz: FrequencyHz,
    pub rxmer_db: Option<RxMerDb>,
}
#[derive(Serialize)]
pub struct Viewport {
    pub count: usize,
    pub start: usize,
    pub total: usize,
    pub points: Vec<Point>,
}
pub struct Capture {
    bytes: Vec<u8>,
    filename: String,
}
impl Capture {
    /// Reads one selected file with a bounded allocation, preserving source bytes.
    /// # Arguments
    /// * `path` - Path chosen by the native file dialog.
    /// # Returns
    /// A validated supported capture owning its original bytes.
    /// # Errors
    /// Reports I/O, byte limits, unsupported types or parser diagnostics.
    pub fn read(path: &Path) -> Result<Self, Diagnostic> {
        let metadata = std::fs::metadata(path).map_err(|error| Diagnostic::new("Io", error))?;
        if !metadata.is_file() {
            return Err(Diagnostic::new("Io", "Select a regular capture file."));
        }
        let file = File::open(path).map_err(|error| Diagnostic::new("Io", error))?;
        let mut bytes = Vec::new();
        file.take((MAX_INPUT_BYTES + 1) as u64)
            .read_to_end(&mut bytes)
            .map_err(|error| Diagnostic::new("Io", error))?;
        Self::from_bytes(
            bytes,
            path.file_name()
                .unwrap_or_default()
                .to_string_lossy()
                .into_owned(),
        )
    }
    /// Validates an owned byte buffer through the central file dispatcher.
    /// # Arguments
    /// * `bytes` - Original file bytes.
    /// * `filename` - Display name without directory information.
    /// # Returns
    /// A capture holding one copy of the bytes.
    /// # Errors
    /// Rejects oversized, invalid or unsupported captures.
    pub fn from_bytes(bytes: Vec<u8>, filename: String) -> Result<Self, Diagnostic> {
        if bytes.len() > MAX_INPUT_BYTES {
            return Err(Diagnostic::new("LimitExceeded", "File exceeds 16 MiB."));
        }
        let capture = Self { bytes, filename };
        capture.decoded()?;
        Ok(capture)
    }
    /// Returns validated Rust identity for navigation without changing analysis JSON.
    ///
    /// # Returns
    /// Direction, collection point and registry tag derived from the source header.
    /// # Errors
    /// Propagates header recognition/version failures; filenames are never inspected.
    pub fn measurement_identity(
        &self,
    ) -> Result<pnm::pnm::parser::measurement_identity::MeasurementIdentity, Diagnostic> {
        let source = PnmFile::from_bytes(&self.bytes);
        let header = source
            .header()
            .map_err(|error| Diagnostic::from(error.clone()))?;
        Ok(header.descriptor().measurement_identity())
    }

    /// Exports complete decoded JSON to a newly created destination.
    ///
    /// # Arguments
    /// * `path` - Destination; existing files are never replaced.
    /// # Returns
    /// Completion after writing and syncing all JSON bytes.
    /// # Errors
    /// Reports serialization, existing destination and I/O failures. A partial
    /// file created by this operation is removed after a write failure.
    pub fn write_json_new(&self, path: &Path) -> Result<(), Diagnostic> {
        Self::write_export_new(path, &self.json()?)
    }

    /// Writes already serialized analysis or measurement JSON with exclusive creation.
    /// # Arguments
    /// * `path` - New destination.
    /// * `json` - Complete Rust serialization.
    /// # Returns
    /// Success once all bytes are synced.
    /// # Errors
    /// Existing file or I/O failure.
    pub(crate) fn write_export_new(path: &Path, json: &str) -> Result<(), Diagnostic> {
        let mut output = std::fs::OpenOptions::new()
            .write(true)
            .create_new(true)
            .open(path)
            .map_err(|error| {
                Diagnostic::new("Export", format!("Choose a new destination. {error}"))
            })?;
        if let Err(error) = output
            .write_all(json.as_bytes())
            .and_then(|()| output.sync_all())
        {
            drop(output);
            let _cleanup = std::fs::remove_file(path);
            return Err(Diagnostic::new("Export", error));
        }
        Ok(())
    }
    /// Borrows and validates a measurement for internal desktop adapters.
    ///
    /// # Returns
    /// A typed view borrowing this capture's unchanged original bytes.
    /// # Errors
    /// Reports parser diagnostics or an unsupported desktop measurement.
    pub(crate) fn decoded(&self) -> Result<DecodedPnm<'_>, Diagnostic> {
        let decoded = PnmFile::from_bytes(&self.bytes).decode(ParseLimits::default())?;
        match decoded {
            DecodedPnm::CmtsUpstreamRxMer(_) => Ok(decoded),
            DecodedPnm::UpstreamPreEqualization(_) => Ok(decoded),
            DecodedPnm::ConstellationDisplay(_) | DecodedPnm::RxMer(_) | DecodedPnm::SpectrumAnalysis(_) | DecodedPnm::ChannelEstimate(_) | DecodedPnm::Histogram(_) | DecodedPnm::FecSummary(_) | DecodedPnm::ModulationProfile(_) => Ok(decoded),
            _ => Err(Diagnostic::new("UnsupportedViewer", "This viewer supports RxMER, Spectrum Analyzer, DS Channel Estimation, Histogram, FEC Summary, Modulation Profile, Constellation Display and current/last-update Upstream Pre-EQ captures. Other formats remain available in pnm-decode.")),
        }
    }
    /// Borrows the source identity and unchanged bytes for internal adapters.
    /// # Returns
    /// Display filename and bytes with this capture's lifetime; no I/O or copy.
    pub(crate) fn original_source(&self) -> (&str, &[u8]) {
        (&self.filename, &self.bytes)
    }
    fn parsed(&self) -> Result<CmDsOfdmRxMer<'_>, Diagnostic> {
        match PnmFile::from_bytes(&self.bytes).decode(ParseLimits::default())? {
            DecodedPnm::RxMer(capture) => Ok(capture),
            _ => Err(Diagnostic::new("UnsupportedViewer", "This first viewer supports RxMER captures. Other formats remain available in pnm-decode.")),
        }
    }
    /// Returns small presentation metadata without sample arrays.
    /// # Returns
    /// Filename, channel, MAC and sample-grid information.
    /// # Errors
    /// Propagates parser validation failures.
    pub fn metadata(&self) -> Result<Metadata, Diagnostic> {
        let parsed = self.parsed()?;
        Ok(Metadata {
            filename: self.filename.clone(),
            channel_id: parsed.channel_id,
            mac_address: parsed
                .mac_address
                .iter()
                .map(|octet| format!("{octet:02x}"))
                .collect::<Vec<_>>()
                .join(":"),
            sample_count: parsed.raw_values().len(),
            spacing_khz: parsed.subcarrier_spacing_khz,
        })
    }
    /// Returns an exact, bounded sample window, preserving null gaps.
    /// # Arguments
    /// * `start` - Zero-based sample index, at most the sample count.
    /// # Returns
    /// Up to 1024 consecutive frequency/dB points; no decimation is applied.
    /// # Errors
    /// Rejects out-of-range starts and propagates parsing errors.
    pub fn viewport(&self, start: usize) -> Result<Viewport, Diagnostic> {
        let parsed = self.parsed()?;
        let total = parsed.raw_values().len();
        if start > total {
            return Err(Diagnostic::new(
                "InvalidRange",
                "Sample window is outside this capture.",
            ));
        }
        let points: Vec<Point> = parsed
            .frequencies_hz()?
            .zip(parsed.values_db())
            .skip(start)
            .take(MAX_VIEW_SAMPLES)
            .enumerate()
            .map(|(index, (frequency_hz, rxmer_db))| Point {
                sample_index: start + index,
                frequency_hz,
                rxmer_db,
            })
            .collect();
        Ok(Viewport {
            count: points.len(),
            start,
            total,
            points,
        })
    }
    /// Returns a bounded overview of any sample range for interactive zoom.
    ///
    /// # Arguments
    /// * `start` - First sample index.
    /// * `count` - Number of samples in the requested range.
    /// # Returns
    /// At most 1024 points with original sample indices. Small ranges are exact.
    /// Larger ranges retain ordered bucket extrema and both range endpoints.
    /// A bucket containing missing data is represented by a gap, conservatively
    /// hiding its valid values until zoomed rather than bridging missing data.
    /// # Errors
    /// Rejects ranges outside the capture and propagates parser errors.
    pub fn range_viewport(&self, start: usize, count: usize) -> Result<Viewport, Diagnostic> {
        self.parsed()?;
        let view = self.chart_range(start, count)?;
        Ok(Viewport {
            start: view.start,
            count: view.count,
            total: view.total,
            points: view
                .points
                .into_iter()
                .map(|point| Point {
                    sample_index: point.sample_index,
                    frequency_hz: point.frequency_hz,
                    rxmer_db: point.value,
                })
                .collect(),
        })
    }

    /// Generates full-resolution core JSON for a file export, never a viewport.
    /// # Returns
    /// The parser's JSON with null missing values, plus derived spectrum bandwidth
    /// or channel-estimation analysis for those measurement types.
    /// # Errors
    /// Reports parsing or the 16 MiB JSON serialization limit.
    pub fn json(&self) -> Result<String, Diagnostic> {
        let decoded = self.decoded()?;
        let result = match &decoded {
            DecodedPnm::ChannelEstimate(capture) => {
                let export = channel_estimation::ChannelEstimationExport {
                    capture,
                    channel_estimation_analysis:
                        channel_estimation::ChannelEstimationAnalysis::from_capture(capture)?,
                };
                pnm::common::json::to_json(&export, pnm::common::json::DEFAULT_MAX_JSON_BYTES)
            }
            DecodedPnm::SpectrumAnalysis(capture) => {
                let export = spectrum_analysis::SpectrumExport {
                    capture,
                    spectrum_analysis: spectrum_analysis::SpectrumAnalysis::from_capture(capture)?,
                };
                pnm::common::json::to_json(&export, pnm::common::json::DEFAULT_MAX_JSON_BYTES)
            }
            _ => decoded.to_json(pnm::common::json::DEFAULT_MAX_JSON_BYTES),
        };
        result.map_err(|error| Diagnostic::new("Json", error))
    }
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn full_range_overview_and_zoom_are_bounded() {
        let capture =
            Capture::from_bytes(pnm_fixtures::RXMER.to_vec(), "rxmer.bin".into()).unwrap();
        let overview = capture.range_viewport(0, 7480).unwrap();
        assert_eq!(overview.count, 7480);
        assert!(overview.points.len() <= MAX_VIEW_SAMPLES);
        assert_eq!(overview.points.first().unwrap().frequency_hz, 640_000_000);
        assert_eq!(overview.points.last().unwrap().frequency_hz, 826_975_000);
        assert!(overview
            .points
            .windows(2)
            .all(|pair| pair[0].sample_index < pair[1].sample_index));
        let detail = capture.range_viewport(7000, 480).unwrap();
        assert_eq!(detail.points.len(), 480);
        assert_eq!(detail.points[0].sample_index, 7000);
        assert_eq!(detail.points[479].sample_index, 7479);
        assert!(capture.range_viewport(7480, 0).unwrap().points.is_empty());
        assert!(capture.range_viewport(7480, 1).is_err());
        assert!(capture.range_viewport(usize::MAX, 2).is_err());
    }
    #[test]
    fn overview_preserves_extrema_and_does_not_bridge_gaps() {
        let mut bytes = pnm_fixtures::RXMER.to_vec();
        let payload_start = bytes.len() - 7480;
        bytes[payload_start..].fill(160);
        bytes[payload_start + 105] = 0;
        bytes[payload_start + 106] = 240;
        bytes[payload_start + 205] = 255;
        let capture = Capture::from_bytes(bytes, "synthetic.bin".into()).unwrap();
        let overview = capture.range_viewport(0, 7480).unwrap();
        assert!(overview
            .points
            .iter()
            .any(|point| point.sample_index == 105 && point.rxmer_db == Some(0.0)));
        assert!(overview
            .points
            .iter()
            .any(|point| point.sample_index == 106 && point.rxmer_db == Some(60.0)));
        assert!(overview
            .points
            .iter()
            .any(|point| point.sample_index == 205 && point.rxmer_db.is_none()));
        let detail = capture.range_viewport(200, 10).unwrap();
        assert_eq!(detail.points.len(), 10);
        assert_eq!(detail.points[5].rxmer_db, None);
        assert_eq!(detail.points[6].rxmer_db, Some(40.0));
    }
    #[test]
    fn export_preserves_existing_files_and_original_capture() {
        let folder = tempfile::tempdir().unwrap();
        let input = folder.path().join("capture.bin");
        std::fs::write(&input, pnm_fixtures::RXMER).unwrap();
        let capture = Capture::read(&input).unwrap();
        assert!(capture.write_json_new(&input).is_err());
        assert_eq!(std::fs::read(&input).unwrap(), pnm_fixtures::RXMER);
        let output = folder.path().join("capture.json");
        capture.write_json_new(&output).unwrap();
        assert_eq!(
            std::fs::read_to_string(&output).unwrap(),
            capture.json().unwrap()
        );
        assert!(capture.write_json_new(&output).is_err());
    }
    #[test]
    fn fixture_viewport_and_export_are_consistent() {
        let capture =
            Capture::from_bytes(pnm_fixtures::RXMER.to_vec(), "rxmer.bin".into()).unwrap();
        let view = capture.viewport(0).unwrap();
        assert_eq!(view.total, 7480);
        assert_eq!(view.points.len(), 1024);
        assert_eq!(view.points[0].frequency_hz, 640_000_000);
        assert_eq!(view.points[0].rxmer_db, Some(42.75));
        assert_eq!(capture.viewport(7168).unwrap().points.len(), 312);
        assert!(capture.viewport(7481).is_err());
        let json: serde_json::Value = serde_json::from_str(&capture.json().unwrap()).unwrap();
        assert_eq!(json["values"].as_array().unwrap().len(), 7480);
        assert_eq!(json["values"][0], 42.75);
    }
    #[test]
    fn missing_samples_remain_null() {
        let mut bytes = pnm_fixtures::RXMER.to_vec();
        *bytes.last_mut().unwrap() = 0xff;
        let capture = Capture::from_bytes(bytes, "synthetic-missing.bin".into()).unwrap();
        assert_eq!(capture.viewport(7479).unwrap().points[0].rxmer_db, None);
        let dto = serde_json::to_value(capture.viewport(7479).unwrap()).unwrap();
        assert_eq!(dto["start"], 7479);
        assert_eq!(dto["total"], 7480);
        assert_eq!(dto["points"][0]["frequency_hz"], 826_975_000);
        assert!(dto["points"][0]["rxmer_db"].is_null());
    }
    #[test]
    fn reject_invalid_and_oversized_captures() {
        assert!(Capture::from_bytes(vec![0; 4], "bad".into()).is_err());
        assert!(Capture::from_bytes(vec![0; MAX_INPUT_BYTES + 1], "large".into()).is_err());
    }
}
