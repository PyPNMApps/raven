/*
 * Copyright 2026 RAVEN contributors
 * SPDX-License-Identifier: Apache-2.0
 */
//! Experimental evidence for SID. The embedded v1 analysis remains authoritative.
use super::*;
mod edges;
mod energy;
pub use edges::Transition;
mod products;
use serde::{Deserialize, Serialize};

/// Optional engineering context. No geographic allocation or carrier is inferred.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default, deny_unknown_fields)]
pub struct Context {
    pub bands: Vec<Band>,
    pub carriers_hz: Vec<u32>,
    pub expected_step_db: Option<f64>,
}
/// Supplied allocation in Hz, with inclusive limits.
#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Band {
    pub start_hz: u32,
    pub stop_hz: u32,
    pub name: String,
}

/// Additional signatures distinct from the original shape vocabulary.
#[derive(Clone, Copy, Debug, Serialize, PartialEq)]
#[serde(rename_all = "snake_case")]
pub enum Signature {
    IrregularWave,
    ExcessBand,
    FloorRise,
    Product,
    LowPass,
    HighPass,
    BandPass,
    BandStop,
    LevelMismatch,
}

/// Reuse original classifications without renaming or extending the v1 enum.
#[derive(Clone, Copy, Debug, Serialize, PartialEq)]
#[serde(untagged)]
pub enum Label {
    Original(Shape),
    Additional(Signature),
}

