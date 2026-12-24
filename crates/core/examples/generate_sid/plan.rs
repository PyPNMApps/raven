/*
 * Copyright 2026 RAVEN contributors
 * SPDX-License-Identifier: Apache-2.0
 */
//! Independently specified synthetic shapes and legitimate plan controls.
pub(super) mod measured;
use super::{SEGMENTS, SPAN_HZ, START_HZ};
use serde::Serialize;
use std::f64::consts::TAU;

#[derive(Serialize)]
#[serde(rename_all = "snake_case")]
enum Profile {
    Step,
    Ramp,
    ReverseRamp,
    Bell,
    Cosine,
}

#[derive(Serialize)]
pub(super) struct Region {
    label: &'static str,
    profile: Profile,
    first_bin: u32,
    last_bin: u32,
    first_center_hz: u32,
    last_center_hz: u32,
    delta_db: f64,
    period_hz: Option<u32>,
    slope_db_per_mhz: Option<f64>,
}

impl Region {
    pub(super) fn value(&self, bin: u32) -> f64 {
        if !(self.first_bin..=self.last_bin).contains(&bin) {
            return 0.0;
        }
        let t = f64::from(bin - self.first_bin) / f64::from(self.last_bin - self.first_bin);
        let weight = match self.profile {
            Profile::Step => 1.0,
            Profile::Ramp => t,
            Profile::ReverseRamp => 1.0 - t,
            Profile::Bell => (1.0 - (TAU * t).cos()) / 2.0,
            Profile::Cosine => (TAU * t * f64::from(self.last_center_hz - self.first_center_hz)
                / f64::from(self.period_hz.expect("periodic shape")))
            .cos(),
        };
        self.delta_db * weight
    }
}

#[derive(Serialize)]
pub(super) struct Case {
    pub(super) name: &'static str,
    #[serde(rename = "bins_per_segment")]
    pub(super) bins: u16,
    pub(super) noise_peak_db: f64,
    pub(super) injections: Vec<Region>,
    pub(super) context: Vec<Region>,
    interpretation: &'static str,
    reference: Option<&'static str>,
}

impl Case {
    pub(super) fn count(&self) -> u32 {
        u32::from(self.bins) * SEGMENTS
    }
    pub(super) fn spacing(&self) -> u32 {
        SPAN_HZ / u32::from(self.bins)
    }
    pub(super) fn center(&self, i: u32) -> u32 {
        START_HZ + self.spacing() / 2 + i * self.spacing()
    }
}

fn regions(
    center: impl Fn(u32) -> u32,
) -> impl Fn(&'static str, Profile, u32, u32, f64, Option<u32>) -> Region {
    move |label, profile, first, last, delta, period| {
        let slope = match profile {
            Profile::Ramp => Some(delta),
            Profile::ReverseRamp => Some(-delta),
            _ => None,
        };
        Region {
            label,
            profile,
            first_bin: first,
            last_bin: last,
            first_center_hz: center(first),
            last_center_hz: center(last),
            delta_db: delta,
            period_hz: period,
            slope_db_per_mhz: slope.map(|d| d * 1e6 / f64::from(center(last) - center(first))),
        }
    }
}

pub(super) fn catalog() -> Vec<Case> {
    use Profile::*;
    let mut cases = Vec::new();
    let spacing = SPAN_HZ / 256;
    let region = regions(|i| START_HZ + spacing / 2 + i * spacing);
    let mut add = |name, injections, context, interpretation| {
        cases.push(Case {
            name,
            bins: if name == "21-coarse-grid" { 128 } else { 256 },
            noise_peak_db: if name == "20-noise" { 0.75 } else { 0.15 },
            injections,
            context,
            interpretation,
            reference: match name {
                "06-flat-loss" => Some("01-clean.bin"),
                "11-floor-elevation" => Some("17-gap.bin"),
                _ => None,
            },
        });
    };
    let floor = || region("vacant band", Step, 1400, 2400, -48., None);
    let tilt = || region("positive tilt", Ramp, 0, 4095, 9., None);
    let ripple = || region("ripple", Cosine, 0, 4095, 2.5, Some(6_400_000));
    let notch = || region("suckout", Bell, 1600, 2400, -14., None);
    add(
        "01-clean",
        vec![],
        vec![],
        "Matched reference for flat loss",
    );
    add(
        "02-positive-tilt",
        vec![tilt()],
        vec![],
        "Increasing level across the band",
    );
    add(
        "03-negative-tilt",
        vec![region("negative tilt", Ramp, 0, 4095, -11., None)],
        vec![],
        "Decreasing level across the band",
    );
    add(
        "04-roll-off",
        vec![region("roll-off", Ramp, 3000, 4095, -17., None)],
        vec![],
        "High-frequency edge",
    );
    add(
        "05-roll-on",
        vec![region("roll-on", ReverseRamp, 0, 1000, -16., None)],
        vec![],
        "Low-frequency edge",
    );
    add(
        "06-flat-loss",
        vec![region("flat loss", Step, 0, 4095, -8., None)],
        vec![],
        "Compare absolute level against 01-clean only",
    );
    add(
        "07-narrow-suckout",
        vec![region("suckout", Bell, 1100, 1180, -12., None)],
        vec![],
        "Narrow depression",
    );
    add("08-wide-suckout", vec![notch()], vec![], "Broad depression");
    add(
        "09-resonant-peaking",
        vec![region("peaking", Bell, 2600, 3000, 9., None)],
        vec![],
        "Smooth local maximum",
    );
    add(
        "10-ingress",
        vec![region("narrowband ingress", Bell, 1890, 1930, 37., None)],
        vec![floor()],
        "Narrow peak inside a vacant band",
    );
    add(
        "11-floor-elevation",
        vec![region("floor elevation", Step, 1400, 2400, 18., None)],
        vec![floor()],
        "Compare floor against 17-gap",
    );
    add(
        "12-ripple",
        vec![ripple()],
        vec![],
        "Single periodic component",
    );
    add(
        "13-compound-ripple",
        vec![
            ripple(),
            region("ripple", Cosine, 0, 4095, 1.4, Some(2_000_000)),
        ],
        vec![],
        "Compound ripple with overlapping components",
    );
    add(
        "14-filter",
        vec![region(
            "filter-like attenuation",
            Step,
            1500,
            2700,
            -25.,
            None,
        )],
        vec![],
        "Requires occupied-band context",
    );
    add(
        "15-adjacency",
        vec![region("adjacency", Step, 2048, 4095, 6., None)],
        vec![],
        "Unexpected level step between occupied blocks",
    );
    add(
        "16-mixed",
        vec![tilt(), notch(), ripple()],
        vec![],
        "Overlapping slope, depression and periodic ripple",
    );
    add(
        "17-gap",
        vec![],
        vec![floor()],
        "Unoccupied band and normal channel edges",
    );
    add(
        "18-channel-plan",
        vec![],
        vec![
            region("SC-QAM", Step, 0, 959, -3., None),
            region("OFDM", Step, 960, 3071, 2., None),
            region("exclusion", Step, 1900, 1980, -48., None),
        ],
        "Expected channel levels, OFDM boundaries and exclusion",
    );
    add(
        "19-expected-tilt",
        vec![],
        vec![tilt()],
        "Same trace as 02 with an explicitly expected slope",
    );
    add("20-noise", vec![], vec![], "Increased background variation");
    add(
        "21-coarse-grid",
        vec![],
        vec![],
        "Half the number of bins and twice the RBW",
    );
    cases
}
