/*
 * Copyright 2026 RAVEN contributors
 * SPDX-License-Identifier: Apache-2.0
 */
//! Safe owned Python boundary for the authoritative two-tier Rust dispatch.
use crate::{failure, projection::Projection};
use pnm::{
    diagnostic::{ErrorCode, ParseError},
    pnm::{
        analysis::upstream::rxmer::statistics,
        parser::{
            parse_limits::ParseLimits,
            pnm_file::{DecodedPnm, PnmFile},
            pnm_file_type::{identify, PnmDecoderKind, FILE_TYPES},
            pnm_header::PnmHeader,
        },
    },
};
use pyo3::{
    exceptions::{PyIndexError, PyOSError, PyTypeError, PyValueError},
    prelude::*,
    types::{PyBytes, PyDict, PyModule},
};
use serde::Serialize;
use std::{fs::File, io::Read, path::PathBuf, sync::Arc};

const MAX_INPUT_BYTES: usize = 64 * 1024 * 1024;
const MAX_SAMPLE_BUDGET: usize = 1_048_576;
const MAX_JSON_BYTES: usize = 32 * 1024 * 1024;
const MAX_PAGE_RECORDS: usize = 1024;
const MAX_PAGE_BYTES: usize = 1024 * 1024;
/// Fixed first-tier diagnostic contract, retaining the core error identity.
#[derive(Serialize)]
struct HeaderDiagnostic {
    code: String,
    field: &'static str,
    offset: usize,
    message: String,
}
/// Application allocation ceilings; these are not DOCSIS protocol limits.
#[derive(Serialize)]
struct CatalogLimits {
    legacy_cmts_max_input_bytes: usize,
    max_input_bytes: usize,
    max_samples: usize,
    sample_ceiling: usize,
    max_json_bytes: usize,
    max_page_records: usize,
    page_bytes: usize,
}
/// One format's discovery fields, projected only from the core registry.
#[derive(Serialize)]
struct FormatDescriptor {
    file_type: &'static str,
    signature: pnm::pnm::data_type::PnmFileType,
    decoder_supported: bool,
    major: Option<u8>,
    minor: Option<u8>,
}
/// Small fixed-schema discovery document; never a second decoder registry.
#[derive(Serialize)]
struct Catalog {
    limits: CatalogLimits,
    formats: Vec<FormatDescriptor>,
}
#[derive(Clone, Copy)]
struct Limits {
    input_bytes: usize,
    samples: usize,
    json_bytes: usize,
}
impl Limits {
    fn new(input_bytes: usize, samples: usize, json_bytes: usize) -> PyResult<Self> {
        if input_bytes > MAX_INPUT_BYTES
            || samples > MAX_SAMPLE_BUDGET
            || json_bytes == 0
            || json_bytes > MAX_JSON_BYTES
        {
            return Err(PyValueError::new_err(
                "Decode limits exceed the documented binding safety ceilings",
            ));
        }
        Ok(Self {
            input_bytes,
            samples,
            json_bytes,
        })
    }
    fn check_input(&self, py: Python<'_>, length: usize) -> PyResult<()> {
        if length > self.input_bytes {
            return Err(failure(
                py,
                ParseError {
                    code: ErrorCode::LimitExceeded,
                    offset: 0,
                    field: "input_bytes",
                },
            ));
        }
        Ok(())
    }
}
#[pyclass(frozen)]
pub(super) struct NativePnmFile {
    bytes: Arc<[u8]>,
    limits: Limits,
}
#[pymethods]
impl NativePnmFile {
    /// Owns one immutable copy of complete input; does not infer type from a filename.
    /// # Arguments
    /// * `py`, `bytes` - Interpreter and original binary capture.
    /// * `max_input_bytes`, `max_samples`, `max_json_bytes` - Explicit application budgets.
    /// # Returns
    /// Inspectable file, including unknown/unsupported headers.
    /// # Errors
    /// ValueError for invalid budgets; structured LimitExceeded for oversized input.
    #[staticmethod]
    fn from_bytes(
        py: Python<'_>,
        bytes: &Bound<'_, PyBytes>,
        max_input_bytes: usize,
        max_samples: usize,
        max_json_bytes: usize,
    ) -> PyResult<Self> {
        let limits = Limits::new(max_input_bytes, max_samples, max_json_bytes)?;
        limits.check_input(py, bytes.as_bytes().len())?;
        Ok(Self {
            bytes: Arc::from(bytes.as_bytes()),
            limits,
        })
    }
    /// Reads one bounded regular file into an immutable original-byte allocation.
    /// # Arguments
    /// * `py`, `path` - Interpreter and explicitly selected capture file.
    /// * `max_input_bytes`, `max_samples`, `max_json_bytes` - Caller budgets.
    /// # Returns
    /// Owned inspectable capture, with original bytes retained unchanged.
    /// # Errors
    /// OSError for I/O/nonregular files; ValueError for policy; LimitExceeded for size.
    #[staticmethod]
    fn from_file(
        py: Python<'_>,
        path: PathBuf,
        max_input_bytes: usize,
        max_samples: usize,
        max_json_bytes: usize,
    ) -> PyResult<Self> {
        let limits = Limits::new(max_input_bytes, max_samples, max_json_bytes)?;
        let file = File::open(path).map_err(|error| PyOSError::new_err(error.to_string()))?;
        if !file
            .metadata()
            .map_err(|error| PyOSError::new_err(error.to_string()))?
            .is_file()
        {
            return Err(PyOSError::new_err("Select a regular capture file"));
        }
        let mut bytes = Vec::new();
        file.take(max_input_bytes as u64 + 1)
            .read_to_end(&mut bytes)
            .map_err(|error| PyOSError::new_err(error.to_string()))?;
        limits.check_input(py, bytes.len())?;
        Ok(Self {
            bytes: Arc::from(bytes),
            limits,
        })
    }
    /// Returns the exact registry tag, even when its header layout is unsupported.
    /// # Returns
    /// A central FILE_TYPES tag or None for unknown/short signatures.
    fn file_type(&self) -> Option<&'static str> {
        self.bytes
            .get(..4)
            .and_then(|bytes| bytes.try_into().ok())
            .and_then(identify)
            .map(|descriptor| descriptor.tag)
    }
    /// Serializes only the authoritative common header, without payload allocation.
    /// # Arguments
    /// * `py` - Interpreter for structured parser diagnostics.
    /// # Returns
    /// Canonical common-header fields; absent capture time remains null.
    /// # Errors
    /// Original Rust header failure or ValueError on bounded serialization failure.
    fn header_json(&self, py: Python<'_>) -> PyResult<String> {
        header_json(py, &self.bytes)
    }
    /// Exposes a first-tier diagnostic without discarding an inspectable input.
    /// # Returns
    /// Diagnostic JSON with stable code/field/offset/message, or None.
    fn diagnostic_json(&self) -> PyResult<Option<String>> {
        PnmHeader::from_bytes(&self.bytes)
            .err()
            .map(|error| {
                serde_json::to_string(&HeaderDiagnostic {
                    code: format!("{:?}", error.code),
                    field: error.field,
                    offset: error.offset,
                    message: error.to_string(),
                })
                .map_err(serialization_error)
            })
            .transpose()
    }
    /// Builds bounded immutable typed projections from the sole core dispatch.
    /// # Arguments
    /// * `py` - Interpreter for translating original core diagnostics.
    /// # Returns
    /// Decoded measurement sharing this file's original-byte allocation.
    /// # Errors
    /// Structured header, unsupported-decoder, payload and limit errors.
    fn decode(&self, py: Python<'_>) -> PyResult<NativeMeasurement> {
        let projection = py
            .detach(|| {
                let file = PnmFile::from_bytes(&self.bytes);
                let capture = file.decode(ParseLimits {
                    max_samples: self.limits.samples,
                })?;
                Projection::from_capture(&capture)
            })
            .map_err(|error| failure(py, error))?;
        Ok(NativeMeasurement {
            bytes: Arc::clone(&self.bytes),
            limits: self.limits,
            projection,
        })
    }
    /// Copies exact original bytes into a Python-owned immutable object.
    /// # Arguments
    /// * `py` - Active interpreter.
    /// # Returns
    /// Explicit O(input bytes) copy, independent of this container's lifetime.
    fn original_bytes<'py>(&self, py: Python<'py>) -> Bound<'py, PyBytes> {
        PyBytes::new(py, &self.bytes)
    }
}
#[pyclass(frozen)]
pub(super) struct NativeMeasurement {
    bytes: Arc<[u8]>,
    limits: Limits,
    projection: Projection,
}
#[pymethods]
impl NativeMeasurement {
    /// Experimental SID on the original Rust snapshot. No Python numerical path.
    /// # Arguments
    /// * `py` - Active interpreter. Release the GIL while the Rust detector runs.
    /// * `span_hz`, `min_change_db`, `expected_slope` - Typed analysis configuration.
    /// * `mask` - Optional byte per original bin, validated against the Rust domain.
    /// * `reference` - Caller-confirmed compatible decoded spectrum.
    /// * `context_json` - Optional engineering context selects schema 2.
    /// # Returns
    /// The exact UTF-8 Rust report, independent of the codec JSON.
    /// # Errors
    /// Rejects bad masks, incompatible inputs, invalid settings and oversized reports.
    #[allow(clippy::too_many_arguments)]
    #[pyo3(signature = (span_hz, min_change_db, expected_slope, mask=None, reference=None, context_json=None))]
    fn sid_json(
        &self,
        py: Python<'_>,
        span_hz: u32,
        min_change_db: f64,
        expected_slope: f64,
        mask: Option<&Bound<'_, PyBytes>>,
        reference: Option<&NativeMeasurement>,
        context_json: Option<&str>,
    ) -> PyResult<String> {
        use pnm::pnm::{
            analysis::downstream::{
                impairments::{analyze, evidence, Config},
                sid::BinUse,
            },
            parser::cm_spectrum_analysis::CmSpectrumAnalysis,
        };
        let limits = ParseLimits::default();
        let selection = mask
            .map(|data| {
                if data.as_bytes().len() > limits.max_samples {
                    return Err(PyValueError::new_err("MaskLength"));
                }
                data.as_bytes()
                    .iter()
                    .map(|value| match value {
                        0 => Ok(BinUse::Unknown),
                        1 => Ok(BinUse::Downstream),
                        2 => Ok(BinUse::Unavailable),
                        3 => Ok(BinUse::Excluded),
                        _ => Err(PyValueError::new_err("InvalidBinUse")),
                    })
                    .collect::<PyResult<Vec<_>>>()
            })
            .transpose()?;
        let source = CmSpectrumAnalysis::parse(&self.bytes, limits).map_err(|e| failure(py, e))?;
        let paired = reference
            .map(|r| CmSpectrumAnalysis::parse(&r.bytes, limits))
            .transpose()
            .map_err(|e| failure(py, e))?;
        let config = Config {
            span_hz,
            min_change_db,
            expected_slope_db_per_mhz: expected_slope,
        };
        let json = py.detach(|| {
            if let Some(text) = context_json {
                let context =
                    serde_json::from_str(text).map_err(|e| PyValueError::new_err(e.to_string()))?;
                return evidence::analyze(
                    &source,
                    selection.as_deref(),
                    paired.as_ref(),
                    config,
                    context,
                    &std::sync::atomic::AtomicBool::new(false),
                )
                .map_err(|e| PyValueError::new_err(format!("{e:?}")))?
                .to_json()
                .map_err(|e| PyValueError::new_err(e.to_string()));
            }
            let report = analyze(&source, selection.as_deref(), paired.as_ref(), config)
                .map_err(|e| PyValueError::new_err(format!("{e:?}")))?;
            report
                .to_json()
                .map_err(|e| PyValueError::new_err(e.to_string()))
        })?;
        if json.len() > self.limits.json_bytes {
            return Err(PyValueError::new_err("SID report exceeds JSON budget"));
        }
        Ok(json)
    }