/// Experimental per-region metrics in physical units.
#[derive(Debug, Serialize)]
pub struct Finding {
    pub shape: Label,
    pub ranges: Vec<BinRange>,
    pub bin_count: usize,
    pub center_hz: Option<f64>,
    pub width_hz: f64,
    pub change_db: f64,
    pub depth_db: Option<f64>,
    pub slope_db_per_mhz: Option<f64>,
    pub periods_hz: Vec<f64>,
    pub threshold_db: f64,
    pub method: String,
    pub alternatives: &'static str,
    pub limitation: &'static str,
    pub corroboration: &'static str,
    pub overlapping_bands: Vec<String>,
    pub transitions: Vec<Transition>,
}
/// Experimental schema 2.0. Baseline has its own version, status and count.
#[derive(Debug, Serialize)]
pub struct Evidence {
    pub schema_version: &'static str,
    pub algorithm: &'static str,
    pub maturity: Maturity,
    pub context: Context,
    pub baseline: Report,
    pub findings: Vec<Finding>,
    pub unique_affected_bins: usize,
    pub status: Status,
}
impl Evidence {
    /// Serialize a deterministic experimental report.
    /// # Returns
    /// Compact UTF-8 JSON.
    /// # Errors
    /// Invalid metrics or serialization failure.
    pub fn to_json(&self) -> serde_json::Result<String> {
        if self.findings.iter().any(|f| {
            !f.change_db.is_finite()
                || f.transitions.iter().any(|x| {
                    !x.midpoint_hz.is_finite()
                        || !x.width_hz.is_finite()
                        || !x.slope_db_per_mhz.is_finite()
                })
                || !f.width_hz.is_finite()
                || !f.threshold_db.is_finite()
                || f.periods_hz
                    .iter()
                    .chain(f.slope_db_per_mhz.iter())
                    .chain(f.center_hz.iter())
                    .chain(f.depth_db.iter())
                    .any(|x| !x.is_finite())
        }) || self
            .context
            .expected_step_db
            .is_some_and(|x| !x.is_finite())
        {
            return Err(serde::ser::Error::custom("invalid evidence metric"));
        }
        self.baseline.to_json()?;
        serde_json::to_string(self)
    }
    fn add(
        &mut self,
        shape: Label,
        ranges: Vec<BinRange>,
        change: f64,
        threshold: f64,
        method: String,
    ) -> Option<&mut Finding> {
        if self.findings.len() >= 256 {
            self.status = Status::Truncated;
            return None;
        }
        let count = ranges
            .iter()
            .map(|r| r.last_bin - r.first_bin + 1)
            .sum::<usize>();
        let center_hz = (ranges.len() == 1).then(|| {
            (f64::from(ranges[0].first_center_hz) + f64::from(ranges[0].last_center_hz)) / 2.
        });
        let (alternatives, limitation, corroboration) = interpret(shape);
        let overlapping_bands = self
            .context
            .bands
            .iter()
            .filter(|b| {
                ranges
                    .iter()
                    .any(|r| r.first_center_hz <= b.stop_hz && r.last_center_hz >= b.start_hz)
            })
            .map(|b| b.name.clone())
            .collect();
        self.findings.push(Finding {
            shape,
            ranges,
            bin_count: count,
            center_hz,
            width_hz: count as f64 * self.baseline.source.spacing_hz,
            change_db: change,
            depth_db: (change < 0. && shape != Label::Additional(Signature::LevelMismatch))
                .then_some(-change),
            slope_db_per_mhz: None,
            periods_hz: vec![],
            threshold_db: threshold,
            method,
            alternatives,
            limitation,
            corroboration,
            overlapping_bands,
            transitions: vec![],
        });
        self.findings.last_mut()
    }
    fn finish(&mut self) {
        self.findings.sort_by_key(|f| f.ranges[0]);
        if !self.findings.is_empty() && self.status != Status::Truncated {
            self.status = Status::Completed;
        }
        let mut used = vec![false; self.baseline.source.bin_count];
        for f in &self.findings {
            for r in &f.ranges {
                used[r.first_bin..=r.last_bin].fill(true);
            }
        }
        self.unique_affected_bins = used.into_iter().filter(|v| *v).count();
    }
}
fn interpret(shape: Label) -> (&'static str, &'static str, &'static str) {
    use Label::*;
    use Shape::*;
    use Signature::*;
    match shape {
        Original(Ripple | CompoundRipple) | Additional(IrregularWave) => (
            "Mismatch, multiple echoes or moisture",
            "Magnitude cannot distinguish cable from node or prove water",
            "Compare compatible complex channel estimates and nearby devices",
        ),
        Original(NarrowbandIngress | FloorElevation) | Additional(ExcessBand | FloorRise) => (
            "Ingress, ordinary occupancy or gain change",
            "Band overlap identifies neither a transmitter nor an amplifier",
            "Verify allocation, receiver gain and time-matched reference",
        ),
        Additional(Product) => (
            "Distortion or unrelated narrow carrier",
            "Frequency coincidence cannot establish a nonlinear mechanism",
            "Verify carrier lineup and drive dependence",
        ),
        Original(Adjacency) | Additional(LevelMismatch) => (
            "Planned level difference or misalignment",
            "A boundary alone is provisional",
            "Check adjacent occupied channel levels against design",
        ),
        Original(Suckout | Peaking) => (
            "Resonance, filtering or carrier structure",
            "A local excursion cannot prove a grounding fault",
            "Check bonding, sweep and neighboring captures",
        ),
        _ => (
            "Intentional response, attenuation or gain",
            "A spectral shape cannot identify hardware",
            "Check diplexer and filter plan against a calibrated sweep",
        ),
    }
}

