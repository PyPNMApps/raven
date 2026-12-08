/*
 * Copyright 2026 RAVEN contributors
 * SPDX-License-Identifier: Apache-2.0
 */
//! Typed scalar, histogram and spectrum metadata; values come from core iterators.
use super::{wire::*, Metadata, Projection};
use crate::records::*;
use pnm::{
    diagnostic::ParseError,
    pnm::{
        analysis::common::spectrum::GroupKey as SpectrumGrid,
        data_type::{
            units::HZ_PER_KHZ, ChannelId, FrequencyHz, HistogramSymmetry, MacAddress,
            NoiseBandwidth, SampleCount, SegmentBinCount, SubcarrierIdx, SubcarrierSpacingKhz,
            WindowFunction,
        },
        parser::{
            cm_ds_hist::CmDsHist,
            cm_ds_ofdm_rx_mer::CmDsOfdmRxMer,
            cm_spectrum_analysis::CmSpectrumAnalysis,
            cmts_us_ofdma_rxmer::{CmtsUsOfdmaRxMer, SampleStatus},
        },
    },
};
use pyo3::IntoPyObjectRef;
use serde::Serialize;

// Core's canonical measurement_type is distinct from the binding's family discriminator.
// Preserve cmts_us_ofdma_rxmer for dispatch and this original serialized value for metadata.
const CMTS_CANONICAL_MEASUREMENT_TYPE: &str = "cmts_upstream_ofdma_rxmer";

/// Downstream RxMER source/grid metadata, distinct from the record values.
#[derive(Serialize, IntoPyObjectRef)]
pub(crate) struct RxMerMetadata {
    channel_id: ChannelId,
    mac_address: MacAddressText,
    subcarrier_zero_frequency_hz: FrequencyHz,
    first_active_subcarrier_index: SubcarrierIdx,
    subcarrier_spacing_hz: FrequencyHz,
    sample_count: SampleCount,
    data_length_bytes: usize,
}
/// Compatibility CMTS metadata, with original padded identifiers and wire selections retained.
#[derive(Serialize, IntoPyObjectRef)]
pub(crate) struct CmtsMetadata {
    measurement_type: &'static str,
    device_role: &'static str,
    channel_direction: &'static str,
    docsis_version_context: Option<String>,
    file_type_identifier: &'static str,
    value_units: &'static str,
    if_index: u32,
    ccap_id: String,
    #[pyo3(into_py_with=byte_vec_into_python)]
    ccap_id_raw: Vec<u8>,
    #[pyo3(into_py_with=byte_array_into_python::<6>)]
    rpd_id: MacAddress,
    rpd_port: u8,
    cm_mac_address: MacAddressText,
    number_of_averages: u16,
    pre_eq_raw: u8,
    subcarrier_zero_frequency_hz: FrequencyHz,
    first_active_subcarrier_index: SubcarrierIdx,
    subcarrier_spacing_khz: SubcarrierSpacingKhz,
    sample_count: SampleCount,
}
/// Independent dwell/hit array lengths, with the source symmetry code unchanged.
#[derive(Serialize, IntoPyObjectRef)]
pub(crate) struct HistogramMetadata {
    mac_address: MacAddressText,
    symmetry_code: HistogramSymmetry,
    dwell_count: usize,
    hit_count: usize,
}
/// Encoded spectrum acquisition plus existing native grid/RBW availability.
#[derive(Serialize, IntoPyObjectRef)]
pub(crate) struct SpectrumMetadata {
    channel_id: ChannelId,
    mac_address: MacAddressText,
    first_segment_center_frequency_hz: FrequencyHz,
    last_segment_center_frequency_hz: FrequencyHz,
    segment_frequency_span_hz: FrequencyHz,
    bins_per_segment: SegmentBinCount,
    encoded_enbw: NoiseBandwidth,
    window_function_code: WindowFunction,
    sample_count: SampleCount,
    resolution_bandwidth_hz: Option<f64>,
    frequency_status: FrequencyAvailability,
    frequency_error: Option<&'static str>,
}

