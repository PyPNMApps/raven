/*
 * Copyright 2026 PNM Viewer contributors
 * SPDX-License-Identifier: Apache-2.0
 */
//! Typed profile/flow metadata and flattened records, retaining nested source identities.
use super::{wire::*, Metadata, Projection};
use crate::records::*;
use pnm::pnm::{
    analysis::downstream::modulation_profile::ModulationProfileAnalysis,
    data_type::{
        units::HZ_PER_KHZ, CaptureTime, ChannelId, FecSummaryType, FrequencyHz, LatencyBinEdge,
        ProfileCount, ProfileId, RecordCount, SampleCount, ServiceFlowId, ServiceFlowLabel,
        SubcarrierIdx,
    },
    parser::{
        cm_ds_ofdm_fec_summary::CmDsOfdmFecSummary,
        cm_ds_ofdm_modulation_profile::CmDsOfdmModulationProfile, cm_latency_rpt::CmLatencyRpt,
    },
};
use pyo3::{
    prelude::*,
    types::{PyAny, PyDict, PyList},
    IntoPyObjectRef,
};
use serde::Serialize;
use std::borrow::Cow;

/// Profile identity/count, including profiles with no interval records.
#[derive(Serialize, IntoPyObjectRef)]
struct FecProfileMetadata {
    profile_id: ProfileId,
    interval_count: RecordCount,
}
/// Original FEC selection and profile descriptors; common-header time remains absent.
#[derive(Serialize, IntoPyObjectRef)]
pub(crate) struct FecMetadata {
    channel_id: ChannelId,
    mac_address: MacAddressText,
    summary_type_code: FecSummaryType,
    profile_count: ProfileCount,
    profiles: Vec<FecProfileMetadata>,
}
/// Compact profile summary reusing the original core analysis model without another calculation.
#[derive(Serialize, IntoPyObjectRef)]
struct ProfileMetadata {
    profile_id: ProfileId,
    scheme_count: usize,
    #[pyo3(into_py_with=capacity_into_python)]
    analysis: ModulationProfileAnalysis,
}
/// Modulation acquisition and profile summaries, separate from compact scheme records.
#[derive(Serialize, IntoPyObjectRef)]
pub(crate) struct ModulationMetadata {
    channel_id: ChannelId,
    mac_address: MacAddressText,
    subcarrier_zero_frequency_hz: FrequencyHz,
    first_active_subcarrier_index: SubcarrierIdx,
    subcarrier_spacing_hz: FrequencyHz,
    profile_count: ProfileCount,
    profiles: Vec<ProfileMetadata>,
}
/// Native service-flow configuration; labels and bin-edge units remain exactly encoded.
#[derive(Serialize, IntoPyObjectRef)]
struct FlowMetadata {
    sf_id: ServiceFlowId,
    #[pyo3(into_py_with=byte_array_into_python::<16>)]
    sf_label_bytes: ServiceFlowLabel,
    bin_edges_hundredths_ms: Vec<LatencyBinEdge>,
    first_snapshot_start_timestamp: CaptureTime,
    snapshot_count: SampleCount,
}
/// Flow descriptors without copying their complete snapshot/counter arrays into metadata.
#[derive(Serialize, IntoPyObjectRef)]
pub(crate) struct LatencyMetadata {
    mac_address: MacAddressText,
    flow_count: u8,
    flows: Vec<FlowMetadata>,
}
fn capacity_into_python<'py>(
    analysis: Cow<'_, ModulationProfileAnalysis>,
    py: Python<'py>,
) -> PyResult<Bound<'py, PyAny>> {
    // Foreign conversion of the existing analysis type; JSON still uses its own Serialize.
    let output = PyDict::new(py);
    output.set_item("data_subcarrier_count", analysis.data_subcarrier_count)?;
    output.set_item("data_bits_per_symbol", analysis.data_bits_per_symbol)?;
    output.set_item("data_bandwidth_hz", analysis.data_bandwidth_hz)?;
    output.set_item(
        "theoretical_throughput_bps",
        analysis.theoretical_throughput_bps,
    )?;
    output.set_item(
        "useful_symbol_duration_s",
        analysis.useful_symbol_duration_s,
    )?;
    output.set_item(
        "unclassified_subcarrier_count",
        analysis.unclassified_subcarrier_count,
    )?;
    output.set_item("complete", analysis.complete)?;
    output.set_item("basis", analysis.basis)?;
    output.set_item(
        "excluded_overheads",
        PyList::new(py, analysis.excluded_overheads.iter().copied())?,
    )?;
    Ok(output.into_any())
}
/// Retains original source profile/interval order and exact unsigned codeword counters.
/// # Arguments
/// * `capture` - Validated FEC capture and profile interval iterators.
/// # Returns
/// Source-ordered typed intervals and profile descriptors, including empty profiles.
pub(super) fn fec(capture: &CmDsOfdmFecSummary<'_>) -> Projection {
    let records = capture
        .fec_summary_data
        .iter()
        .flat_map(|profile| {
            profile
                .entries()
                .enumerate()
                .map(move |(interval_index, entry)| FecRecord {
                    profile_id: profile.profile_id,
                    interval_index,
                    timestamp: entry.timestamp,
                    total_codewords: entry.total_codewords,
                    corrected: entry.corrected,
                    uncorrectable: entry.uncorrectable,
                })
        })
        .collect();
    let profiles = capture
        .fec_summary_data
        .iter()
        .map(|profile| FecProfileMetadata {
            profile_id: profile.profile_id,
            interval_count: profile.number_of_sets,
        })
        .collect();
    let metadata = FecMetadata {
        channel_id: capture.channel_id,
        mac_address: mac_text(capture.mac_address),
        summary_type_code: capture.summary_type,
        profile_count: capture.num_profiles,
        profiles,
    };
    Projection {
        metadata: Metadata::Fec(metadata),
        records: Records::Fec(records),
    }
}
/// Retains compact schemes and reuses the existing native capacity calculation per profile.
/// # Arguments
/// * `capture` - Validated compact modulation profile capture.
/// # Returns
/// Typed profile summaries and original core scheme records.
pub(super) fn modulation(capture: &CmDsOfdmModulationProfile<'_>) -> Projection {
    let profiles = capture
        .profiles
        .iter()
        .map(|profile| ProfileMetadata {
            profile_id: profile.profile_id,
            scheme_count: profile.schemes.len(),
            analysis: ModulationProfileAnalysis::calculate(profile, capture.subcarrier_spacing_khz),
        })
        .collect();
    let records = capture
        .profiles
        .iter()
        .flat_map(|profile| {
            profile
                .schemes
                .iter()
                .cloned()
                .enumerate()
                .map(move |(scheme_index, scheme)| ProfileRecord {
                    profile_id: profile.profile_id,
                    scheme_index,
                    scheme,
                })
        })
        .collect();
    let metadata = ModulationMetadata {
        channel_id: capture.channel_id,
        mac_address: mac_text(capture.mac_address),
        subcarrier_zero_frequency_hz: capture.subcarrier_zero_frequency_hz,
        first_active_subcarrier_index: capture.first_active_subcarrier_index,
        subcarrier_spacing_hz: FrequencyHz::from(capture.subcarrier_spacing_khz) * HZ_PER_KHZ,
        profile_count: capture.num_profiles,
        profiles,
    };
    Projection {
        metadata: Metadata::Modulation(metadata),
        records: Records::Modulation(records),
    }
}
/// Retains flow settings once and owns each snapshot without narrowing 64-bit counters.
/// # Arguments
/// * `capture` - Validated flows and their native snapshot/counter arrays.
/// # Returns
/// Flow metadata and typed source-ordered snapshots without numeric narrowing.
pub(super) fn latency(capture: &CmLatencyRpt<'_>) -> Projection {
    let flows = capture
        .latency_data
        .iter()
        .map(|flow| FlowMetadata {
            sf_id: flow.sf_id,
            sf_label_bytes: flow.sf_label_bytes,
            bin_edges_hundredths_ms: flow.bin_edges_hundredths_ms.clone(),
            first_snapshot_start_timestamp: flow.first_snapshot_start_timestamp,
            snapshot_count: flow.snapshots.len(),
        })
        .collect();
    let records = capture
        .latency_data
        .iter()
        .flat_map(|flow| {
            flow.snapshots
                .iter()
                .cloned()
                .enumerate()
                .map(move |(snapshot_index, snapshot)| LatencyRecord {
                    sf_id: flow.sf_id,
                    snapshot_index,
                    snapshot,
                })
        })
        .collect();
    let metadata = LatencyMetadata {
        mac_address: mac_text(capture.mac_address),
        flow_count: capture.num_latency_objects,
        flows,
    };
    Projection {
        metadata: Metadata::Latency(metadata),
        records: Records::Latency(records),
    }
}
