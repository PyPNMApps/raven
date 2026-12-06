/*
 * Copyright 2026 PNM Viewer contributors
 * SPDX-License-Identifier: Apache-2.0
 */
//! Typed dispatch projections; each family adapter owns its metadata and record mapping.
mod complex;
mod nested;
mod scalar;
mod wire;
use crate::records::Records;
use pnm::{diagnostic::ParseError, pnm::parser::pnm_file::DecodedPnm};
use pyo3::{prelude::*, types::PyDict};
use serde::Serialize;
use wire::MeasurementFamily;

/// Stable metadata union without a serialized enum wrapper; no generic JSON domain model.
#[derive(Serialize)]
#[serde(untagged)]
pub(super) enum Metadata {
    RxMer(scalar::RxMerMetadata),
    Cmts(scalar::CmtsMetadata),
    ChannelEstimate(complex::GridMetadata),
    Constellation(complex::ConstellationMetadata),
    UpstreamCurrent(complex::UpstreamMetadata),
    UpstreamLastUpdate(complex::UpstreamMetadata),
    Histogram(scalar::HistogramMetadata),
    Spectrum(scalar::SpectrumMetadata),
    Fec(nested::FecMetadata),
    Modulation(nested::ModulationMetadata),
    Latency(nested::LatencyMetadata),
}
impl Metadata {
    /// Returns the family represented by this exhaustive typed metadata variant.
    /// # Returns
    /// The existing application family discriminator, not a binary registry entry.
    pub(super) fn family(&self) -> MeasurementFamily {
        match self {
            Self::RxMer(_) => MeasurementFamily::DsRxMer,
            Self::Cmts(_) => MeasurementFamily::CmtsRxMer,
            Self::ChannelEstimate(_) => MeasurementFamily::ChannelEstimate,
            Self::Constellation(_) => MeasurementFamily::Constellation,
            Self::UpstreamCurrent(_) => MeasurementFamily::UpstreamCurrent,
            Self::UpstreamLastUpdate(_) => MeasurementFamily::UpstreamLastUpdate,
            Self::Histogram(_) => MeasurementFamily::Histogram,
            Self::Spectrum(_) => MeasurementFamily::Spectrum,
            Self::Fec(_) => MeasurementFamily::Fec,
            Self::Modulation(_) => MeasurementFamily::Modulation,
            Self::Latency(_) => MeasurementFamily::Latency,
        }
    }
    /// Converts known typed metadata directly through PyO3, without Python JSON parsing.
    /// # Arguments
    /// * `py` - Interpreter that will own the copied metadata dictionary.
    /// # Returns
    /// A fresh dictionary preserving the established projected field contract.
    /// # Errors
    /// Propagates Python allocation/conversion failures without dropping fields.
    pub(super) fn to_python<'py>(&self, py: Python<'py>) -> PyResult<Bound<'py, PyDict>> {
        match self {
            Self::RxMer(metadata) => Ok(metadata.into_pyobject(py)?),
            Self::Cmts(metadata) => Ok(metadata.into_pyobject(py)?),
            Self::ChannelEstimate(metadata) => Ok(metadata.into_pyobject(py)?),
            Self::Constellation(metadata) => Ok(metadata.into_pyobject(py)?),
            Self::UpstreamCurrent(metadata) | Self::UpstreamLastUpdate(metadata) => {
                metadata.to_python(py)
            }
            Self::Histogram(metadata) => Ok(metadata.into_pyobject(py)?),
            Self::Spectrum(metadata) => Ok(metadata.into_pyobject(py)?),
            Self::Fec(metadata) => Ok(metadata.into_pyobject(py)?),
            Self::Modulation(metadata) => Ok(metadata.into_pyobject(py)?),
            Self::Latency(metadata) => Ok(metadata.into_pyobject(py)?),
        }
    }
}
/// One immutable native measurement projection, sharing original input in its caller.
pub(super) struct Projection {
    pub metadata: Metadata,
    pub records: Records,
}
impl Projection {
    /// Selects the family adapter after authoritative core decoding.
    /// # Arguments
    /// * `decoded` - Validated existing Rust measurement.
    /// # Returns
    /// Owned typed metadata/records with no independent parser or scientific calculation.
    /// # Errors
    /// Preserves existing Rust frequency/payload diagnostics.
    pub(super) fn from_capture(decoded: &DecodedPnm<'_>) -> Result<Self, ParseError> {
        match decoded {
            DecodedPnm::RxMer(capture) => scalar::rxmer(capture),
            DecodedPnm::CmtsUpstreamRxMer(capture) => Ok(scalar::cmts(capture)),
            DecodedPnm::ChannelEstimate(capture) => Ok(complex::channel_estimate(capture)),
            DecodedPnm::ConstellationDisplay(capture) => Ok(complex::constellation(capture)),
            DecodedPnm::UpstreamPreEqualization(capture) => Ok(complex::upstream(capture)),
            DecodedPnm::Histogram(capture) => Ok(scalar::histogram(capture)),
            DecodedPnm::FecSummary(capture) => Ok(nested::fec(capture)),
            DecodedPnm::SpectrumAnalysis(capture) => Ok(scalar::spectrum(capture)),
            DecodedPnm::ModulationProfile(capture) => Ok(nested::modulation(capture)),
            DecodedPnm::LatencyReport(capture) => Ok(nested::latency(capture)),
        }
    }
}
