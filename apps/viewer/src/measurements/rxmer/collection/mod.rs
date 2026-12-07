/*
 * Copyright 2026 PNM Viewer contributors
 * SPDX-License-Identifier: GPL-3.0-only
 */
//! Bounded batch import and immutable temporal RxMER collections.
mod import;
mod playback;
mod presentation;
pub mod session;
pub mod upstream;
use crate::capture::Diagnostic;
pub use import::ImportLimits;
pub use playback::playback_viewport;
pub use pnm::pnm::analysis::downstream::rxmer::aggregate::RxMerAggregate as AggregateResult;
use pnm::pnm::analysis::downstream::rxmer::aggregate::{GroupKey, RxMerAggregate, Series, Source};
use serde::Serialize;
use std::{collections::BTreeMap, path::Path, sync::atomic::AtomicBool};

/// A compatible group; IDs are collection-local and unrelated to filenames.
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
/// Import accounting and device/channel choices without payload arrays.
#[derive(Serialize)]
pub struct Catalog<GroupInfo = Group> {
    pub groups: Vec<GroupInfo>,
    pub accepted_count: usize,
    pub duplicate_count: usize,
    pub skipped_count: usize,
    pub issues: Vec<String>,
}
/// Owns decoded samples once; the UI receives only catalog and bounded plots.
pub struct Collection {
    groups: Vec<Vec<Series>>,
    pub catalog: Catalog,
}
impl Collection {
    /// Scans a directory, capture or supported archive without extracting to disk.
    /// # Arguments
    /// * `path` - Local directory or archive chosen by the user.
    /// * `limits` - Import safety bounds, independent of protocol limits.
    /// * `cancel` - Set by a superseding request or closed workspace.
    /// # Returns
    /// Deduplicated compatible groups and bounded skipped-file diagnostics.
    /// # Errors
    /// Rejects invalid roots, corrupt archives, exhausted limits or cancellation.
    pub fn scan(
        path: &Path,
        limits: ImportLimits,
        cancel: &AtomicBool,
    ) -> Result<Self, Diagnostic> {
        let scanned = import::scan(path, limits, cancel)?;
        let mut grouped: BTreeMap<GroupKey, Vec<Series>> = BTreeMap::new();
        for series in scanned.series {
            grouped.entry(series.key.clone()).or_default().push(series);
        }
        let mut groups: Vec<_> = grouped.into_values().collect();
        for captures in &mut groups {
            captures.sort_by(|first, last| {
                (first.capture_time, &first.source).cmp(&(last.capture_time, &last.source))
            });
        }
        let catalog_groups = groups
            .iter()
            .enumerate()
            .map(|(id, captures)| Group {
                id,
                tree_label: format!(
                    "Channel {} · {:.3} MHz",
                    captures[0].key.channel_id,
                    f64::from(captures[0].key.zero_frequency_hz) / 1_000_000.0
                ),
                sources: captures
                    .iter()
                    .map(|capture| Source {
                        name: capture.source.clone(),
                        capture_time: capture.capture_time,
                    })
                    .collect(),
                label: format!(
                    "Channel {} · {:.3} MHz · first {} · {} kHz · {} carriers",
                    captures[0].key.channel_id,
                    f64::from(captures[0].key.zero_frequency_hz) / 1_000_000.0,
                    captures[0].key.first_active_subcarrier_index,
                    captures[0].key.spacing_hz / 1000,
                    captures[0].key.sample_count
                ),
                key: captures[0].key.clone(),
                capture_count: captures.len(),
                first_epoch: captures[0].capture_time,
                last_epoch: captures[captures.len() - 1].capture_time,
            })
            .collect();
        Ok(Self {
            catalog: Catalog {
                groups: catalog_groups,
                accepted_count: groups.iter().map(Vec::len).sum(),
                duplicate_count: scanned.duplicates,
                skipped_count: scanned.skipped,
                issues: scanned.issues,
            },
            groups,
        })
    }
    /// Calculates full-resolution statistics for one catalog group.
    /// # Arguments
    /// * `id` - Group ID from this collection's catalog.
    /// # Returns
    /// Immutable result suitable for export and average-line analysis.
    /// # Errors
    /// Rejects unknown IDs or incompatible/invalid sample data.
    pub fn aggregate(&self, id: usize) -> Result<RxMerAggregate, Diagnostic> {
        let group = self
            .groups
            .get(id)
            .ok_or_else(|| Diagnostic::new("RxMerGroup", "Select a device/channel group."))?;
        RxMerAggregate::calculate(&group.iter().collect::<Vec<_>>())
            .map_err(|error| Diagnostic::new("RxMerAggregate", error))
    }
}
/// Builds a common chart viewport preserving all three curves and missing gaps.
/// # Arguments
/// * `result` - Full aggregate retained by Rust.
/// * `start`, `count` - Exact source carrier range.
/// # Returns
/// At most MAX_VIEW_SAMPLES joint plot positions, with source indices and counts.
/// # Errors
/// Rejects empty or out-of-bounds ranges.
pub fn viewport(
    result: &RxMerAggregate,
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

pub use crate::capture::collection::write_json_new;
