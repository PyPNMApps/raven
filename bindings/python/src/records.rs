/*
 * Copyright 2026 PNM Viewer contributors
 * SPDX-License-Identifier: Apache-2.0
 */
//! Owned binding projections; all scientific values originate in existing pnm APIs.
use pnm::pnm::{
    data_type::{
        AmplitudeDb, CaptureTime, CounterValue, FrequencyHz, IqPair, ProfileId, RxMerDb,
        ServiceFlowId,
    },
    parser::{
        cm_ds_ofdm_modulation_profile::ModulationScheme, cm_latency_rpt::LatencySnapshot,
        cmts_us_ofdma_rxmer::SampleStatus,
    },
};
use serde::Serialize;

#[derive(Serialize)]
pub(super) struct RxMerRecord {
    pub subcarrier_index: usize,
    pub frequency_hz: FrequencyHz,
    pub raw: u8,
    pub rxmer_db: Option<RxMerDb>,
    pub valid: bool,
    pub status: SampleStatus,
}
#[derive(Serialize)]
pub(super) struct ComplexRecord {
    pub sample_index: usize,
    pub subcarrier_index: Option<usize>,
    pub frequency_hz: Option<FrequencyHz>,
    pub encoded_iq: [u8; 4],
    pub iq: Option<IqPair>,
    pub valid: bool,
    pub magnitude_db: Option<f64>,
    pub group_delay_s: Option<f64>,
}
#[derive(Serialize)]
#[serde(rename_all = "snake_case")]
pub(super) enum HistogramSeries {
    Dwell,
    Hit,
}
#[derive(Serialize)]
pub(super) struct HistogramRecord {
    pub series: HistogramSeries,
    pub bin_index: usize,
    pub count: CounterValue,
}
#[derive(Serialize)]
pub(super) struct FecRecord {
    pub profile_id: ProfileId,
    pub interval_index: usize,
    pub timestamp: CaptureTime,
    pub total_codewords: CounterValue,
    pub corrected: CounterValue,
    pub uncorrectable: CounterValue,
}
#[derive(Serialize)]
pub(super) struct SpectrumRecord {
    pub sample_index: usize,
    pub segment_index: usize,
    pub bin_index: usize,
    pub frequency_hz: Option<FrequencyHz>,
    pub amplitude_dbmv: AmplitudeDb,
    pub encoded_amplitude: [u8; 2],
}
#[derive(Serialize)]
pub(super) struct ProfileRecord {
    pub profile_id: ProfileId,
    pub scheme_index: usize,
    pub scheme: ModulationScheme,
}
#[derive(Serialize)]
pub(super) struct LatencyRecord {
    pub sf_id: ServiceFlowId,
    pub snapshot_index: usize,
    #[serde(flatten)]
    pub snapshot: LatencySnapshot,
}

pub(super) enum Records {
    RxMer(Vec<RxMerRecord>),
    Complex(Vec<ComplexRecord>),
    Histogram(Vec<HistogramRecord>),
    Fec(Vec<FecRecord>),
    Spectrum(Vec<SpectrumRecord>),
    Modulation(Vec<ProfileRecord>),
    Latency(Vec<LatencyRecord>),
}
impl Records {
    /// Reports the owned projection count without materializing Python values.
    /// # Returns
    /// Number of family-specific records retained by this native snapshot.
    pub(super) fn len(&self) -> usize {
        match self {
            Self::RxMer(rows) => rows.len(),
            Self::Complex(rows) => rows.len(),
            Self::Histogram(rows) => rows.len(),
            Self::Fec(rows) => rows.len(),
            Self::Spectrum(rows) => rows.len(),
            Self::Modulation(rows) => rows.len(),
            Self::Latency(rows) => rows.len(),
        }
    }
    /// Serializes a caller-validated record slice under the native output budget.
    /// # Arguments
    /// * `start`, `stop` - Checked zero-based half-open indices.
    /// * `budget` - Maximum JSON bytes for this explicitly selected page.
    /// # Returns
    /// One bounded record array, preserving source order and missing values.
    /// # Errors
    /// Propagates output-budget or destination serialization failure.
    pub(super) fn page(
        &self,
        start: usize,
        stop: usize,
        budget: usize,
    ) -> serde_json::Result<String> {
        match self {
            Self::RxMer(rows) => pnm::common::json::to_json(&&rows[start..stop], budget),
            Self::Complex(rows) => pnm::common::json::to_json(&&rows[start..stop], budget),
            Self::Histogram(rows) => pnm::common::json::to_json(&&rows[start..stop], budget),
            Self::Fec(rows) => pnm::common::json::to_json(&&rows[start..stop], budget),
            Self::Spectrum(rows) => pnm::common::json::to_json(&&rows[start..stop], budget),
            Self::Modulation(rows) => pnm::common::json::to_json(&&rows[start..stop], budget),
            Self::Latency(rows) => pnm::common::json::to_json(&&rows[start..stop], budget),
        }
    }
}
