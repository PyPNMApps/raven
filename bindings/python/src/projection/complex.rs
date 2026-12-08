/*
 * Copyright 2026 RAVEN contributors
 * SPDX-License-Identifier: Apache-2.0
 */
//! Complex-family typed adapters and named optional coordinate/response context.
use super::{wire::*, Metadata, Projection};
use crate::records::{ComplexRecord, Records};
use pnm::{
    common::signal_processing::qam::{QamOrder, QamScaleFactor},
    pnm::{
        analysis::{
            downstream::channel_estimation::{ChannelEstimateAggregate, Series},
            downstream::constellation::mer::MerResult,
            upstream::pre_equalization::PreEqualizationAnalysis,
        },
        data_type::{
            units::HZ_PER_KHZ, BitsPerSymbol, ChannelId, ConstellationModulationOrder,
            DataLengthBytes, FrequencyHz, IqPair, SampleCount, SubcarrierIdx, SymbolCount,
        },
        lib::fixed_point_decoder::QFormat,
        parser::{
            cm_ds_const_disp_meas::CmDsConstDispMeas,
            cm_ds_ofdm_chan_estimate_coef::CmDsOfdmChanEstimateCoef,
            cm_us_ofdma_pre_eq::CmUsOfdmaPreEq, pnm_file_type::PnmFileKind,
            pnm_header::HasPnmHeader,
        },
    },
};
use pyo3::{
    prelude::*,
    types::{PyAny, PyDict},
    IntoPyObjectRef,
};
use serde::Serialize;
use std::borrow::Cow;

