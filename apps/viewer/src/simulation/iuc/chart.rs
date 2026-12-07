/*
 * Copyright 2026 PNM Viewer contributors
 * SPDX-License-Identifier: GPL-3.0-only
 */
//! Physical carrier projections from admitted MERLIN profiles and receiver policy.
use super::{engine, IucId, IucSession};
use crate::capture::{chart::ChartViewport, Diagnostic};
use pnm::{
    common::signal_processing::shannon::minimum_snr_db,
    pnm::{
        data_type::{BitsPerSymbol, FrequencyHz},
        parser::pnm_file::DecodedPnm,
    },
};
use serde::Serialize;

/// The probe and configured profiles share the original capture's frequency window.
#[derive(Serialize)]
pub struct IucChart {
    #[serde(flatten)]
    probe: ChartViewport,
    profiles: Vec<ProfileTrace>,
    requested_bits_per_iuc: Option<String>,
    receiver: ReceiverSettings,
}

#[derive(Serialize)]
struct ProfileTrace {
    iuc: IucId,
    uniform_bits_per_symbol: Option<BitsPerSymbol>,
    uniform_shannon_mer_db: Option<f64>,
    points: Vec<LoadingPoint>,
}

#[derive(Serialize)]
struct LoadingPoint {
    frequency_hz: FrequencyHz,
    bits_per_symbol: Option<BitsPerSymbol>,
    shannon_mer_db: Option<f64>,
}

#[derive(Serialize)]
struct ReceiverSettings {
    estimator: &'static str,
    maximum_pilot_gap: usize,
    pilot_gap_active: bool,
    reference_variance: f64,
    equalizer_power_floor: f64,
    ldpc_iterations: usize,
}

impl IucSession {
    /// Projects configured data loading, ideal MER and receiver settings before execution.
    /// # Arguments
    /// * `start`, `count` - Original probe sample range. Zero count resets the viewport.
    /// # Returns
    /// Shared probe viewport and both endpoints of each constant-loading run per selected IUC.
    /// # Errors
    /// Rejects invalid source ranges or an unavailable admitted configuration.
    pub fn performance_chart(&self, start: usize, count: usize) -> Result<IucChart, Diagnostic> {
        let probe = self.probe_chart(start, count)?;
        let DecodedPnm::CmtsUpstreamRxMer(capture) = self.probe.decoded()? else {
            return Err(Diagnostic::new(
                "IucSource",
                "Missing native CMTS observation.",
            ));
        };
        let first_carrier =
            usize::from(capture.metadata().first_active_subcarrier_index) + probe.start;
        let frequencies: Vec<_> = capture
            .frequencies_hz()
            .skip(probe.start)
            .take(probe.count)
            .collect();
        let mut profiles = Vec::with_capacity(self.cases.len());
        let mut receiver = None;
        for (iuc, simulation) in &self.cases {
            let config = simulation.configuration().ok_or_else(|| {
                Diagnostic::new("IucSession", "Missing admitted IUC configuration.")
            })?;
            let channel = &config.us_configuration;
            let width = channel.waveform().numerology().carriers_per_minislot();
            let mut loading = vec![None; probe.count];
            for slot in channel.selected_profile().minislots() {
                let first = slot
                    .first_carrier
                    .saturating_sub(first_carrier)
                    .min(probe.count);
                let end = (slot.first_carrier + width)
                    .saturating_sub(first_carrier)
                    .min(probe.count);
                loading[first..end].fill(Some(slot.loading));
            }
            let mut assigned = loading.iter().flatten();
            let uniform = assigned
                .next()
                .copied()
                .filter(|bits| assigned.all(|value| value == bits));
            profiles.push(ProfileTrace {
                uniform_bits_per_symbol: uniform,
                uniform_shannon_mer_db: uniform.and_then(minimum_snr_db),
                iuc: *iuc,
                points: loading_points(&loading, &frequencies),
            });
            // Every case shares the same receiver setup. Only its transmit IUC changes.
            receiver.get_or_insert_with(|| {
                let policy = &config.receiver;
                let (estimator, gap_active, gap) = match policy.estimator() {
                    engine::Estimator::FrameFlatLs => {
                        ("Frame-flat LS", false, self.configured_pilot_gap)
                    }
                    engine::Estimator::FramePilotLinear { maximum_gap } => {
                        ("Frame pilot-linear", true, *maximum_gap)
                    }
                };
                ReceiverSettings {
                    estimator,
                    maximum_pilot_gap: gap,
                    pilot_gap_active: gap_active,
                    reference_variance: policy.variance(),
                    equalizer_power_floor: policy.power_floor(),
                    ldpc_iterations: policy.iterations(),
                }
            });
        }
        let receiver =
            receiver.ok_or_else(|| Diagnostic::new("IucSession", "No selected receiver."))?;
        Ok(IucChart {
            probe,
            profiles,
            requested_bits_per_iuc: self
                .payload_per_iuc
                .and_then(super::PayloadAmount::checked_bits)
                .map(|bits| bits.to_string()),
            receiver,
        })
    }
}

// Each profile has at most 256 physical minislots. Retaining run edges including
// gaps makes even a one-carrier intersection visible without sending full grids.
fn loading_points(
    loading: &[Option<BitsPerSymbol>],
    frequencies: &[FrequencyHz],
) -> Vec<LoadingPoint> {
    let mut points = Vec::new();
    for (index, &bits) in loading.iter().enumerate() {
        if index > 0
            && index + 1 < loading.len()
            && loading[index - 1] == bits
            && loading[index + 1] == bits
        {
            continue;
        }
        points.push(LoadingPoint {
            frequency_hz: frequencies[index],
            bits_per_symbol: bits,
            shannon_mer_db: bits.and_then(minimum_snr_db),
        });
    }
    points
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn zero_loading_and_a_physical_hole_have_distinct_bit_values() {
        let points = loading_points(
            &[Some(4), None, Some(0), Some(0), Some(0), Some(4)],
            &[100, 125, 150, 175, 200, 225],
        );
        assert_eq!(points.len(), 5);
        assert_eq!(points[1].frequency_hz, 125);
        assert_eq!(points[1].bits_per_symbol, None);
        assert_eq!(points[1].shannon_mer_db, None);
        for (point, frequency) in points[2..4].iter().zip([150, 200]) {
            assert_eq!(point.frequency_hz, frequency);
            assert_eq!(point.bits_per_symbol, Some(0));
            assert_eq!(point.shannon_mer_db, None);
        }
    }
}