/// Builds downstream MER records using the core's checked frequency/value iterators.
/// # Arguments
/// * `capture` - Validated downstream capture, borrowed only during projection.
/// # Returns
/// Typed source/grid metadata and records from native iterators.
/// # Errors
/// Preserves the core frequency-axis error.
pub(super) fn rxmer(capture: &CmDsOfdmRxMer<'_>) -> Result<Projection, ParseError> {
    let records = capture
        .raw_values()
        .iter()
        .copied()
        .zip(capture.values_db())
        .zip(capture.frequencies_hz()?)
        .enumerate()
        .map(|(ordinal, ((raw, rxmer_db), frequency_hz))| RxMerRecord {
            subcarrier_index: usize::from(capture.first_active_subcarrier_index) + ordinal,
            frequency_hz,
            raw,
            rxmer_db,
            valid: rxmer_db.is_some(),
            status: if rxmer_db.is_some() {
                SampleStatus::Valid
            } else {
                SampleStatus::Unavailable
            },
        })
        .collect();
    let metadata = RxMerMetadata {
        channel_id: capture.channel_id,
        mac_address: mac_text(capture.mac_address),
        subcarrier_zero_frequency_hz: capture.subcarrier_zero_frequency_hz,
        first_active_subcarrier_index: capture.first_active_subcarrier_index,
        subcarrier_spacing_hz: FrequencyHz::from(capture.subcarrier_spacing_khz) * HZ_PER_KHZ,
        sample_count: capture.raw_values().len(),
        data_length_bytes: capture.raw_values().len(),
    };
    Ok(Projection {
        metadata: Metadata::RxMer(metadata),
        records: Records::RxMer(records),
    })
}
/// Preserves the existing CMTS metadata/sample contract while sharing its source allocation.
/// # Arguments
/// * `capture` - Validated CMTS capture and its original padded metadata.
/// # Returns
/// Compatibility metadata and sample records without JSON reconstruction.
pub(super) fn cmts(capture: &CmtsUsOfdmaRxMer<'_>) -> Projection {
    let source = capture.metadata();
    let records = capture
        .samples()
        .map(|sample| RxMerRecord {
            subcarrier_index: usize::from(sample.subcarrier_index),
            frequency_hz: sample.frequency_hz,
            raw: sample.raw,
            rxmer_db: sample.rxmer_db,
            valid: sample.valid,
            status: sample.status,
        })
        .collect();
    let metadata = CmtsMetadata {
        measurement_type: CMTS_CANONICAL_MEASUREMENT_TYPE,
        device_role: "CMTS/CCAP",
        channel_direction: "upstream",
        docsis_version_context: None,
        file_type_identifier: "0x504E4E69",
        value_units: "dB",
        if_index: source.if_index,
        ccap_id: source.ccap_id.to_owned(),
        ccap_id_raw: source.ccap_id_raw.to_vec(),
        rpd_id: source.rpd_id,
        rpd_port: source.rpd_port,
        cm_mac_address: mac_text(source.cm_mac_address),
        number_of_averages: source.number_of_averages,
        pre_eq_raw: source.pre_eq_raw,
        subcarrier_zero_frequency_hz: source.subcarrier_zero_frequency_hz,
        first_active_subcarrier_index: source.first_active_subcarrier_index,
        subcarrier_spacing_khz: source.subcarrier_spacing_khz,
        sample_count: capture.raw_values().len(),
    };
    Projection {
        metadata: Metadata::Cmts(metadata),
        records: Records::RxMer(records),
    }
}
/// Retains separate count-series identities and lengths without guessing physical bin positions.
/// # Arguments
/// * `capture` - Validated capture with independent native dwell/hit sequences.
/// # Returns
/// Typed metadata and source-ordered records, without physical-bin inference.
pub(super) fn histogram(capture: &CmDsHist<'_>) -> Projection {
    let dwell: Vec<_> = capture
        .dwell_counts()
        .enumerate()
        .map(|(bin_index, count)| HistogramRecord {
            series: HistogramSeries::Dwell,
            bin_index,
            count,
        })
        .collect();
    let hits: Vec<_> = capture
        .hit_counts()
        .enumerate()
        .map(|(bin_index, count)| HistogramRecord {
            series: HistogramSeries::Hit,
            bin_index,
            count,
        })
        .collect();
    let metadata = HistogramMetadata {
        mac_address: mac_text(capture.mac_address),
        symmetry_code: capture.symmetry,
        dwell_count: dwell.len(),
        hit_count: hits.len(),
    };
    let records = dwell.into_iter().chain(hits).collect();
    Projection {
        metadata: Metadata::Histogram(metadata),
        records: Records::Histogram(records),
    }
}
/// Projects native spectrum bins and acquisition settings without introducing frequency math.
/// # Arguments
/// * `capture` - Validated spectrum capture with native amplitude/configuration fields.
/// # Returns
/// Typed records and native grid/RBW availability, retaining errors as metadata.
pub(super) fn spectrum(capture: &CmSpectrumAnalysis<'_>) -> Projection {
    let grid = SpectrumGrid::from_capture(capture);
    let (frequencies, error) = match grid.frequencies_hz() {
        Ok(axis) => (Some(axis), None),
        Err(error) => (None, Some(error)),
    };
    let (encoded_samples, _) = capture.raw_values().as_chunks::<ENCODED_AMPLITUDE_BYTES>();
    let records = capture
        .amplitudes_db()
        .zip(encoded_samples)
        .enumerate()
        .map(|(sample_index, (amplitude_dbmv, bytes))| SpectrumRecord {
            sample_index,
            segment_index: sample_index / usize::from(capture.num_bins_per_segment),
            bin_index: sample_index % usize::from(capture.num_bins_per_segment),
            frequency_hz: frequencies
                .as_ref()
                .and_then(|axis| axis.get(sample_index).copied()),
            amplitude_dbmv,
            encoded_amplitude: *bytes,
        })
        .collect();
    let metadata = SpectrumMetadata {
        channel_id: capture.channel_id,
        mac_address: mac_text(capture.mac_address),
        first_segment_center_frequency_hz: capture.first_segment_center_frequency,
        last_segment_center_frequency_hz: capture.last_segment_center_frequency,
        segment_frequency_span_hz: capture.segment_frequency_span,
        bins_per_segment: capture.num_bins_per_segment,
        encoded_enbw: capture.equivalent_noise_bandwidth,
        window_function_code: capture.window_function,
        sample_count: capture.raw_values().len() / ENCODED_AMPLITUDE_BYTES,
        resolution_bandwidth_hz: grid.resolution_bandwidth_hz(),
        frequency_status: if frequencies.is_some() {
            FrequencyAvailability::Available
        } else {
            FrequencyAvailability::Unavailable
        },
        frequency_error: error,
    };
    Projection {
        metadata: Metadata::Spectrum(metadata),
        records: Records::Spectrum(records),
    }
}
