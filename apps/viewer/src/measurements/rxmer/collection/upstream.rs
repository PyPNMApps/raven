/*
 * Copyright 2026 PNM Viewer contributors
 * SPDX-License-Identifier: GPL-3.0-only
 */
//! Thin upstream identity adapter over the existing bounded RxMER collection framework.
use super::{presentation, Catalog, ImportLimits};
use crate::capture::{collection, Diagnostic};
use pnm::pnm::{
    analysis::{
        rxmer::aggregate::Source,
        upstream::rxmer::aggregate::{CmtsRxMerAggregate, GroupKey, Series},
    },
    parser::{
        cmts_us_ofdma_rxmer::CmtsUsOfdmaRxMer, parse_limits::ParseLimits,
        pnm_file_type::PnmDecoderKind, pnm_header::PnmHeader,
    },
};
use serde::Serialize;
use sha2::{Digest, Sha256};
use std::{collections::BTreeMap, path::Path, sync::atomic::AtomicBool};

/// Small upstream group catalog; ifIndex remains a full interface identity.
#[derive(Serialize)]
pub struct Group {
    pub id: usize,
    pub label: String,
    pub tree_label: String,
    pub sources: Vec<Source>,
    #[serde(flatten)]
    pub key: GroupKey,
    pub capture_count: usize,
    pub first_epoch: u32,
    pub last_epoch: u32,
}
/// Native raw source buffers; scanner/limits/decimation are shared with DS.
pub struct Collection {
    groups: Vec<Vec<Series>>,
    pub catalog: Catalog<Group>,
}
impl Collection {
    /// Imports files/folders/archives through the established bounded, cancellable scanner.
    /// # Arguments
    /// * `path` - Local source, without extracting archive members.
    /// * `limits` - Existing file/entry/expansion/sample budgets.
    /// * `cancel` - Superseding request's cancellation flag.
    /// # Returns
    /// Independent upstream groups sorted by native epoch and display name.
    /// # Errors
    /// Rejects unusable collections, limits, corrupt archives and cancellation.
    pub fn scan(
        path: &Path,
        limits: ImportLimits,
        cancel: &AtomicBool,
    ) -> Result<Self, Diagnostic> {
        let scanned = collection::scan(path, limits, cancel, decode)?;
        if scanned.series.is_empty() {
            return Err(Diagnostic::new(
                "CmtsRxMerImport",
                format!(
                    "No usable CMTS upstream RxMER captures found. {}",
                    scanned
                        .issues
                        .first()
                        .map(String::as_str)
                        .unwrap_or("Select PNN105 major-2 captures.")
                ),
            ));
        }
        let mut grouped: BTreeMap<GroupKey, Vec<Series>> = BTreeMap::new();
        for capture in scanned.series {
            grouped
                .entry(capture.key.clone())
                .or_default()
                .push(capture);
        }
        let mut groups: Vec<_> = grouped.into_values().collect();
        for captures in &mut groups {
            captures.sort_by(|left, right| {
                (left.source.capture_time, &left.source.name)
                    .cmp(&(right.source.capture_time, &right.source.name))
            });
        }
        let catalog_groups = groups
            .iter()
            .enumerate()
            .map(|(id, captures)| {
                let key = &captures[0].key;
                let first_hz = u64::from(key.zero_frequency_hz)
                    + u64::from(key.first_active_subcarrier_index) * u64::from(key.spacing_hz);
                let label = format!(
                    "{} · ifIndex {} · {:.3} MHz · {} kHz · {} carriers",
                    key.ccap_id,
                    key.if_index,
                    first_hz as f64 / 1_000_000.0,
                    key.spacing_hz / 1000,
                    key.sample_count
                );
                Group {
                    id,
                    tree_label: label.clone(),
                    label,
                    sources: captures
                        .iter()
                        .map(|capture| Source {
                            name: capture.source.name.clone(),
                            capture_time: capture.source.capture_time,
                        })
                        .collect(),
                    key: key.clone(),
                    capture_count: captures.len(),
                    first_epoch: captures[0].source.capture_time,
                    last_epoch: captures[captures.len() - 1].source.capture_time,
                }
            })
            .collect();
        let accepted_count = groups.iter().map(Vec::len).sum();
        Ok(Self {
            groups,
            catalog: Catalog {
                groups: catalog_groups,
                accepted_count,
                duplicate_count: scanned.duplicates,
                skipped_count: scanned.skipped,
                issues: scanned.issues,
            },
        })
    }
    /// Aggregates exactly one upstream association key using core Rust math.
    /// # Arguments
    /// * `id` - Current catalog group; never a channel or interface ID.
    /// # Returns
    /// Full-resolution statistics and unchanged raw source/hash provenance.
    /// # Errors
    /// Rejects invalid groups or invalid native observations.
    pub fn aggregate(&self, id: usize) -> Result<CmtsRxMerAggregate, Diagnostic> {
        let group = self.groups.get(id).ok_or_else(|| {
            Diagnostic::new("CmtsRxMerGroup", "Select an upstream interface/grid group.")
        })?;
        CmtsRxMerAggregate::calculate(&group.iter().collect::<Vec<_>>())
            .map_err(|error| Diagnostic::new("CmtsRxMerAggregate", error))
    }
    /// Selects one immutable frame in ascending native epoch order.
    /// # Arguments
    /// * `group_id`, `frame_index` - Collection-local positions from the catalog.
    /// # Returns
    /// One-source statistics; average equals the exact original quarter-dB reading.
    /// # Errors
    /// Rejects unavailable groups/frames and invalid observation data.
    pub fn frame(
        &self,
        group_id: usize,
        frame_index: usize,
    ) -> Result<CmtsRxMerAggregate, Diagnostic> {
        let source = self
            .groups
            .get(group_id)
            .and_then(|group| group.get(frame_index))
            .ok_or_else(|| {
                Diagnostic::new("CmtsRxMerFrame", "Select an available upstream capture.")
            })?;
        CmtsRxMerAggregate::calculate(&[source])
            .map_err(|error| Diagnostic::new("CmtsRxMerFrame", error))
    }
}
fn decode(bytes: &[u8], name: &str) -> Result<Option<(Series, usize)>, Diagnostic> {
    let header = match PnmHeader::from_bytes(bytes) {
        Ok(header) if header.descriptor().decoder == PnmDecoderKind::CmtsUpstreamRxMer => header,
        _ => return Ok(None),
    };
    let capture =
        CmtsUsOfdmaRxMer::from_header(header, ParseLimits::default()).map_err(Diagnostic::from)?;
    let source_sha256 = format!("{:x}", Sha256::digest(bytes));
    let series = Series::from_capture(&capture, name.into(), source_sha256)
        .map_err(|error| Diagnostic::new("CmtsRxMerImport", error))?;
    Ok(Some((series, capture.raw_values().len())))
}
/// Projects a source-based upstream range using the shared three-curve decimator.
/// # Arguments
/// * `result` - Full native statistics and identity.
/// * `start`, `count` - Original carrier positions, independent of display point count.
/// # Returns
/// A bounded common chart viewport preserving endpoints, extrema and gaps.
/// # Errors
/// Rejects empty or out-of-grid selections.
pub fn viewport(
    result: &CmtsRxMerAggregate,
    start: usize,
    count: usize,
) -> Result<serde_json::Value, Diagnostic> {
    presentation::viewport(
        presentation::TemporalView {
            group: &result.group,
            points: &result.points,
            capture_count: result.sources.len(),
            first_epoch: result.sources.first().map(|source| source.capture_time),
            last_epoch: result.sources.last().map(|source| source.capture_time),
        },
        start,
        count,
    )
}

/// Projects the existing average curve into the shared engineering-report chart model.
/// # Arguments
/// * `result` - Full native aggregate or selected frame, with original upstream identity.
/// # Returns
/// Full-grid bounded average trace using the same indices/gap policy as the workspace.
/// No new averaging or physical interpretation is performed.
/// # Errors
/// Rejects empty source grids through the shared range validator.
pub fn average_chart(
    result: &CmtsRxMerAggregate,
) -> Result<crate::capture::chart::ChartViewport, Diagnostic> {
    let view = presentation::project(
        presentation::TemporalView {
            group: &result.group,
            points: &result.points,
            capture_count: result.sources.len(),
            first_epoch: result.sources.first().map(|source| source.capture_time),
            last_epoch: result.sources.last().map(|source| source.capture_time),
        },
        0,
        result.points.len(),
    )?;
    Ok(crate::capture::chart::ChartViewport {
        spectrum_average: None,
        constellation: None,
        modulation_profiles: None,
        fec_summary: None,
        histogram: None,
        iq_density: None,
        start: view.start,
        count: view.count,
        total: view.total,
        points: view.points,
    })
}
