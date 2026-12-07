/*
 * Copyright 2026 PNM Viewer contributors
 * SPDX-License-Identifier: GPL-3.0-only
 */
//! Bounded temporal RxMER projection shared by downstream and CMTS identities.
use crate::capture::{chart::ChartPoint, Diagnostic};
use pnm::pnm::analysis::common::rxmer::AggregatePoint;
use serde::Serialize;

pub(super) struct TemporalView<'result, Identity> {
    pub group: &'result Identity,
    pub points: &'result [AggregatePoint],
    pub capture_count: usize,
    pub first_epoch: Option<u32>,
    pub last_epoch: Option<u32>,
}
#[derive(Serialize)]
struct Curves {
    minimum: Vec<ChartPoint>,
    maximum: Vec<ChartPoint>,
}
#[derive(Serialize)]
pub(super) struct Viewport<'result, Identity: Serialize> {
    pub(super) start: usize,
    pub(super) count: usize,
    pub(super) total: usize,
    pub(super) points: Vec<ChartPoint>,
    rxmer_statistics: Curves,
    group: &'result Identity,
    capture_count: usize,
    first_epoch: Option<u32>,
    last_epoch: Option<u32>,
}
pub(super) fn project<Identity: Serialize>(
    result: TemporalView<'_, Identity>,
    start: usize,
    count: usize,
) -> Result<Viewport<'_, Identity>, Diagnostic> {
    let end = start
        .checked_add(count)
        .filter(|end| *end <= result.points.len() && count > 0)
        .ok_or_else(|| {
            Diagnostic::new("InvalidRange", "Select a range inside the RxMER aggregate.")
        })?;
    let source = &result.points[start..end];
    let indices = crate::capture::collection::joint_indices(source, |point, field| match field {
        0 => point.minimum_db,
        1 => point.average_db,
        _ => point.maximum_db,
    });
    let gaps: Vec<_> = indices
        .iter()
        .enumerate()
        .map(|(index, current)| {
            index > 0
                && source[indices[index - 1]..=*current]
                    .iter()
                    .any(|point| point.valid_count == 0)
        })
        .collect();
    let curve = |field| {
        indices
            .iter()
            .enumerate()
            .map(|(index, position)| {
                let point = &source[*position];
                let value = if gaps[index] {
                    None
                } else {
                    match field {
                        0 => point.minimum_db,
                        1 => point.average_db,
                        _ => point.maximum_db,
                    }
                };
                ChartPoint {
                    sample_index: point.sample_index,
                    frequency_hz: point.frequency_hz,
                    value,
                }
            })
            .collect()
    };
    let view = Viewport {
        start,
        count,
        total: result.points.len(),
        points: curve(1),
        rxmer_statistics: Curves {
            minimum: curve(0),
            maximum: curve(2),
        },
        group: result.group,
        capture_count: result.capture_count,
        first_epoch: result.first_epoch,
        last_epoch: result.last_epoch,
    };
    Ok(view)
}

pub(super) fn viewport<Identity: Serialize>(
    result: TemporalView<'_, Identity>,
    start: usize,
    count: usize,
) -> Result<serde_json::Value, Diagnostic> {
    let projected = project(result, start, count)?;
    serde_json::to_value(projected).map_err(|error| Diagnostic::new("Json", error))
}

pub(super) struct PlaybackFrame {
    pub group_id: usize,
    pub frame_index: usize,
    pub frame_count: usize,
    pub capture_epoch: Option<u32>,
}
pub(super) fn playback(
    mut view: serde_json::Value,
    points: &[AggregatePoint],
    frame: PlaybackFrame,
) -> serde_json::Value {
    let (sum, count) = points
        .iter()
        .filter_map(|point| point.average_db)
        .fold((0.0, 0usize), |(sum, count), value| {
            (sum + value, count + 1)
        });
    view.as_object_mut().unwrap().remove("rxmer_statistics");
    view["frame_index"] = serde_json::json!(frame.frame_index);
    view["group_id"] = serde_json::json!(frame.group_id);
    view["frame_count"] = serde_json::json!(frame.frame_count);
    view["capture_epoch"] = serde_json::json!(frame.capture_epoch);
    view["average_mer_db"] = serde_json::json!((count > 0).then(|| sum / count as f64));
    view
}
