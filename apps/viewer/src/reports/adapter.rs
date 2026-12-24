/*
 * Copyright 2026 RAVEN contributors
 * SPDX-License-Identifier: GPL-3.0-only
 */
//! Existing Rust-owned analysis snapshots and accepted narrative reports into native reports.
use super::markdown::literal as escape;
use super::{
    context::{Chart, Classification, Context, EvidenceValue, Table},
    failure,
    schema::{Block, ChartType, Report, Source},
    validate, ReportResult,
};
use crate::measurements::spectrum_analysis::SidAnalysis;
use crate::{ai::evidence::Evidence, Capture};
use serde_json::{json, Value};

fn definition(title: &str, context: &Context, blocks: Vec<Block>) -> Report {
    Report {
        schema_version: "1.0".into(),
        report_id: "local-engineering-report".into(),
        title: title.into(),
        source: Source {
            context_id: context.id.clone(),
            generation: context.generation,
        },
        blocks,
    }
}
fn markdown(id: &str, content: &str) -> Block {
    Block::Markdown {
        id: id.into(),
        content: content.into(),
    }
}
fn scalars(value: &Value, prefix: &str, rows: &mut Vec<Vec<Option<String>>>) {
    if rows.len() >= 64 {
        return;
    }
    match value {
        Value::Object(fields) => {
            for (key, value) in fields {
                if ["points", "iq", "samples", "mac_address", "filename", "path"]
                    .contains(&key.as_str())
                {
                    continue;
                }
                let label = if prefix.is_empty() {
                    key.replace('_', " ")
                } else {
                    format!("{prefix} · {}", key.replace('_', " "))
                };
                scalars(value, &label, rows);
            }
        }
        Value::Array(values) => {
            for (index, value) in values.iter().take(16).enumerate() {
                scalars(value, &format!("{prefix} · {}", index + 1), rows);
            }
        }
        _ => rows.push(vec![
            Some(prefix.to_owned()),
            value.as_str().map(str::to_owned).or_else(|| {
                if value.is_null() {
                    None
                } else {
                    Some(value.to_string())
                }
            }),
        ]),
    }
}
/// Builds a bounded local report for any existing PNM analysis/test snapshot.
/// # Arguments
/// * `title`, `owner`, `generation` - Existing Rust backend's identity and lifecycle.
/// * `snapshot`, `classification` - Rust-owned result/settings JSON, never a provider response.
/// # Returns
/// Local summary table and exact scalar evidence; no AI call or new calculation.
/// # Errors
/// Rejects invalid table shape or context metadata. Up to 64 fields are explicitly sampled.
pub fn from_snapshot(
    title: &str,
    owner: &str,
    generation: u64,
    snapshot: &Value,
    classification: Classification,
) -> ReportResult<Value> {
    build_snapshot(
        title,
        owner,
        generation,
        snapshot,
        classification,
        None,
        None,
    )
}
fn build_snapshot(
    title: &str,
    owner: &str,
    generation: u64,
    snapshot: &Value,
    classification: Classification,
    chart: Option<Chart>,
    sid: Option<&SidAnalysis>,
) -> ReportResult<Value> {
    let mut identity = snapshot.to_string();
    if let Some(sid) = sid {
        identity.push_str(&sid.source_digest);
        identity.push_str(sid.json());
    }
    let mut context = Context::new(
        &format!(
            "{owner}-{}",
            crate::ai::protocol::digest(identity.as_bytes())
        ),
        generation,
        classification.clone(),
    );
    let mut rows = Vec::new();
    scalars(snapshot, "", &mut rows);
    context.tables.insert(
        "analysis.summary".into(),
        Table {
            columns: vec!["Field / original unit".into(), "Rust-owned value".into()],
            rows: rows.clone(),
            classification: classification.clone(),
            generation,
        },
    );
    for (index, row) in rows.iter().take(16).enumerate() {
        let id = format!("analysis.field-{index}");
        context.evidence.insert(
            id.clone(),
            EvidenceValue {
                id,
                label: row[0].clone().unwrap_or_default(),
                value: row[1].clone(),
                unit: "as labeled by source".into(),
                scope: title.into(),
                classification: classification.clone(),
                generation,
            },
        );
    }
    let mut blocks = vec![markdown("summary","## Local engineering report\nThis view presents existing Rust-owned results. No AI service was contacted and no new measurements were calculated. The table includes at most 64 scalar fields; use the existing full JSON export for complete data."),
        Block::Table{id:"results".into(),dataset_id:"analysis.summary".into(),title:title.into()}];
    if !context.evidence.is_empty() {
        blocks.push(Block::Evidence {
            id: "evidence".into(),
            evidence_ids: context.evidence.keys().cloned().collect(),
            label: "Source evidence".into(),
            action: None,
        });
    }
    if let Some(chart) = chart {
        context.charts.insert("rxmer.active".into(), chart);
        blocks.insert(
            1,
            Block::Chart {
                id: "rxmer-plot".into(),
                chart_type: ChartType::RxmerFrequency,
                dataset_id: "rxmer.active".into(),
                title: match classification {
                    Classification::Derived => "Derived RxMER",
                    _ => "Measured RxMER",
                }
                .into(),
            },
        );
    }
    if let Some(sid) = sid {
        append_sid(&mut context, &mut blocks, sid, generation);
    }
    let mut result = validate(&definition(title, &context, blocks), &context)?;
    result["prepared_question"] = json!(format!("Review the supplied {title} results in plain language. Separate observations from hypotheses, preserve all original units/scopes and explain unavailable evidence. Do not calculate new values or infer a physical cause without evidence."));
    Ok(result)
}
/// Uses the existing capture and chart owners for every single-capture measurement.
/// # Arguments
/// * `capture`, `generation` - Current immutable capture and its backend generation.
/// # Returns
/// Local result report, including a real bounded chart when this is RxMER.
/// # Errors
/// Propagates existing measurement parsing, metadata and report validation failures.
pub fn from_capture(capture: &Capture, generation: u64) -> ReportResult<Value> {
    from_capture_with_sid(capture, generation, None)
}
/// Includes experimental evidence from the active spectrum worker.
/// # Arguments
/// * `capture` - Original capture.
/// * `generation` - Current workspace revision.
/// * `sid` - Completed analysis for this generation only.
/// # Returns
/// Validated report with separately classified derived tables.
/// # Errors
/// Invalid capture or presentation budget exceeded.
pub fn from_capture_with_sid(
    capture: &Capture,
    generation: u64,
    sid: Option<&SidAnalysis>,
) -> ReportResult<Value> {
    if sid.is_some_and(|s| {
        s.source_digest != crate::ai::protocol::digest(capture.original_source().1)
    }) {
        return Err(failure(
            "SidSource",
            "Analysis belongs to a different capture.",
        ));
    }
    let metadata = capture.chart_metadata()?;
    let snapshot = serde_json::to_value(&metadata)
        .map_err(|_| failure("ReportSnapshot", "Could not format local capture metadata."))?;
    let chart = if metadata.axis_label == "RxMER" {
        Some(Chart {
            classification: Classification::Measured,
            viewport: capture.chart_range(0, metadata.sample_count)?,
            generation,
        })
    } else {
        None
    };
    let mut report = build_snapshot(
        metadata.title,
        "single-capture",
        generation,
        &snapshot,
        Classification::Measured,
        chart,
        sid.filter(|_| metadata.spectrum_analysis.is_some()),
    )?;
    if metadata.title == "Upstream OFDMA RxMER — CMTS" {
        report["prepared_question_id"] = json!("cmts-upstream-rxmer");
        report["prepared_question_revision"] = json!(1);
        report["prepared_question"] = json!("Review the supplied CMTS upstream OFDMA probe RxMER. Describe the source CCAP/interface, measured carrier values and unavailable positions. Preserve supplied units and scope. Do not apply downstream capacity thresholds, infer a physical cause or invent missing evidence.");
    }
    Ok(report)
}
/// Adapts only the existing accepted AI narrative/evidence contract to native blocks.
/// # Arguments
/// * `result` - Accepted local AI result, with strict evidence and report validation repeated.
/// # Returns
/// Provider-independent native report; the caller retains its existing fallback on error.
/// # Errors
/// Rejects malformed narrative/evidence or unsafe Markdown. No request is made or repaired.
pub fn from_ai_result(result: &Value) -> ReportResult<Value> {
    let evidence = Evidence::parse(&result["evidence"].to_string())?;
    let narrative = crate::ai::protocol::validate_report(&result["report"].to_string(), &evidence)?;
    let mut context = Context::new(&evidence.run_id, 1, Classification::Simulation);
    for metric in &evidence.metrics {
        context.evidence.insert(
            metric.id.clone(),
            EvidenceValue {
                id: metric.id.clone(),
                label: metric.id.clone(),
                value: metric.value.clone(),
                unit: metric.unit.clone(),
                scope: metric.scope.clone(),
                classification: Classification::Simulation,
                generation: 1,
            },
        );
    }
    let mut blocks = vec![markdown(
        "summary",
        &format!(
            "## AI interpretation\n{}",
            escape(narrative["summary"].as_str().unwrap_or_default())
        ),
    )];
    for (index, claim) in narrative["claims"].as_array().unwrap().iter().enumerate() {
        blocks.push(markdown(
            &format!("claim-{index}"),
            &format!(
                "### {}\n{}",
                claim["kind"].as_str().unwrap_or("Claim"),
                escape(claim["text"].as_str().unwrap_or_default())
            ),
        ));
        let refs: Vec<_> = claim["references"]
            .as_array()
            .unwrap()
            .iter()
            .filter_map(|reference| reference["metric_id"].as_str().map(str::to_owned))
            .collect();
        if !refs.is_empty() {
            blocks.push(Block::Evidence {
                id: format!("refs-{index}"),
                evidence_ids: refs,
                label: "Simulation evidence · unchanged Rust values".into(),
                action: None,
            });
        }
    }
    for (key, label) in [
        ("limitations", "Limitations"),
        ("suggested_checks", "Suggested checks"),
    ] {
        let text = narrative[key]
            .as_array()
            .unwrap()
            .iter()
            .filter_map(Value::as_str)
            .map(|text| format!("- {}", escape(text)))
            .collect::<Vec<_>>()
            .join("\n");
        blocks.push(markdown(key, &format!("## {label}\n{text}")));
    }
    let mut model = validate(
        &definition("OFDM AI engineering report", &context, blocks),
        &context,
    )?;
    model["interpretation"] = json!(if result["demo"] == true {
        "local_demo"
    } else {
        "ai_interpretation"
    });
    Ok(model)
}

