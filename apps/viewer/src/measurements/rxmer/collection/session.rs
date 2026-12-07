/*
 * Copyright 2026 PNM Viewer contributors
 * SPDX-License-Identifier: GPL-3.0-only
 */
//! Direction-specific data, shared Qt worker lifecycle and bounded presentation.
use super::{presentation, upstream, Collection, ImportLimits};
use crate::capture::Diagnostic;
use pnm::pnm::analysis::{
    downstream::rxmer::{
        aggregate::RxMerAggregate, RxMerAnalysisError, RxMerAnalysisRequest,
        RxMerBitLoadingAnalysis,
    },
    upstream::rxmer::aggregate::CmtsRxMerAggregate,
};
use std::{path::Path, sync::atomic::AtomicBool};

/// Explicit decoder domain; collection point and RF direction are not interchangeable.
#[derive(Clone, Copy)]
pub enum CollectionKind {
    Downstream,
    CmtsUpstream,
}
/// Serialized bounded catalog; no sample arrays cross this UI boundary.
pub type CatalogJson = String;
/// Existing downstream and new upstream collections share one worker-facing lifecycle.
pub enum Session {
    Downstream(Collection),
    Upstream(upstream::Collection),
}
/// Direction-specific full results; serialization never adds an enum wrapper to legacy JSON.
pub enum SessionResult {
    Downstream(RxMerAggregate),
    Upstream(CmtsRxMerAggregate),
}
impl Session {
    /// Imports one explicit measurement domain using the same bounded scanner.
    /// # Arguments
    /// * `kind` - Requested DS or CMTS upstream decoder; filenames do not decide.
    /// * `path`, `limits`, `cancel` - Existing local source and resource/lifecycle policy.
    /// # Returns
    /// An owned native session retaining compatible groups separately.
    /// # Errors
    /// Propagates import, unsupported-source, resource and cancellation diagnostics.
    pub fn scan(
        kind: CollectionKind,
        path: &Path,
        limits: ImportLimits,
        cancel: &AtomicBool,
    ) -> Result<Self, Diagnostic> {
        match kind {
            CollectionKind::Downstream => {
                Collection::scan(path, limits, cancel).map(Self::Downstream)
            }
            CollectionKind::CmtsUpstream => {
                upstream::Collection::scan(path, limits, cancel).map(Self::Upstream)
            }
        }
    }
    /// Serializes the existing small catalog shape with its actual source identity.
    /// # Returns
    /// Header/time metadata only; downstream wire fields remain unchanged.
    /// # Errors
    /// Reports catalog serialization errors.
    pub fn catalog_json(&self) -> Result<CatalogJson, Diagnostic> {
        let encoded = match self {
            Self::Downstream(collection) => serde_json::to_string(&collection.catalog),
            Self::Upstream(collection) => serde_json::to_string(&collection.catalog),
        };
        encoded.map_err(|error| Diagnostic::new("Json", error))
    }
    /// Retrieves full statistics from exactly one compatible catalog group.
    /// # Arguments
    /// * `id` - Collection-local group position.
    /// # Returns
    /// A direction-specific full result, without combining DS/US observations.
    /// # Errors
    /// Rejects invalid group IDs or native numerical input.
    pub fn aggregate(&self, id: usize) -> Result<SessionResult, Diagnostic> {
        match self {
            Self::Downstream(collection) => collection.aggregate(id).map(SessionResult::Downstream),
            Self::Upstream(collection) => collection.aggregate(id).map(SessionResult::Upstream),
        }
    }
    /// Selects one header-ordered immutable frame.
    /// # Arguments
    /// * `group`, `frame` - Positions from the current session catalog.
    /// # Returns
    /// Exact native readings and provenance for that frame.
    /// # Errors
    /// Rejects missing groups/frames and invalid native data.
    pub fn frame(&self, group: usize, frame: usize) -> Result<SessionResult, Diagnostic> {
        match self {
            Self::Downstream(collection) => collection
                .frame(group, frame)
                .map(SessionResult::Downstream),
            Self::Upstream(collection) => {
                collection.frame(group, frame).map(SessionResult::Upstream)
            }
        }
    }
    /// Reads the bounded catalog's frame count without accessing samples.
    /// # Arguments
    /// * `group` - Collection-local group position.
    /// # Returns
    /// None for an unavailable group; otherwise its exact capture count.
    pub fn frame_count(&self, group: usize) -> Option<usize> {
        match self {
            Self::Downstream(collection) => collection
                .catalog
                .groups
                .get(group)
                .map(|entry| entry.capture_count),
            Self::Upstream(collection) => collection
                .catalog
                .groups
                .get(group)
                .map(|entry| entry.capture_count),
        }
    }
}
impl SessionResult {
    /// Reads the complete native carrier count, independent of decimation.
    /// # Returns
    /// Source-grid length used for zoom bounds.
    pub fn sample_count(&self) -> usize {
        match self {
            Self::Downstream(result) => result.points.len(),
            Self::Upstream(result) => result.points.len(),
        }
    }
    /// Projects three curves through the shared typed viewport owner.
    /// # Arguments
    /// * `start`, `count` - Original carrier positions, not display point indexes.
    /// # Returns
    /// Bounded common chart JSON with the direction's real identity fields.
    /// # Errors
    /// Rejects empty/out-of-range selections and serialization errors.
    pub fn viewport(&self, start: usize, count: usize) -> Result<serde_json::Value, Diagnostic> {
        match self {
            Self::Downstream(result) => super::viewport(result, start, count),
            Self::Upstream(result) => upstream::viewport(result, start, count),
        }
    }
    /// Adds frame position/time/mean using the same playback projection for both domains.
    /// # Arguments
    /// * `group`, `frame`, `frames` - Current catalog navigation positions/count.
    /// * `start`, `count` - Original source-carrier range retained across frames.
    /// # Returns
    /// One bounded frame, UTC epoch and full-frame arithmetic mean, preserving nulls.
    /// # Errors
    /// Rejects invalid view ranges through the shared projection.
    pub fn playback_viewport(
        &self,
        group: usize,
        frame: usize,
        frames: usize,
        start: usize,
        count: usize,
    ) -> Result<serde_json::Value, Diagnostic> {
        let view = self.viewport(start, count)?;
        let (points, epoch) = match self {
            Self::Downstream(result) => (
                result.points.as_slice(),
                result.sources.first().map(|source| source.capture_time),
            ),
            Self::Upstream(result) => (
                result.points.as_slice(),
                result.sources.first().map(|source| source.capture_time),
            ),
        };
        Ok(presentation::playback(
            view,
            points,
            presentation::PlaybackFrame {
                group_id: group,
                frame_index: frame,
                frame_count: frames,
                capture_epoch: epoch,
            },
        ))
    }
    /// Delegates the existing downstream-only modulation model, never applying it to OFDMA.
    /// # Arguments
    /// * `start`, `count`, `request` - Existing DS average-line model request.
    /// # Returns
    /// Original downstream analysis unchanged.
    /// # Errors
    /// Rejects upstream results explicitly, plus existing DS model/range failures.
    pub fn analyze_average(
        &self,
        start: usize,
        count: usize,
        request: RxMerAnalysisRequest,
    ) -> Result<RxMerBitLoadingAnalysis, RxMerAnalysisError> {
        match self {
            Self::Downstream(result) => result.analyze_average(start, count, request),
            Self::Upstream(_) => Err(RxMerAnalysisError(
                "Downstream Modulation & Capacity does not apply to CMTS upstream probes.",
            )),
        }
    }
    /// Writes complete direction-specific results with the existing no-clobber/budget owner.
    /// # Arguments
    /// * `path` - User-selected new local destination.
    /// # Returns
    /// Completion after syncing full values/raw provenance, without viewport truncation.
    /// # Errors
    /// Reports serialization limits, existing destinations and write failures.
    pub fn write_json_new(&self, path: &Path) -> Result<(), Diagnostic> {
        match self {
            Self::Downstream(result) => super::write_json_new(result, path),
            Self::Upstream(result) => super::write_json_new(result, path),
        }
    }
}