/// Coordinate and response roles for complex rows; None means unavailable or inapplicable.
#[derive(Default)]
struct ComplexRecordContext<'response> {
    first_subcarrier_index: Option<usize>,
    frequencies_hz: Option<&'response [FrequencyHz]>,
    magnitude_db: Option<&'response [Option<f64>]>,
    group_delay_s: Option<&'response [Option<f64>]>,
}
impl ComplexRecordContext<'_> {
    fn symbols() -> Self {
        Self::default()
    }
}
/// Common coefficient metadata, with explicit frequency-analysis availability.
#[derive(Serialize, IntoPyObjectRef)]
pub(crate) struct GridMetadata {
    channel_id: ChannelId,
    mac_address: MacAddressText,
    subcarrier_zero_frequency_hz: FrequencyHz,
    first_active_subcarrier_index: SubcarrierIdx,
    subcarrier_spacing_hz: FrequencyHz,
    sample_count: SampleCount,
    data_length_bytes: DataLengthBytes,
    q_format: CoefficientEncoding,
    frequency_status: FrequencyAvailability,
    frequency_error: Option<String>,
}
/// Upstream source/CMTS extension; flattening preserves the existing projected JSON schema.
#[derive(Serialize)]
pub(crate) struct UpstreamMetadata {
    #[serde(flatten)]
    grid: GridMetadata,
    cmts_mac_address: MacAddressText,
    source_type: &'static str,
}
impl UpstreamMetadata {
    /// Converts the typed shared grid and upstream extension into the established flat dict.
    /// # Arguments
    /// * `py` - Interpreter owning the copied dictionary.
    /// # Returns
    /// The original flattened upstream metadata fields.
    /// # Errors
    /// Propagates Python allocation or dictionary-insertion failures.
    pub(super) fn to_python<'py>(&self, py: Python<'py>) -> PyResult<Bound<'py, PyDict>> {
        let output = (&self.grid).into_pyobject(py)?;
        output.set_item("cmts_mac_address", &self.cmts_mac_address)?;
        output.set_item("source_type", self.source_type)?;
        Ok(output)
    }
}
/// Deliberately compact reference metadata; canonical export retains complete reference arrays.
#[derive(Serialize, IntoPyObjectRef)]
struct ReferenceSummary {
    order: QamOrder,
    bit_loading: BitsPerSymbol,
    scale_factor: QamScaleFactor,
}
/// Existing core analysis plus compact reference, without recomputing or copying its ideal grid.
#[derive(Serialize, IntoPyObjectRef)]
struct ConstellationSummary {
    decision_rule: &'static str,
    normalization: &'static str,
    soft_samples_rescaled: bool,
    #[pyo3(into_py_with=mer_into_python)]
    mer: MerResult,
    reference: Option<ReferenceSummary>,
}
/// Typed constellation acquisition and analysis summary, separate from sample records.
#[derive(Serialize, IntoPyObjectRef)]
pub(crate) struct ConstellationMetadata {
    channel_id: ChannelId,
    mac_address: MacAddressText,
    subcarrier_zero_frequency_hz: FrequencyHz,
    subcarrier_spacing_hz: FrequencyHz,
    actual_modulation_order: ConstellationModulationOrder,
    num_sample_symbols: SymbolCount,
    sample_count: SampleCount,
    data_length_bytes: DataLengthBytes,
    q_format: CoefficientEncoding,
    analysis: ConstellationSummary,
}
fn mer_into_python<'py>(mer: Cow<'_, MerResult>, py: Python<'py>) -> PyResult<Bound<'py, PyAny>> {
    // This is the sole foreign conversion of the existing core MerResult, not a duplicate model.
    let output = PyDict::new(py);
    output.set_item("mer_db", mer.mer_db)?;
    output.set_item("sample_count", mer.sample_count)?;
    output.set_item("signal_power", mer.signal_power)?;
    output.set_item("error_power", mer.error_power)?;
    output.set_item("rms_evm_percent", mer.rms_evm_percent)?;
    output.set_item(
        "calculation_status",
        mer_status_wire_name(&mer.calculation_status)?,
    )?;
    Ok(output.into_any())
}
fn complex_records(
    samples: impl Iterator<Item = Option<IqPair>>,
    encoded: &[u8],
    context: ComplexRecordContext<'_>,
) -> Records {
    let (encoded_pairs, _) = encoded.as_chunks::<ENCODED_IQ_PAIR_BYTES>();
    Records::Complex(
        samples
            .zip(encoded_pairs)
            .enumerate()
            .map(|(index, (iq, bytes))| ComplexRecord {
                sample_index: index,
                subcarrier_index: context.first_subcarrier_index.map(|first| first + index),
                frequency_hz: context
                    .frequencies_hz
                    .and_then(|axis| axis.get(index).copied()),
                encoded_iq: *bytes,
                iq,
                valid: iq.is_some(),
                magnitude_db: context
                    .magnitude_db
                    .and_then(|values| values.get(index).copied().flatten()),
                group_delay_s: context
                    .group_delay_s
                    .and_then(|values| values.get(index).copied().flatten()),
            })
            .collect(),
    )
}
/// Projects existing complex-average magnitude/delay without changing coefficient values.
/// # Arguments
/// * `capture` - Validated channel-estimation capture with raw and decoded I/Q.
/// # Returns
/// Typed coefficients and existing response results; unavailable analysis stays explicit.
pub(super) fn channel_estimate(capture: &CmDsOfdmChanEstimateCoef<'_>) -> Projection {
    let response = Series::from_capture(capture, String::new())
        .and_then(|series| ChannelEstimateAggregate::calculate(&[&series]));
    let (frequencies, magnitudes, delays, error) = match response {
        Ok(response) => (
            Some(response.frequencies_hz),
            Some(response.average_magnitude_db),
            Some(response.group_delay_s),
            None,
        ),
        Err(error) => (None, None, None, Some(error.to_owned())),
    };
    let records = complex_records(
        capture.iq(),
        capture.raw_iq(),
        ComplexRecordContext {
            first_subcarrier_index: Some(usize::from(capture.first_active_subcarrier_index)),
            frequencies_hz: frequencies.as_deref(),
            magnitude_db: magnitudes.as_deref(),
            group_delay_s: delays.as_deref(),
        },
    );
    let metadata = GridMetadata {
        channel_id: capture.channel_id,
        mac_address: mac_text(capture.mac_address),
        subcarrier_zero_frequency_hz: capture.subcarrier_zero_frequency_hz,
        first_active_subcarrier_index: capture.first_active_subcarrier_index,
        subcarrier_spacing_hz: FrequencyHz::from(capture.subcarrier_spacing_khz) * HZ_PER_KHZ,
        sample_count: capture.raw_iq().len() / ENCODED_IQ_PAIR_BYTES,
        data_length_bytes: capture.data_length,
        q_format: CoefficientEncoding(QFormat::S2_13),
        frequency_status: if frequencies.is_some() {
            FrequencyAvailability::Available
        } else {
            FrequencyAvailability::Unavailable
        },
        frequency_error: error,
    };
    Projection {
        metadata: Metadata::ChannelEstimate(metadata),
        records,
    }
}
/// Projects constellation acquisition and existing MER analysis without rescaling measured samples.
/// # Arguments
/// * `capture` - Validated constellation capture with its existing analysis.
/// # Returns
/// Source-order complex symbols and a compact reference metadata summary.
pub(super) fn constellation(capture: &CmDsConstDispMeas<'_>) -> Projection {
    let analysis = &capture.constellation_analysis;
    let summary = ConstellationSummary {
        decision_rule: analysis.decision_rule,
        normalization: analysis.normalization,
        soft_samples_rescaled: analysis.soft_samples_rescaled,
        mer: analysis.mer,
        reference: analysis.reference.map(|reference| ReferenceSummary {
            order: reference.order,
            bit_loading: reference.bit_loading,
            scale_factor: reference.scale_factor,
        }),
    };
    let metadata = ConstellationMetadata {
        channel_id: capture.channel_id,
        mac_address: mac_text(capture.mac_address),
        subcarrier_zero_frequency_hz: capture.subcarrier_zero_frequency_hz,
        subcarrier_spacing_hz: FrequencyHz::from(capture.subcarrier_spacing_khz) * HZ_PER_KHZ,
        actual_modulation_order: capture.actual_modulation_order,
        num_sample_symbols: capture.num_sample_symbols,
        sample_count: capture.raw_iq().len() / ENCODED_IQ_PAIR_BYTES,
        data_length_bytes: capture.data_length,
        q_format: CoefficientEncoding(QFormat::S2_13),
        analysis: summary,
    };
    Projection {
        metadata: Metadata::Constellation(metadata),
        records: complex_records(
            capture.iq(),
            capture.raw_iq(),
            ComplexRecordContext::symbols(),
        ),
    }
}
/// Projects current/last-update corrections from their existing core response analysis.
/// # Arguments
/// * `capture` - Validated current or last-update capture, identified by core header kind.
/// # Returns
/// Typed source-specific coefficients and existing native response analysis.
pub(super) fn upstream(capture: &CmUsOfdmaPreEq<'_>) -> Projection {
    let last =
        capture.pnm_header().descriptor().kind == PnmFileKind::UpstreamPreEqualizationLastUpdate;
    let (frequencies, magnitudes, delays, error) =
        match PreEqualizationAnalysis::from_capture(capture) {
            Ok(response) => (
                Some(response.frequencies_hz),
                Some(response.magnitude_db),
                Some(
                    response
                        .group_delay
                        .into_iter()
                        .map(|point| point.delay_s)
                        .collect::<Vec<_>>(),
                ),
                None,
            ),
            Err(error) => (None, None, None, Some(error.to_string())),
        };
    let records = complex_records(
        capture.iq(),
        capture.raw_iq(),
        ComplexRecordContext {
            first_subcarrier_index: Some(usize::from(capture.first_active_subcarrier_index)),
            frequencies_hz: frequencies.as_deref(),
            magnitude_db: magnitudes.as_deref(),
            group_delay_s: delays.as_deref(),
        },
    );
    let grid = GridMetadata {
        channel_id: capture.channel_id,
        mac_address: mac_text(capture.mac_address),
        subcarrier_zero_frequency_hz: capture.subcarrier_zero_frequency_hz,
        first_active_subcarrier_index: capture.first_active_subcarrier_index,
        subcarrier_spacing_hz: FrequencyHz::from(capture.subcarrier_spacing_khz) * HZ_PER_KHZ,
        sample_count: capture.raw_iq().len() / ENCODED_IQ_PAIR_BYTES,
        data_length_bytes: capture.data_length,
        q_format: CoefficientEncoding(if last { QFormat::S1_14 } else { QFormat::S2_13 }),
        frequency_status: if frequencies.is_some() {
            FrequencyAvailability::Available
        } else {
            FrequencyAvailability::Unavailable
        },
        frequency_error: error,
    };
    let metadata = UpstreamMetadata {
        grid,
        cmts_mac_address: mac_text(capture.cmts_mac_address),
        source_type: capture.pnm_header().descriptor().tag,
    };
    Projection {
        metadata: if last {
            Metadata::UpstreamLastUpdate(metadata)
        } else {
            Metadata::UpstreamCurrent(metadata)
        },
        records,
    }
}