#[derive(serde::Serialize)]
struct CmtsCollectionReport<'result> {
    measurement_source: &'static str,
    rf_direction: &'static str,
    average_method: &'static str,
    reported_scope: &'static str,
    group: &'result pnm::pnm::analysis::upstream::rxmer::aggregate::GroupKey,
    capture_count: usize,
    first_epoch: Option<u32>,
    last_epoch: Option<u32>,
    source_set_sha256: String,
}

/// Builds an offline upstream report from typed native results, never mutable UI JSON.
/// # Arguments
/// * `result` - Full compatible CMTS aggregate or one-source playback frame.
/// * `generation` - Current Rust collection generation; not a filename timestamp.
/// # Returns
/// Bounded identity/time/provenance evidence and a versioned prepared question.
/// No raw payload, new numerical calculation or live-provider route is introduced.
/// # Errors
/// Rejects absent sources/points and existing report-schema validation failures.
pub fn from_cmts_rxmer_collection(
    result: &pnm::pnm::analysis::upstream::rxmer::aggregate::CmtsRxMerAggregate,
    generation: u64,
) -> ReportResult<Value> {
    if result.sources.is_empty() || result.points.is_empty() {
        return Err(failure(
            "ReportCapture",
            "Select an upstream capture group before opening its report.",
        ));
    }
    let source_hashes: String = result
        .sources
        .iter()
        .map(|source| source.source_sha256.as_str())
        .collect();
    let summary = CmtsCollectionReport {
        measurement_source: "CMTS upstream probe",
        rf_direction: "upstream",
        average_method: result.average_method,
        reported_scope: "Full native source grid; chart zoom does not truncate this report",
        group: &result.group,
        capture_count: result.sources.len(),
        first_epoch: result.sources.first().map(|source| source.capture_time),
        last_epoch: result.sources.last().map(|source| source.capture_time),
        source_set_sha256: crate::ai::protocol::digest(source_hashes.as_bytes()),
    };
    let snapshot = serde_json::to_value(summary)
        .map_err(|_| failure("ReportSnapshot", "Could not format upstream provenance."))?;
    let viewport = crate::measurements::rxmer::collection::upstream::average_chart(result)?;
    let chart = Chart {
        classification: Classification::Derived,
        viewport,
        generation,
    };
    let mut report = build_snapshot(
        "CMTS upstream RxMER collection / playback",
        "cmts-upstream-rxmer-collection",
        generation,
        &snapshot,
        Classification::Derived,
        Some(chart),
        None,
    )?;
    report["prepared_question_id"] = json!("cmts-upstream-rxmer-collection");
    report["prepared_question_version"] = json!("1.0");
    report["prepared_question"]=json!("Review the compatible CMTS upstream probe RxMER collection or selected playback frame. Preserve CM/CCAP/RPD/interface identity, quarter-dB source precision, dB units and UTC capture ordering. Temporal Min/Avg/Max use an equal-weight arithmetic dB mean of valid readings; unavailable readings are not zero. Explain source/settings differences without pooling groups. Raw PreEq codes do not establish an unverified measurement plane. Do not infer IUC assignments, PLC locations, payload BER, FEC outcomes or a physical fault cause from probe MER alone. Use the full native JSON export for per-carrier values and individual source hashes. Distinguish synthetic inputs when their external provenance declares them. No provider request is enabled by this local report.");
    Ok(report)
}

