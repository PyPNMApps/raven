/*
 * Copyright 2026 PNM Viewer contributors
 * SPDX-License-Identifier: Apache-2.0
 */
//! Optional Python codec boundary; construction, validation and encoding remain Rust-owned.
use crate::failure;
use pnm::pnm::codec::{CodecDocument, CodecLimits};
use pyo3::{prelude::*, types::PyBytes};

#[pyclass(frozen)]
pub(super) struct NativeCodec {
    document: CodecDocument,
    limits: CodecLimits,
}
#[pymethods]
impl NativeCodec {
    /// Owns exact reconstruction fields through the sole existing core decoder.
    /// # Arguments
    /// * `py`, `bytes` - Active interpreter and complete input bytes.
    /// * `max_input_bytes`, `max_samples`, `max_json_bytes` - Existing explicit application budgets.
    /// # Returns
    /// Immutable owned codec document, without a second saved original binary.
    /// # Errors
    /// Preserves structured parser diagnostics and resource-limit failures.
    #[staticmethod]
    fn from_bytes(
        py: Python<'_>,
        bytes: &Bound<'_, PyBytes>,
        max_input_bytes: usize,
        max_samples: usize,
        max_json_bytes: usize,
    ) -> PyResult<Self> {
        let limits = CodecLimits {
            max_binary_bytes: max_input_bytes,
            max_samples,
            max_text_bytes: max_json_bytes,
        };
        let input = bytes.as_bytes();
        let document = py
            .detach(|| CodecDocument::from_bytes(input, limits))
            .map_err(|error| failure(py, error))?;
        Ok(Self { document, limits })
    }
    /// Validates the separate strict codec JSON through Rust, including binary reconstruction.
    /// # Arguments
    /// * `py`, `text` - Interpreter and complete lossless JSON string.
    /// * `max_input_bytes`, `max_samples`, `max_json_bytes` - Binary/text/sample budgets.
    /// # Returns
    /// Immutable validated reconstruction fields; no Python wire conversion occurs.
    /// # Errors
    /// Structured invalid JSON, type, version, field, count and budget diagnostics.
    #[staticmethod]
    fn from_json(
        py: Python<'_>,
        text: &str,
        max_input_bytes: usize,
        max_samples: usize,
        max_json_bytes: usize,
    ) -> PyResult<Self> {
        let limits = CodecLimits {
            max_binary_bytes: max_input_bytes,
            max_samples,
            max_text_bytes: max_json_bytes,
        };
        let document = py
            .detach(|| CodecDocument::from_json(text, limits))
            .map_err(|error| failure(py, error))?;
        Ok(Self { document, limits })
    }
    /// Serializes exact lossless fields using the versioned Rust codec contract.
    /// # Arguments
    /// * `py` - Interpreter; native validation/serialization releases its lock.
    /// # Returns
    /// Bounded codec JSON, distinct from analysis JSON.
    /// # Errors
    /// Structured core validation or output-budget errors.
    fn to_json(&self, py: Python<'_>) -> PyResult<String> {
        py.detach(|| self.document.to_json(self.limits))
            .map_err(|error| failure(py, error))
    }
    /// Reconstructs bytes with the verified Rust encoder, never original-byte passthrough.
    /// # Arguments
    /// * `py` - Interpreter owning the returned independent byte allocation.
    /// # Returns
    /// New complete binary capture preserving encoded fields, padding and raw values.
    /// # Errors
    /// Structured original core and bounded-encoder failures.
    fn to_bytes<'py>(&self, py: Python<'py>) -> PyResult<Bound<'py, PyBytes>> {
        let bytes = py
            .detach(|| self.document.to_bytes(self.limits))
            .map_err(|error| failure(py, error))?;
        Ok(PyBytes::new(py, &bytes))
    }
}
