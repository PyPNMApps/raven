/*
 * Copyright 2026 PNM Viewer contributors
 * SPDX-License-Identifier: GPL-3.0-only
 */
//! Independent actual per-IUC results; native reports remain in Rust for complete export.
use super::{admission, engine, IucId, PayloadAmount, MERLIN_REVISION};
use crate::capture::{collection::write_json_new, Diagnostic};
use serde::Serialize;
use std::path::Path;

/// Small scientific/lifecycle summary; missing observation counters remain absent.
#[derive(Debug, Serialize)]
pub struct IucCaseSummary {
    pub iuc: IucId,
    pub started: bool,
    pub status: Option<engine::RunStatus>,
    pub generated_source_bits: Option<usize>,
    pub compared_source_bits: Option<usize>,
    pub unverified_source_bits: Option<usize>,
    pub bit_errors: Option<usize>,
    pub ber: Option<f64>,
    pub reference_recovered: Option<bool>,
    pub fec: Option<engine::IucFecStatistics>,
    pub error: Option<Diagnostic>,
}
#[derive(Serialize)]
pub(super) struct Case {
    summary: IucCaseSummary,
    performance: Option<engine::IucPerformanceSnapshot>,
    source_configuration_json: Option<String>,
    measurement_provenance_json: Option<String>,
    noise_generator: Option<&'static str>,
    #[serde(skip)]
    report: Option<engine::BatchReport>,
}
/// Full-carrier performance export; heavy decoder/sample histories remain native.
#[derive(Serialize)]
pub struct IucResults {
    format: &'static str,
    schema_version: u32,
    merlin_revision: &'static str,
    setup_sha256: String,
    rxmer_sha256: String,
    pre_eq_sha256: Option<String>,
    ignored_pre_eq_sha256: Option<String>,
    payload_per_iuc: Option<PayloadAmount>,
    entries: Vec<Case>,
}
/// Original input identity shared by local reports and bounded IPC summaries.
#[derive(Serialize)]
pub struct IucInputProvenance<'result> {
    pub merlin_revision: &'static str,
    pub setup_sha256: &'result str,
    pub rxmer_sha256: &'result str,
    pub pre_eq_sha256: Option<&'result str>,
    pub ignored_pre_eq_sha256: Option<&'result str>,
}
#[derive(Serialize)]
struct Summary<'result> {
    format: &'static str,
    schema_version: u32,
    #[serde(flatten)]
    provenance: IucInputProvenance<'result>,
    payload_per_iuc: Option<PayloadAmount>,
    entries: Vec<&'result IucCaseSummary>,
}
impl Case {
    /// Retains a requested case without inventing execution or numeric outcomes.
    /// # Arguments
    /// * `iuc` - Explicitly selected advertised ID.
    /// # Returns
    /// Unstarted case with absent counters and no native report.
    pub(super) fn not_started(iuc: IucId) -> Self {
        Self {
            summary: IucCaseSummary {
                iuc,
                started: false,
                status: None,
                generated_source_bits: None,
                compared_source_bits: None,
                unverified_source_bits: None,
                bit_errors: None,
                ber: None,
                reference_recovered: None,
                fec: None,
                error: None,
            },
            performance: None,
            source_configuration_json: None,
            measurement_provenance_json: None,
            noise_generator: None,
            report: None,
        }
    }
    /// Projects actual native outcomes without pooling receiver scopes.
    /// # Arguments
    /// * `iuc` - The case actually prepared for this run.
    /// * `result` - Owned engine report or pre-execution API failure.
    /// # Returns
    /// Full-carrier performance and small counters; heavy histories stay native.
    pub(super) fn from_run(iuc: IucId, result: engine::ApiResult<engine::BatchReport>) -> Self {
        let mut entry = Self::not_started(iuc);
        match result {
            Ok(report) => {
                let fec = if report.has_iuc_performance() {
                    match report.iuc_performance(0, 0) {
                        Ok(performance) => {
                            let fec = performance.fec.clone();
                            entry.performance = Some(performance);
                            Some(fec)
                        }
                        Err(error) => {
                            entry.summary.error = Some(admission(error.into()));
                            None
                        }
                    }
                } else {
                    None
                };
                entry.summary.started = true;
                entry.summary.status = Some(report.status);
                entry.summary.generated_source_bits = Some(report.generated_source_bits);
                entry.summary.compared_source_bits = Some(report.compared_source_bits);
                entry.summary.unverified_source_bits = Some(report.unverified_source_bits);
                entry.summary.bit_errors = Some(report.bit_errors);
                entry.summary.ber = report.ber;
                entry.summary.reference_recovered = Some(report.reference_recovered);
                entry.summary.fec = fec;
                if let Some(failure) = &report.failure {
                    tracing::error!(iuc, code=failure.category, field=?failure.field, "IUC execution failed");
                    entry.summary.error = Some(Diagnostic {
                        code: failure.category.into(),
                        message: failure.diagnostic.clone(),
                        field: failure.field.map(str::to_owned),
                        offset: None,
                    });
                }
                entry.noise_generator = Some(report.noise_generator);
                entry.source_configuration_json = report.source_configuration_json.clone();
                entry.measurement_provenance_json = report.measurement_provenance_json.clone();
                entry.report = Some(report);
            }
            Err(error) => {
                let diagnostic = admission(error);
                entry.summary.error = Some(diagnostic);
            }
        }
        entry
    }
}