/// Presents actual independent upstream IUC outcomes through the existing finite renderer.
/// # Arguments
/// * `results` - Native per-IUC simulation results, never model-supplied measurements.
/// * `generation` - Current owning native workspace generation.
/// # Returns
/// An offline table with original scopes, explicit unavailable values and a versioned question.
/// # Errors
/// Propagates the existing report schema/registry limits and validation diagnostics.
#[cfg(feature = "merlin-iuc")]
pub fn from_iuc_results(
    results: &crate::simulation::iuc::IucResults,
    generation: u64,
) -> ReportResult<Value> {
    let mut context = Context::new(
        &format!("upstream-iuc-{generation}"),
        generation,
        Classification::Simulation,
    );
    let rows = results
        .entries()
        .map(|entry| {
            let fec = entry.fec.as_ref();
            vec![
                Some(entry.iuc.to_string()),
                Some(if let Some(status) = entry.status {
                    format!("{status:?}")
                } else if entry.error.is_some() {
                    "Failed before execution".into()
                } else {
                    "Not started".into()
                }),
                entry.compared_source_bits.map(|value| value.to_string()),
                entry.bit_errors.map(|value| value.to_string()),
                entry.ber.map(|value| value.to_string()),
                fec.map(|value| value.clean_cw.to_string()),
                fec.map(|value| value.ccw.to_string()),
                fec.map(|value| value.ufec.to_string()),
                fec.and_then(|value| value.mean_iterations)
                    .map(|value| value.to_string()),
            ]
        })
        .collect();
    context.tables.insert(
        "iuc.outcomes".into(),
        Table {
            columns: [
                "IUC",
                "Run state",
                "Compared bits",
                "Bit errors",
                "BER",
                "Clean LDPC words",
                "Corrected LDPC words",
                "Uncorrectable LDPC words",
                "Mean LDPC iterations",
            ]
            .into_iter()
            .map(str::to_owned)
            .collect(),
            rows,
            classification: Classification::Simulation,
            generation,
        },
    );
    let provenance = results.provenance();
    context.tables.insert(
        "iuc.provenance".into(),
        Table {
            columns: vec!["Source".into(), "Original SHA-256 / revision".into()],
            rows: vec![
                vec![
                    Some("MERLIN revision".into()),
                    Some(provenance.merlin_revision.into()),
                ],
                vec![Some("Setup".into()), Some(provenance.setup_sha256.into())],
                vec![
                    Some("CMTS RxMER".into()),
                    Some(provenance.rxmer_sha256.into()),
                ],
                vec![
                    Some("Used Pre-EQ".into()),
                    provenance.pre_eq_sha256.map(str::to_owned),
                ],
                vec![
                    Some("Ignored Pre-EQ".into()),
                    provenance.ignored_pre_eq_sha256.map(str::to_owned),
                ],
            ],
            classification: Classification::Simulation,
            generation,
        },
    );
    let scope = "## Upstream IUC Performance\nMERLIN owns these simulation results. Payload BER covers independently compared meaningful source bits. LDPC counters cover completed decoder decisions; unavailable outcomes remain absent. Each IUC is an independent case. Full JSON retains the original source association, native carrier performance and decoder iteration histogram.";
    let blocks = vec![
        markdown("scope", scope),
        Block::Table {
            id: "iuc-results".into(),
            dataset_id: "iuc.outcomes".into(),
            title: "Independent per-IUC results".into(),
        },
        Block::Table {
            id: "iuc-inputs".into(),
            dataset_id: "iuc.provenance".into(),
            title: "Original input identity".into(),
        },
    ];
    let mut report = validate(
        &definition("Upstream IUC Performance", &context, blocks),
        &context,
    )?;
    report["prepared_question_id"] = json!("upstream-iuc-performance");
    report["prepared_question_version"] = json!("1.0");
    report["prepared_question"]=json!("Review the supplied independent upstream IUC simulation outcomes. MERLIN owns all scientific calculations. Preserve each IUC's configuration, input RxMER/provenance, optional current Pre-EQ and explicit association assumptions. Distinguish configured probe MER from actual matched payload MER. Explain BER only over compared meaningful source bits and LDPC counters only over completed decoder decisions. Missing/unstarted outcomes are not zero errors. Do not pool cases or invent BCH counters, measured IUC assignments, PLC locations, universal thresholds or a physical fault cause. These are simulation outcomes, not modem counters. No live provider request is enabled by this local report.");
    Ok(report)
}

