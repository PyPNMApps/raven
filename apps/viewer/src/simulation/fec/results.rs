/*
 * Copyright 2026 RAVEN contributors
 * SPDX-License-Identifier: GPL-3.0-only
 */
//! Compact presentation projections of public MERLIN reports; no decoder math.
use super::engine;
use crate::Diagnostic;
use pnm::pnm::data_type::ProfileId;
use serde::{Deserialize, Serialize};
use serde_json::Value;

/// Completed payload/control statistics copied from the authoritative engine summary.
#[derive(Serialize)]
struct DecoderStatistics {
    scope: &'static str,
    mean_iterations: Option<f64>,
    iteration_sum: u64,
    histogram: Vec<u64>,
    failures: u64,
    ncp_iterations: u64,
    plc_iterations: u64,
    bch_failures: u64,
}

/// One profile's independently scoped outcome, retaining missing science as None.
#[derive(Serialize)]
pub(super) struct ProfileRunResult {
    status: engine::RunStatus,
    profile_id: ProfileId,
    fec: Option<engine::FecReport>,
    profile: Option<engine::ProfilePerformance>,
    ldpc: Option<DecoderStatistics>,
    error: Option<Value>,
    run_error: Option<RunDiagnostic>,
}

/// Application-owned diagnostic projection, copied from a recorded engine failure.
#[derive(Serialize)]
struct RunDiagnostic {
    code: &'static str,
    message: String,
}

/// Minimal read of the documented versioned snapshot for the still-private cause.
#[derive(Deserialize)]
struct FailureSnapshot {
    schema_version: u16,
    report: FailureRecord,
}

#[derive(Deserialize)]
struct FailureRecord {
    construction_error: Option<Value>,
}

impl ProfileRunResult {
    /// Copies one public result without serializing captures or recalculating metrics.
    ///
    /// # Arguments
    /// * `entry` - MERLIN's immutable requested experiment and optional executed report.
    ///
    /// # Returns
    /// Owned bounded scalars and histogram; FEC/BER and decoder scopes stay separate.
    /// NotStarted retains absent metrics, and a real zero-iteration result stays zero.
    ///
    /// # Errors
    /// Propagates an unsupported/malformed versioned construction-failure export.
    pub(super) fn from_entry(entry: &engine::ExperimentEntry) -> Result<Self, Diagnostic> {
        let mut result = Self {
            status: entry.status(),
            profile_id: entry.profile_id().value(),
            fec: None,
            profile: None,
            ldpc: None,
            error: None,
            run_error: None,
        };
        let Some(report) = entry.report() else {
            return Ok(result);
        };
        result.fec = report.fec().cloned();
        result.profile = report.profile().cloned();
        if let Some(job) = report.diagnostics() {
            let summary = &job.summary;
            result.ldpc = Some(DecoderStatistics {
                scope: "All completed",
                mean_iterations: summary.payload_mean_ldpc_iterations,
                iteration_sum: summary.payload_ldpc_iteration_sum,
                histogram: summary.payload_ldpc_iterations.clone(),
                failures: summary.payload_ldpc_failures,
                ncp_iterations: summary.ncp_ldpc_iterations,
                plc_iterations: summary.plc_ldpc_iterations,
                bch_failures: summary.payload_bch_failures,
            });
            result.run_error = job.error.as_ref().map(|error| RunDiagnostic {
                code: error.code,
                message: error.message.clone(),
            });
        } else {
            // v0.6.0 exposes this cause only through its public snapshot. Keep
            // that narrow compatibility path explicit; ordinary runs never use it.
            let text = report
                .to_json()
                .map_err(|error| Diagnostic::new("EngineReport", error))?;
            result.error = construction_failure(&text)?;
        }
        Ok(result)
    }
}

fn construction_failure(text: &str) -> Result<Option<Value>, Diagnostic> {
    let snapshot: FailureSnapshot =
        serde_json::from_str(text).map_err(|error| Diagnostic::new("EngineReport", error))?;
    if snapshot.schema_version != 1 {
        return Err(Diagnostic::new(
            "EngineReportVersion",
            "Unsupported MERLIN failure-report schema.",
        ));
    }
    Ok(snapshot.report.construction_error)
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::json;

    #[test]
    fn recorded_construction_cause_preserves_category_and_original_engine_code() {
        let cause = json!({"code":"Engine","message":"construction failed",
            "engine":{"code":"FixtureFailure","message":"original cause"}});
        let snapshot = json!({"schema_version":1,"report":{"construction_error":cause}});
        assert_eq!(
            construction_failure(&snapshot.to_string()).unwrap(),
            Some(cause)
        );
        assert!(construction_failure(r#"{"schema_version":2,"report":{}}"#).is_err());
        assert!(construction_failure("{}").is_err());
    }
}
