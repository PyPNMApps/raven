/*
 * Copyright 2026 PNM Viewer contributors
 * SPDX-License-Identifier: Apache-2.0
 */
//! Stable adapter identities and explicit foreign conversions, separate from wire codes.
use pnm::pnm::{
    analysis::downstream::constellation::mer::MerStatus, data_type::MacAddress,
    lib::fixed_point_decoder::QFormat,
};
use pyo3::{
    prelude::*,
    types::{PyAny, PyList, PyString},
};
use serde::{Serialize, Serializer};
use std::{borrow::Cow, convert::Infallible};

/// Textual MAC presentation at this boundary; source identity remains six octets.
pub(super) type MacAddressText = String;
/// Original encoded I/Q pair, as delivered by core's four-byte IqSamples view.
pub(super) type EncodedIqPair = [u8; 4];
/// Original encoded amplitude, as delivered by core's two-byte spectrum view.
pub(super) type EncodedAmplitude = [u8; 2];
pub(super) const ENCODED_IQ_PAIR_BYTES: usize = std::mem::size_of::<EncodedIqPair>();
pub(super) const ENCODED_AMPLITUDE_BYTES: usize = std::mem::size_of::<EncodedAmplitude>();

/// Supported Python presentation identities, selected only after core dispatch.
#[derive(Clone, Copy)]
pub(crate) enum MeasurementFamily {
    DsRxMer,
    CmtsRxMer,
    ChannelEstimate,
    Constellation,
    Histogram,
    UpstreamCurrent,
    UpstreamLastUpdate,
    Fec,
    Spectrum,
    Modulation,
    Latency,
}
impl MeasurementFamily {
    /// Returns the stable application identifier, independent of DOCSIS numeric wire values.
    /// # Returns
    /// The stable binding family string; this is not a DOCSIS wire code.
    pub(crate) fn as_str(self) -> &'static str {
        match self {
            Self::DsRxMer => "ds_ofdm_rxmer",
            Self::CmtsRxMer => "cmts_us_ofdma_rxmer",
            Self::ChannelEstimate => "ds_channel_estimation",
            Self::Constellation => "ds_constellation_display",
            Self::Histogram => "ds_histogram",
            Self::UpstreamCurrent => "us_ofdma_pre_eq",
            Self::UpstreamLastUpdate => "us_ofdma_pre_eq_last_update",
            Self::Fec => "ds_fec_summary",
            Self::Spectrum => "spectrum_analysis",
            Self::Modulation => "ds_modulation_profile",
            Self::Latency => "latency_report",
        }
    }
}
impl Serialize for MeasurementFamily {
    /// Serializes the existing stable family string without an enum tag wrapper.
    fn serialize<S: Serializer>(&self, serializer: S) -> Result<S::Ok, S::Error> {
        serializer.serialize_str(self.as_str())
    }
}
impl<'py> IntoPyObject<'py> for &MeasurementFamily {
    type Target = PyString;
    type Output = Bound<'py, PyString>;
    type Error = Infallible;
    /// Converts the same stable identifier directly into a Python string.
    fn into_pyobject(self, py: Python<'py>) -> Result<Self::Output, Self::Error> {
        self.as_str().into_pyobject(py)
    }
}

/// Availability of the existing native frequency-analysis result.
#[derive(Clone, Copy)]
pub(super) enum FrequencyAvailability {
    Available,
    Unavailable,
}
impl FrequencyAvailability {
    fn as_str(self) -> &'static str {
        match self {
            Self::Available => "available",
            Self::Unavailable => "unavailable",
        }
    }
}
impl Serialize for FrequencyAvailability {
    /// Preserves available/unavailable strings in metadata JSON.
    fn serialize<S: Serializer>(&self, serializer: S) -> Result<S::Ok, S::Error> {
        serializer.serialize_str(self.as_str())
    }
}
impl<'py> IntoPyObject<'py> for &FrequencyAvailability {
    type Target = PyString;
    type Output = Bound<'py, PyString>;
    type Error = Infallible;
    /// Returns the same availability identifier without a JSON parsing round trip.
    fn into_pyobject(self, py: Python<'py>) -> Result<Self::Output, Self::Error> {
        self.as_str().into_pyobject(py)
    }
}

/// Boundary name for the core QFormat value; it does not implement fixed-point math.
#[derive(Clone, Copy)]
pub(super) struct CoefficientEncoding(pub QFormat);
impl CoefficientEncoding {
    fn as_str(self) -> &'static str {
        match self.0 {
            QFormat::S2_13 => "s2.13",
            QFormat::S1_14 => "s1.14",
        }
    }
}
impl Serialize for CoefficientEncoding {
    /// Preserves the established lowercase Q-format spelling.
    fn serialize<S: Serializer>(&self, serializer: S) -> Result<S::Ok, S::Error> {
        serializer.serialize_str(self.as_str())
    }
}
impl<'py> IntoPyObject<'py> for &CoefficientEncoding {
    type Target = PyString;
    type Output = Bound<'py, PyString>;
    type Error = Infallible;
    /// Exposes the format label directly, retaining all scale ownership in core.
    fn into_pyobject(self, py: Python<'py>) -> Result<Self::Output, Self::Error> {
        self.as_str().into_pyobject(py)
    }
}

/// Formats original MAC octets for display only, without changing their identity.
/// # Arguments
/// * `address` - Original six-octet identity, unchanged by presentation.
/// # Returns
/// Lowercase colon-separated MAC text, matching canonical core output.
pub(super) fn mac_text(address: MacAddress) -> MacAddressText {
    address
        .iter()
        .map(|octet| format!("{octet:02x}"))
        .collect::<Vec<_>>()
        .join(":")
}
/// Keeps byte-array metadata represented as lists, matching its established JSON shape.
/// # Arguments
/// * `octets`, `py` - Original fixed-width octets; OCTET_COUNT retains their native width. Interpreter owns the output.
/// # Returns
/// A new Python list retaining octet order and integer values.
/// # Errors
/// Propagates Python list allocation failures.
pub(super) fn byte_array_into_python<'py, const OCTET_COUNT: usize>(
    octets: Cow<'_, [u8; OCTET_COUNT]>,
    py: Python<'py>,
) -> PyResult<Bound<'py, PyAny>> {
    Ok(PyList::new(py, octets.iter().copied())?.into_any())
}
/// Keeps the original padded CCAP identifier octets as a Python list, not inferred text.
/// # Arguments
/// * `octets`, `py` - Original padded CCAP identifier octets. Interpreter owns the output.
/// # Returns
/// A new Python list retaining padding and byte order.
/// # Errors
/// Propagates Python list allocation failures.
pub(super) fn byte_vec_into_python<'py>(
    octets: Cow<'_, Vec<u8>>,
    py: Python<'py>,
) -> PyResult<Bound<'py, PyAny>> {
    Ok(PyList::new(py, octets.iter().copied())?.into_any())
}
/// Uses a core enum's own serializer for its small scalar wire name at the FFI boundary.
/// # Arguments
/// * `choice` - Existing core MER status with its authoritative Serde spelling.
/// # Returns
/// The original serialized status string, without an independently maintained table.
/// # Errors
/// ValueError if the core status stops serializing as a string.
pub(super) fn mer_status_wire_name(choice: &MerStatus) -> PyResult<String> {
    serde_json::from_value(
        serde_json::to_value(choice)
            .map_err(|error| pyo3::exceptions::PyValueError::new_err(error.to_string()))?,
    )
    .map_err(|error| pyo3::exceptions::PyValueError::new_err(error.to_string()))
}