fn append_sid(context: &mut Context, blocks: &mut Vec<Block>, sid: &SidAnalysis, generation: u64) {
    let report = &sid.report;
    let (status, count, unique) = sid.expanded.as_ref().map_or(
        (
            report.status,
            report.candidates.len(),
            report.unique_affected_bins,
        ),
        |e| (e.status, e.findings.len(), e.unique),
    );
    blocks.push(markdown("sid-summary", &format!(
        "## Experimental spectrum analysis\n{:?} · {} candidates · {} unique bins · {:.2} dB minimum change · {} Hz span. Original zero-based bins are inclusive. The downstream plan is unverified. Candidates describe shapes only. Absolute changes require a compatible reference.",
        status, count, unique, report.config.min_change_db, report.config.span_hz)));
    let mut rows = Vec::new();
    if let Some(e) = &sid.expanded {
        for f in &e.findings {
            for r in &f.ranges {
                rows.push(vec![
                    Some(match f.shape {
 pnm::pnm::analysis::downstream::impairments::evidence::Label::Original(s)=>format!("{s:?}"),
 pnm::pnm::analysis::downstream::impairments::evidence::Label::Additional(s)=>format!("{s:?}"),
 }),
                    Some(r.first_center_hz.to_string()),
                    Some(r.last_center_hz.to_string()),
                    Some(r.first_bin.to_string()),
                    Some(r.last_bin.to_string()),
                    Some(format!("{:.4}", f.change_db)),
                    f.slope_db_per_mhz.map(|v| format!("{v:.6}")),
                    Some(f.method.clone()),
                    Some(format!(
                        "{}. {}. {}.",
                        f.alternatives, f.limitation, f.corroboration
                    )),
                ]);
            }
        }
        if rows.len() > 128 {
            rows.truncate(128);
            blocks.push(markdown(
                "sid-limit",
                "Showing the first 128 ranges. See SID JSON for the complete result.",
            ));
        }
    } else {
        for candidate in &report.candidates {
            for range in &candidate.ranges {
                rows.push(vec![
                    Some(format!("{:?}", candidate.shape)),
                    Some(range.first_center_hz.to_string()),
                    Some(range.last_center_hz.to_string()),
                    Some(range.first_bin.to_string()),
                    Some(range.last_bin.to_string()),
                    Some(format!("{:.4}", candidate.change_db)),
                    candidate.slope_db_per_mhz.map(|v| format!("{v:.6}")),
                    Some(format!("{:?}", candidate.method)),
                    Some("Candidate".into()),
                ]);
            }
        }
    }
    for (index, chunk) in rows.chunks(64).enumerate() {
        let id = format!("sid-regions-{index}");
        context.tables.insert(
            id.clone(),
            Table {
                columns: [
                    "Shape",
                    "Start Hz",
                    "End Hz",
                    "First bin",
                    "Last bin",
                    "Change dB",
                    "dB/MHz",
                    "Method",
                    "Evidence",
                ]
                .map(String::from)
                .to_vec(),
                rows: chunk.to_vec(),
                classification: Classification::Derived,
                generation,
            },
        );
        blocks.push(Block::Table {
            id: id.clone(),
            dataset_id: id,
            title: "Experimental spectrum candidates".into(),
        });
    }
}
