/*
 * Copyright 2026 RAVEN contributors
 * SPDX-License-Identifier: Apache-2.0
 */
//! Experimental SID report. All bin endpoints are zero-based and inclusive.
use crate::pnm::{
    analysis::common::spectrum::GroupKey,
    data_type::{
        CaptureTime, ChannelId, FrequencyHz, MacAddress, NoiseBandwidth, SegmentBinCount,
        WindowFunction,
    },
};
use serde::{Deserialize, Serialize};

/// Experimental sensitivity controls. Defaults are engineering examples,
/// not field-calibrated acceptance criteria.
#[derive(Clone, Copy, Debug, Serialize, Deserialize, PartialEq)]
#[serde(deny_unknown_fields)]
pub struct Config {
    pub span_hz: FrequencyHz,
    pub min_change_db: f64,
    pub expected_slope_db_per_mhz: f64,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            span_hz: 150_000,
            min_change_db: 3.,
            expected_slope_db_per_mhz: 0.,
        }
    }
}
impl Config {
    pub(super) fn valid(self) -> bool {
        self.span_hz > 0
            && self.min_change_db.is_finite()
            && self.min_change_db >= 0.01
            && self.expected_slope_db_per_mhz.is_finite()
            && self.expected_slope_db_per_mhz.abs() <= 65536.
    }
}
/// Unknown report versions must fail deserialization.
#[derive(Clone, Copy, Debug, Serialize, Deserialize, PartialEq)]
pub enum Schema {
    #[serde(rename = "1.0")]
    V1,
}
/// Algorithm revision includes fixed search and robustness parameters.
#[derive(Clone, Copy, Debug, Serialize, Deserialize, PartialEq)]
pub enum Algorithm {
    #[serde(rename = "sid-robust-1")]
    RobustV1,
}
/// Experimental maturity is independent of whether analysis completed.
#[derive(Clone, Copy, Debug, Serialize, Deserialize, PartialEq)]
#[serde(rename_all = "snake_case")]
pub enum Maturity {
    Experimental,
}
/// A negative finding applies only to analyzed ranges.
#[derive(Clone, Copy, Debug, Serialize, Deserialize, PartialEq)]
#[serde(rename_all = "snake_case")]
pub enum Status {
    InsufficientEvidence,
    NoCandidates,
    Completed,
    Truncated,
}
/// Observable shapes, never confirmed causes.
#[derive(Clone, Copy, Debug, Serialize, Deserialize, PartialEq, Eq, PartialOrd, Ord)]
#[serde(rename_all = "snake_case")]
pub enum Shape {
    Tilt,
    RollOn,
    RollOff,
    FlatLoss,
    Suckout,
    Peaking,
    NarrowbandIngress,
    FilterLike,
    Adjacency,
    Ripple,
    CompoundRipple,
    FloorElevation,
}
/// Source of the signed engineering metric.
#[derive(Clone, Copy, Debug, Serialize, Deserialize, PartialEq)]
#[serde(rename_all = "snake_case")]
pub enum Method {
    RobustTrend,
    Residual,
    LevelStep,
    ReferenceDifference,
    PeriodicFit,
}
/// First and last original centers, without interpolated observations.
#[derive(Clone, Copy, Debug, Serialize, Deserialize, PartialEq, Eq, PartialOrd, Ord)]
pub struct BinRange {
    pub first_bin: usize,
    pub last_bin: usize,
    pub first_center_hz: FrequencyHz,
    pub last_center_hz: FrequencyHz,
}
impl BinRange {
    pub(super) fn new(hz: &[u32], first: usize, last: usize) -> Self {
        Self {
            first_bin: first,
            last_bin: last,
            first_center_hz: hz[first],
            last_center_hz: hz[last],
        }
    }
}
/// Signed change, detection threshold and optional shape-specific metrics.
/// Signal strength is not a probability, severity or confidence score.
#[derive(Clone, Debug, Serialize, Deserialize, PartialEq)]
pub struct Candidate {
    pub shape: Shape,
    pub method: Method,
    pub ranges: Vec<BinRange>,
    pub change_db: f64,
    pub threshold_db: f64,
    pub slope_db_per_mhz: Option<f64>,
    pub periods_hz: Vec<f64>,
}
/// Measurement provenance. A reference has the same grid and device.
#[derive(Clone, Debug, Serialize, Deserialize, PartialEq)]
pub struct Source {
    pub mac_address: MacAddress,
    pub channel_id: ChannelId,
    pub format_version: [u8; 2],
    pub capture_time: Option<CaptureTime>,
    pub reference_time: Option<CaptureTime>,
    pub bin_count: usize,
    pub first_segment_center_hz: FrequencyHz,
    pub last_segment_center_hz: FrequencyHz,
    pub segment_span_hz: FrequencyHz,
    pub bins_per_segment: SegmentBinCount,
    pub spacing_hz: f64,
    pub rbw_hz: f64,
    pub encoded_enbw: NoiseBandwidth,
    pub window_code: WindowFunction,
}
/// Independent, bounded experimental report, separate from PNM codec JSON.
#[derive(Clone, Debug, Serialize, Deserialize, PartialEq)]
#[serde(deny_unknown_fields)]
pub struct Report {
    pub schema_version: Schema,
    pub algorithm: Algorithm,
    pub maturity: Maturity,
    pub status: Status,
    pub source: Source,
    pub config: Config,
    pub analyzed_ranges: Vec<BinRange>,
    pub candidates: Vec<Candidate>,
    pub unique_affected_bins: usize,
    pub limitations: Vec<String>,
}
impl Report {
    pub(super) fn new(
        key: &GroupKey,
        time: Option<u32>,
        reference: Option<u32>,
        config: Config,
        explicit: bool,
    ) -> Self {
        let mut limitations=vec!["Experimental shape candidates only. Field accuracy, severity and physical causes are unverified.".into()];
        if !explicit {
            limitations.push("Exploratory scan. Direction, occupancy and expected channel boundaries are unverified.".into());
        }
        if reference.is_none() {
            limitations.push(
                "No reference supplied. Absolute loss and floor elevation cannot be established."
                    .into(),
            );
        }
        Self {
            schema_version: Schema::V1,
            algorithm: Algorithm::RobustV1,
            maturity: Maturity::Experimental,
            status: Status::InsufficientEvidence,
            config,
            source: Source {
                mac_address: key.mac_address,
                channel_id: key.channel_id,
                format_version: [key.major_version, key.minor_version],
                capture_time: time,
                reference_time: reference,
                bin_count: key.sample_count,
                first_segment_center_hz: key.first_segment_center_hz,
                last_segment_center_hz: key.last_segment_center_hz,
                segment_span_hz: key.segment_span_hz,
                bins_per_segment: key.bins_per_segment,
                spacing_hz: key.bin_spacing_hz(),
                rbw_hz: key.resolution_bandwidth_hz().unwrap_or_default(),
                encoded_enbw: key.encoded_enbw,
                window_code: key.window_function,
            },
            analyzed_ranges: vec![],
            candidates: vec![],
            unique_affected_bins: 0,
            limitations,
        }
    }
    pub(super) fn add(&mut self, c: Candidate) {
        if self.candidates.len() >= 128 {
            self.status = Status::Truncated;
            return;
        }
        self.candidates.push(c);
    }
    pub(super) fn finish(&mut self) {
        if self.status != Status::Truncated {
            self.status = if self.analyzed_ranges.is_empty() {
                Status::InsufficientEvidence
            } else if self.candidates.is_empty() {
                Status::NoCandidates
            } else {
                Status::Completed
            };
        } else {
            self.limitations
                .push("Candidate limit reached. Counts describe retained evidence only.".into());
        }
        self.candidates
            .sort_by(|a, b| (&a.ranges, a.shape).cmp(&(&b.ranges, b.shape)));
        let mut used = vec![false; self.source.bin_count];
        for c in &self.candidates {
            for r in &c.ranges {
                used[r.first_bin..=r.last_bin].fill(true);
            }
        }
        self.unique_affected_bins = used.iter().filter(|&&b| b).count();
    }
    /// Serialize analysis results in stable order. No capture bytes are included.
    /// # Returns
    /// Compact UTF-8 analysis JSON.
    /// # Errors
    /// Rejects non-finite or invalid metrics before Serde can replace them with null.
    pub fn to_json(&self) -> serde_json::Result<String> {
        if !self.config.valid()
            || !self.source.rbw_hz.is_finite()
            || !self.source.spacing_hz.is_finite()
            || self.candidates.iter().any(|c| {
                !c.change_db.is_finite()
                    || !c.threshold_db.is_finite()
                    || c.slope_db_per_mhz.is_some_and(|s| !s.is_finite())
                    || c.periods_hz.iter().any(|v| !v.is_finite())
            })
        {
            return Err(serde::ser::Error::custom("invalid SID metric"));
        }
        serde_json::to_string(self)
    }
}