    /// Identifies the Python presentation family selected by actual Rust dispatch.
    /// # Returns
    /// Stable application string; does not parse a binary signature in Python.
    fn family(&self) -> &str {
        self.projection.metadata.family().as_str()
    }
    /// Validates an explicitly requested Python measurement family.
    /// # Arguments
    /// * `py`, `family` - Interpreter and expected stable presentation identifier.
    /// # Returns
    /// Success only for the actual Rust-dispatched family.
    /// # Errors
    /// Structured UnsupportedType at the original file-type field.
    fn require_family(&self, py: Python<'_>, family: &str) -> PyResult<()> {
        if self.projection.metadata.family().as_str() != family {
            return Err(failure(
                py,
                ParseError {
                    code: ErrorCode::UnsupportedType,
                    offset: 0,
                    field: "file_type",
                },
            ));
        }
        Ok(())
    }
    /// Returns common-header JSON without serializing measurement arrays.
    /// # Arguments
    /// * `py` - Interpreter for original header diagnostics.
    /// # Returns
    /// Canonical common-header metadata.
    /// # Errors
    /// Original header or serialization error.
    fn header_json(&self, py: Python<'_>) -> PyResult<String> {
        header_json(py, &self.bytes)
    }
    /// Serializes bounded metadata only, never the complete record array.
    /// # Returns
    /// Native projection metadata with units documented by the Python domain model.
    /// # Errors
    /// ValueError when metadata exceeds the 1 MiB presentation budget.
    fn metadata_json(&self) -> PyResult<String> {
        pnm::common::json::to_json(&self.projection.metadata, MAX_PAGE_BYTES)
            .map_err(serialization_error)
    }
    /// Converts typed metadata directly into a copied Python dictionary.
    /// # Arguments
    /// * `py` - Active interpreter; no JSON parsing is required by the consumer.
    /// # Returns
    /// The same fields/values as metadata_json under the same output budget.
    /// # Errors
    /// Preserves the 1 MiB metadata budget and Python allocation/conversion errors.
    fn metadata<'py>(&self, py: Python<'py>) -> PyResult<Bound<'py, PyDict>> {
        // Reuse the existing bounded serializer for admission; do not add a second size policy.
        self.metadata_json()?;
        self.projection.metadata.to_python(py)
    }
    /// Returns the native record count without materializing Python samples.
    /// # Returns
    /// Number of family-specific projected records.
    fn record_count(&self) -> usize {
        self.projection.records.len()
    }
    /// Returns one checked native record page with explicit count/output bounds.
    /// # Arguments
    /// * `start`, `count` - Zero-based offset and at most 1024 records.
    /// # Returns
    /// At most count immutable-record representations, bounded to 1 MiB JSON.
    /// # Errors
    /// IndexError for offset beyond end; ValueError for page/serialization limits.
    fn records_json(&self, start: usize, count: usize) -> PyResult<String> {
        if start > self.projection.records.len() {
            return Err(PyIndexError::new_err(
                "Record offset exceeds measurement length",
            ));
        }
        if count > MAX_PAGE_RECORDS {
            return Err(PyValueError::new_err("Record page exceeds 1024 records"));
        }
        let stop = start
            .saturating_add(count)
            .min(self.projection.records.len());
        self.projection
            .records
            .page(start, stop, MAX_PAGE_BYTES)
            .map_err(serialization_error)
    }
    /// Uses the unchanged core serializer only when canonical export is requested.
    /// # Arguments
    /// * `py` - Active interpreter for any revalidated source diagnostic.
    /// # Returns
    /// Exact canonical measurement JSON shared with the Rust CLI.
    /// # Errors
    /// Structured core error or serialization ValueError, including output budget.
    fn to_json(&self, py: Python<'_>) -> PyResult<String> {
        let capture = self.capture(py)?;
        py.detach(|| capture.to_json(self.limits.json_bytes))
            .map_err(serialization_error)
    }
    /// Copies original encoded values for RxMER, I/Q and spectrum families.
    /// # Arguments
    /// * `py` - Active interpreter.
    /// # Returns
    /// Unmodified raw sample bytes; no scaling, conversion or output encoder.
    /// # Errors
    /// TypeError for families without this scalar-byte view; original parser errors.
    fn raw_values<'py>(&self, py: Python<'py>) -> PyResult<Bound<'py, PyBytes>> {
        let capture = self.capture(py)?;
        let bytes = match &capture {
            DecodedPnm::RxMer(capture) => capture.raw_values(),
            DecodedPnm::CmtsUpstreamRxMer(capture) => capture.raw_values(),
            DecodedPnm::ChannelEstimate(capture) => capture.raw_iq(),
            DecodedPnm::ConstellationDisplay(capture) => capture.raw_iq(),
            DecodedPnm::UpstreamPreEqualization(capture) => capture.raw_iq(),
            DecodedPnm::SpectrumAnalysis(capture) => capture.raw_values(),
            _ => {
                return Err(PyTypeError::new_err(
                    "This measurement has no raw sample-byte view",
                ))
            }
        };
        Ok(PyBytes::new(py, bytes))
    }
    /// Preserves the existing CMTS descriptive-statistics contract from core Rust.
    /// # Arguments
    /// * `py` - Interpreter.
    /// # Returns
    /// Counts and nullable dB statistics; no Python calculation.
    /// # Errors
    /// TypeError for another family; original parse/serialization errors.
    fn statistics_json(&self, py: Python<'_>) -> PyResult<String> {
        match self.capture(py)? {
            DecodedPnm::CmtsUpstreamRxMer(capture) => {
                pnm::common::json::to_json(&statistics(&capture), 4096).map_err(serialization_error)
            }
            _ => Err(PyTypeError::new_err(
                "CMTS RxMER statistics require CMTS RxMER input",
            )),
        }
    }
    /// Copies the unmodified complete original input into Python ownership.
    /// # Arguments
    /// * `py` - Interpreter.
    /// # Returns
    /// Explicit O(input bytes) independent immutable copy.
    fn original_bytes<'py>(&self, py: Python<'py>) -> Bound<'py, PyBytes> {
        PyBytes::new(py, &self.bytes)
    }
}
impl NativeMeasurement {
    fn capture(&self, py: Python<'_>) -> PyResult<DecodedPnm<'_>> {
        py.detach(|| {
            PnmFile::from_bytes(&self.bytes).decode(ParseLimits {
                max_samples: self.limits.samples,
            })
        })
        .map_err(|error| failure(py, error))
    }
}
fn serialization_error(error: serde_json::Error) -> PyErr {
    PyValueError::new_err(error.to_string())
}
fn header_json(py: Python<'_>, bytes: &[u8]) -> PyResult<String> {
    PnmHeader::from_bytes(bytes)
        .map_err(|error| failure(py, error))?
        .to_json(false, 4096)
        .map_err(serialization_error)
}
/// Describes the one existing registry and binding safety budgets for Python discovery.
/// # Returns
/// JSON metadata only, with no I/O or interpreter initialization side effects.
/// # Errors
/// Propagates registration failures through register().
#[pyfunction]
fn catalog_json() -> PyResult<String> {
    let catalog = Catalog {
        limits: CatalogLimits {
            legacy_cmts_max_input_bytes: super::MAX_FILE_BYTES,
            max_input_bytes: MAX_INPUT_BYTES,
            max_samples: ParseLimits::default().max_samples,
            sample_ceiling: MAX_SAMPLE_BUDGET,
            max_json_bytes: MAX_JSON_BYTES,
            max_page_records: MAX_PAGE_RECORDS,
            page_bytes: MAX_PAGE_BYTES,
        },
        formats: FILE_TYPES
            .iter()
            .map(|descriptor| FormatDescriptor {
                file_type: descriptor.tag,
                signature: descriptor.signature,
                decoder_supported: descriptor.decoder != PnmDecoderKind::Unsupported,
                major: descriptor.header_version.map(|version| version.major),
                minor: descriptor.header_version.map(|version| version.minor),
            })
            .collect(),
    };
    serde_json::to_string(&catalog).map_err(serialization_error)
}
/// Registers the generic file/measurement classes in the existing native module.
/// # Arguments
/// * `module` - Module whose interpreter owns the new class registrations.
/// # Returns
/// Registration success, without files, network or runtime services.
/// # Errors
/// Propagates Python registration failures.
pub(super) fn register(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_class::<NativePnmFile>()?;
    module.add_class::<NativeMeasurement>()?;
    module.add_function(wrap_pyfunction!(catalog_json, module)?)?;
    Ok(())
}