impl IucResults {
    /// Collects separately executed cases with immutable source identity.
    /// # Arguments
    /// * `setup_sha256`, `rxmer_sha256`, `pre_eq_sha256` - Original input hashes.
    /// * `ignored_pre_eq_sha256` - Supplied but explicitly bypassed bank, if any.
    /// * `entries` - Ordered independent cases, including unstarted selections.
    /// # Returns
    /// Native result owner with no serialization or file side effects.
    pub(super) fn new(
        setup_sha256: String,
        rxmer_sha256: String,
        pre_eq_sha256: Option<String>,
        ignored_pre_eq_sha256: Option<String>,
        payload_per_iuc: Option<PayloadAmount>,
        entries: Vec<Case>,
    ) -> Self {
        Self {
            format: "raven.upstream.iuc-results",
            schema_version: 1,
            merlin_revision: MERLIN_REVISION,
            setup_sha256,
            rxmer_sha256,
            pre_eq_sha256,
            ignored_pre_eq_sha256,
            payload_per_iuc,
            entries,
        }
    }
    /// Borrows original-source hashes without copying raw observations or reports.
    /// # Returns
    /// The pinned engine revision and separate used/ignored input identities.
    pub fn provenance(&self) -> IucInputProvenance<'_> {
        IucInputProvenance {
            merlin_revision: self.merlin_revision,
            setup_sha256: &self.setup_sha256,
            rxmer_sha256: &self.rxmer_sha256,
            pre_eq_sha256: self.pre_eq_sha256.as_deref(),
            ignored_pre_eq_sha256: self.ignored_pre_eq_sha256.as_deref(),
        }
    }
    /// Borrows the independent actual case summaries, with no retained sample copy.
    /// # Returns
    /// One summary per explicitly requested IUC, including unstarted cancelled cases.
    pub fn entries(&self) -> impl Iterator<Item = &IucCaseSummary> {
        self.entries.iter().map(|entry| &entry.summary)
    }
    /// Serializes bounded scalar-only IPC; raw reports and source bytes stay native.
    /// # Returns
    /// Versioned per-IUC results and original-source hashes without pooling counters.
    /// # Errors
    /// Propagates native JSON serialization failures.
    pub fn summary(&self) -> Result<serde_json::Value, Diagnostic> {
        serde_json::to_value(Summary {
            format: self.format,
            schema_version: self.schema_version,
            provenance: self.provenance(),
            payload_per_iuc: self.payload_per_iuc,
            entries: self.entries().collect(),
        })
        .map_err(|error| Diagnostic::new("IucJson", error))
    }
    /// Writes full-carrier native performance with existing bounded no-clobber persistence.
    /// # Arguments
    /// * `path` - New user-selected file; never an input path to overwrite.
    /// # Returns
    /// Every IUC carrier, native FEC/BER scopes, configuration and original source provenance.
    /// Internal per-word LLR and waveform histories remain in Rust and are not exported here.
    /// # Errors
    /// Propagates existing output-size, file creation, serialization and sync failures.
    pub fn write_json_new(&self, path: &Path) -> Result<(), Diagnostic> {
        write_json_new(self, path)
    }
}