/// Extend the same experimental SID analysis with observable evidence.
/// # Arguments
/// * `capture`, `selection`, `reference`, `config` - Same as [super::analyze].
/// * `context` - Caller-supplied engineering information.
/// * `cancel` - Shared worker cancellation flag.
/// # Returns
/// Version 2 evidence including the unchanged version 1 result.
/// # Errors
/// Returns original analysis errors or rejects malformed context.
pub fn analyze(
    capture: &CmSpectrumAnalysis<'_>,
    selection: Option<&[BinUse]>,
    reference: Option<&CmSpectrumAnalysis<'_>>,
    config: Config,
    context: Context,
    cancel: &AtomicBool,
) -> Result<Evidence, AnalysisError> {
    if context.bands.len() > 16
        || context
            .bands
            .iter()
            .any(|b| b.name.is_empty() || b.name.len() > 64 || b.start_hz > b.stop_hz)
        || context.carriers_hz.len() > 16
        || context.carriers_hz.contains(&0)
        || context
            .expected_step_db
            .is_some_and(|v| !v.is_finite() || v.abs() > 65536.)
    {
        return Err(AnalysisError::InvalidConfiguration);
    }
    let baseline = super::analyze_cancelable(capture, selection, reference, config, cancel)?;
    let mut out = Evidence {
        schema_version: "2.0",
        algorithm: "sid-evidence-2",
        maturity: Maturity::Experimental,
        status: baseline.status,
        baseline,
        context,
        findings: vec![],
        unique_affected_bins: 0,
    };
    for c in out.baseline.candidates.clone() {
        if c.shape == Shape::Adjacency && out.context.expected_step_db.is_some() {
            continue;
        }
        if let Some(f) = out.add(
            Label::Original(c.shape),
            c.ranges,
            c.change_db,
            c.threshold_db,
            format!("{:?}", c.method),
        ) {
            f.periods_hz = c.periods_hz;
            f.slope_db_per_mhz = c.slope_db_per_mhz;
        }
    }
    if !out.baseline.analyzed_ranges.is_empty() {
        let hz = GroupKey::from_capture(capture)
            .frequencies_hz()
            .map_err(|_| AnalysisError::InvalidConfiguration)?;
        let values = capture.amplitudes_db().collect::<Vec<_>>();
        let other = reference.map(|r| r.amplitudes_db().collect::<Vec<_>>());
        for range in out.baseline.analyzed_ranges.clone() {
            check(cancel)?;
            let slice = range.first_bin..=range.last_bin;
            let data = &values[slice.clone()];
            waves(&mut out, range, data, cancel)?;
            products::measure(&mut out, range, &hz, data);
            edges::measure(&mut out, range, &hz, data);
            energy::measure(
                &mut out,
                range,
                &hz,
                data,
                other.as_ref().map(|v| &v[slice]),
            );
        }
    }
    if out.findings.is_empty() && out.status == Status::Completed {
        out.status = Status::NoCandidates;
    }
    out.finish();
    Ok(out)
}

// Compare repeat-supported fits in four detrended sections. Discard short runs.
fn waves(
    out: &mut Evidence,
    range: BinRange,
    data: &[f64],
    cancel: &AtomicBool,
) -> Result<(), AnalysisError> {
    if data.len() < 384 {
        return Ok(());
    }
    let threshold = out.baseline.config.min_change_db * 0.4;
    let mut fits = Vec::new();
    for k in 0..4 {
        let section = &data[k * data.len() / 4..(k + 1) * data.len() / 4];
        let n = section.len() as f64;
        let mean = section.iter().sum::<f64>() / n;
        let mid = (n - 1.) / 2.;
        let slope = section
            .iter()
            .enumerate()
            .map(|(i, x)| (i as f64 - mid) * (x - mean))
            .sum::<f64>()
            * 12.
            / (n * (n * n - 1.));
        let mut residual = section
            .iter()
            .enumerate()
            .map(|(i, x)| x - mean - slope * (i as f64 - mid))
            .collect::<Vec<_>>();
        let s = &out.baseline.source;
        let peaks = periodic::extract(&mut residual, s.spacing_hz, s.rbw_hz, threshold, cancel)?;
        if let Some(&peak) = peaks.first() {
            fits.push(peak);
        }
    }
    if fits.len() != 4 {
        return Ok(());
    }
    let spread = |v: [f64; 4]| {
        v.into_iter().fold(0., f64::max) / v.into_iter().fold(f64::INFINITY, f64::min)
    };
    let p = std::array::from_fn(|i| fits[i].0);
    let a = std::array::from_fn(|i| fits[i].1);
    if (spread(p) >= 1.25 || spread(a) >= 1.8)
        && (p.windows(2).all(|w| w[0] >= w[1]) || p.windows(2).all(|w| w[0] <= w[1]))
    {
        if let Some(f) = out.add(
            Label::Additional(Signature::IrregularWave),
            vec![range],
            a.into_iter().fold(0., f64::max),
            threshold,
            "segmented_fit".into(),
        ) {
            f.periods_hz = p.to_vec();
        }
    }
    Ok(())
}
