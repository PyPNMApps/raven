/*
 * Copyright 2026 PNM Viewer contributors
 * SPDX-License-Identifier: GPL-3.0-only
 */
//! Upstream measured-input admission and IUC execution through pinned public MERLIN APIs.
mod chart;
pub use chart::IucChart;
mod results;
pub mod workspace;
use crate::{capture::Diagnostic, Capture};
use merlin::common::ExecutionPolicy;
pub use merlin::common::{PayloadAmount, PayloadUnit};
use pnm::pnm::parser::{
    pnm_file::DecodedPnm, pnm_file_type::PnmFileKind, pnm_header::HasPnmHeader,
};
pub use results::{IucCaseSummary, IucInputProvenance, IucResults};
use serde::{Deserialize, Serialize};
use sha2::{Digest, Sha256};
use std::{
    collections::{BTreeMap, BTreeSet},
    sync::Arc,
};

/// Independent upstream configuration, admission and science; never the downstream engine.
pub use merlin::upstream as engine;
/// Same accepted immutable source as downstream, without an automatic upgrade.
pub const MERLIN_REVISION: &str = super::fec::MERLIN_REVISION;
/// Application setup limit before JSON allocation; not a DOCSIS protocol limit.
pub const MAX_SETUP_BYTES: usize = 262_144;
/// Application comparison limit; every selected IUC has independent finite engine budgets.
pub const MAX_TEST_IUCS: usize = 16;
/// Upstream interval-usage code; this alias names the native u8, not a validated assignment.
pub type IucId = u8;

/// Explicit simulation configuration and source association absent from probe RxMER.
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct IucSetup {
    /// Exactly raven.upstream.iuc-setup; this is not a captured UCD.
    pub format: String,
    /// RAVEN setup contract version, independent of PNM and engine schemas.
    pub schema_version: u32,
    /// MERLIN's native channel, advertised profiles, assignment and runtime model.
    pub configuration: engine::ConfigurationDocument,
    /// Caller-supplied CCAP/interface/channel/CMTS and source-time association evidence.
    pub association: engine::inputs::CaptureAssociation,
}

/// Immutable prepared cases sharing original inputs, with separate native sessions.
pub struct IucSession {
    setup_sha256: String,
    rxmer_sha256: String,
    pre_eq_sha256: Option<String>,
    ignored_pre_eq_sha256: Option<String>,
    payload_per_iuc: Option<PayloadAmount>,
    configured_pilot_gap: usize,
    cases: Vec<(IucId, engine::Simulation)>,
    probe: Arc<Capture>,
}
// Mirror only the public native admission envelope, reusing its scientific and source types.
// MERLIN's parser owns its private derived-state fields and all association validation.
#[derive(Serialize)]
struct MeasuredInput<'setup> {
    format: &'static str,
    schema_version: u32,
    configuration: &'setup engine::ConfigurationDocument,
    ucd_fragments: Vec<engine::inputs::CaptureSource>,
    association: &'setup engine::inputs::CaptureAssociation,
    rxmer: Vec<engine::inputs::CaptureSource>,
    rxmer_policy: &'static str,
    rxmer_offsets: Option<Vec<usize>>,
    pre_eq_initial: Option<engine::inputs::CaptureSource>,
    pre_eq_initial_id: u64,
    pre_eq_events: Vec<engine::inputs::CaptureEvent>,
    probes: Vec<engine::inputs::CaptureProbe>,
}

impl IucSetup {
    /// Admits a bounded explicit setup while leaving observations and workers untouched.
    /// # Arguments
    /// * `bytes` - Complete UTF-8 setup document within MAX_SETUP_BYTES.
    /// # Returns
    /// Typed native configuration and explicit external association; no IUC is inferred.
    /// # Errors
    /// Rejects schema, JSON, bounds and invalid engine configuration with local diagnostics.
    pub fn from_json(bytes: &[u8]) -> Result<Self, Diagnostic> {
        if bytes.len() > MAX_SETUP_BYTES {
            return Err(Diagnostic::new(
                "IucSetupLimit",
                "IUC setup exceeds 256 KiB.",
            ));
        }
        let setup: Self =
            serde_json::from_slice(bytes).map_err(|error| Diagnostic::new("IucSetup", error))?;
        if setup.format != "raven.upstream.iuc-setup" || setup.schema_version != 1 {
            return Err(Diagnostic::new(
                "IucSetupVersion",
                "Unsupported IUC setup format/version.",
            ));
        }
        setup.configuration.validate().map_err(admission)?;
        Ok(setup)
    }
    /// Reads data-profile IDs actually advertised by the selected configuration.
    /// # Returns
    /// Sorted unique IUCs, without assigning a profile to a measured modem.
    /// # Errors
    /// Rejects absent selection or unsupported configuration through the native owner.
    pub fn iucs(&self) -> Result<Vec<IucId>, Diagnostic> {
        Ok(self.modulations()?.into_keys().collect())
    }

    // Summarize data groups from the validated, selected preset, before any
    // receiver input or viewport exists. A zero-loaded group transmits no QAM.
    fn modulations(&self) -> Result<BTreeMap<IucId, String>, Diagnostic> {
        self.configuration.validate().map_err(admission)?;
        let preset = self
            .configuration
            .presets
            .iter()
            .find(|preset| preset.id == self.configuration.selected_preset)
            .ok_or_else(|| Diagnostic::new("IucSetup", "Select a configured preset."))?;
        Ok(preset
            .channel
            .bursts
            .iter()
            .filter_map(|burst| {
                let groups = burst.data_profile.as_ref()?;
                let mut orders = groups
                    .iter()
                    .map(|group| group.modulation_index)
                    .filter(|bits| *bits > 0);
                let label = match orders.next() {
                    None => "No data loading".to_owned(),
                    Some(bits) if orders.all(|other| other == bits) => {
                        format!("{}QAM", 1u16 << bits)
                    }
                    Some(_) => "MixModulation".to_owned(),
                };
                Some((burst.iuc, label))
            })
            .collect())
    }
}

impl IucSession {
    /// Preflights every explicitly selected IUC with unchanged native observations.
    /// # Arguments
    /// * `setup_bytes` - Explicit setup, including external association and finite settings.
    /// * `rxmer` - CMTS PNN105 capture; its original bytes remain retained.
    /// * `pre_eq` - Optional current PNN6 bank, never a last-update substitute.
    /// * `selected` - Nonempty unique configured IUCs; no captured assignment is invented.
    /// # Returns
    /// Idle owned engine cases; all candidates validate before publication.
    /// # Errors
    /// Preserves parser diagnostics and native admission category/field text, source/grid/time,
    /// selection and resource failures. Does not pad, interpolate or relax associations.
    pub fn prepare(
        setup_bytes: &[u8],
        rxmer: Arc<Capture>,
        pre_eq: Option<&Capture>,
        selected: Vec<IucId>,
    ) -> Result<Self, Diagnostic> {
        let setup = IucSetup::from_json(setup_bytes)?;
        if !matches!(rxmer.decoded()?, DecodedPnm::CmtsUpstreamRxMer(_)) {
            return Err(Diagnostic::new(
                "IucSource",
                "Select a CMTS upstream RxMER capture.",
            ));
        }
        if let Some(capture) = pre_eq {
            match capture.decoded()? {
                DecodedPnm::UpstreamPreEqualization(decoded)
                    if decoded.pnm_header().descriptor().kind
                        == PnmFileKind::UpstreamPreEqualization => {}
                _ => {
                    return Err(Diagnostic::new(
                        "IucSource",
                        "Initial Pre-EQ must be a current PNN6 capture.",
                    ))
                }
            }
        }
        let selection: BTreeSet<_> = selected.iter().copied().collect();
        if selection.is_empty()
            || selection.len() != selected.len()
            || selection.len() > MAX_TEST_IUCS
        {
            return Err(Diagnostic::new(
                "IucSelection",
                "Select 1 to 16 unique advertised IUCs.",
            ));
        }
        engine::inputs::RxmerCapture::from_pnm(rxmer.original_source().1).map_err(admission)?;
        if let Some(capture) = pre_eq {
            engine::inputs::PreEqCapture::from_pnm(capture.original_source().1)
                .map_err(admission)?;
        }
        let rxmer_source = engine::inputs::CaptureSource {
            id: 2,
            bytes: rxmer.original_source().1.to_vec(),
        };
        let pre_eq_source = pre_eq.map(|capture| engine::inputs::CaptureSource {
            id: 1,
            bytes: capture.original_source().1.to_vec(),
        });
        let mut cases = Vec::with_capacity(selection.len());
        for iuc in selection {
            let configuration = setup
                .configuration
                .with_synthetic_transmit_iuc(iuc)
                .map_err(admission)?;
            let input = MeasuredInput {
                format: "merlin.upstream.measured-experiment",
                schema_version: 1,
                configuration: &configuration,
                ucd_fragments: Vec::new(),
                association: &setup.association,
                rxmer: vec![rxmer_source.clone()],
                rxmer_policy: "single",
                rxmer_offsets: None,
                pre_eq_initial: pre_eq_source.clone(),
                pre_eq_initial_id: 1,
                pre_eq_events: Vec::new(),
                probes: Vec::new(),
            };
            let original = serde_json::to_vec(&input)
                .map_err(|error| Diagnostic::new("IucAdmission", error))?;
            let measured =
                engine::inputs::MeasuredExperiment::from_json(&original).map_err(admission)?;
            let prepared = measured.admit().map_err(admission)?;
            let mut simulation =
                engine::Simulation::new(engine::ExperimentOptions::default()).map_err(admission)?;
            simulation.configure_measured(prepared).map_err(admission)?;
            let options = simulation.options();
            if options.timeout_ms == 0
                || options.timeout_ms > 300_000
                || options.retained_points > 4096
            {
                return Err(Diagnostic::new(
                    "IucWorkLimit",
                    "Use a positive timeout up to 300 seconds and at most 4096 retained points.",
                ));
            }
            cases.push((iuc, simulation));
        }
        Ok(Self {
            setup_sha256: format!("{:x}", Sha256::digest(setup_bytes)),
            rxmer_sha256: format!("{:x}", Sha256::digest(rxmer.original_source().1)),
            pre_eq_sha256: pre_eq
                .map(|capture| format!("{:x}", Sha256::digest(capture.original_source().1))),
            ignored_pre_eq_sha256: None,
            payload_per_iuc: None,
            configured_pilot_gap: setup.configuration.simulation.maximum_pilot_gap,
            cases,
            probe: rxmer,
        })
    }
    /// Admits an exact payload independently on each prepared MERLIN simulation.
    /// Consumes the idle candidate so a failed IUC cannot partially change a live session.
    /// # Arguments
    /// * `amount` - Positive meaningful source data per IUC in the selected binary unit.
    /// # Errors
    /// Returns an error for zero, overflow or an unsupported native schedule.
    pub fn with_payload(mut self, amount: PayloadAmount) -> Result<Self, Diagnostic> {
        let requested_bits = amount.checked_bits().ok_or_else(|| {
            Diagnostic::new(
                "IucPayload",
                "Enter a positive payload that fits in 64 bits after unit conversion.",
            )
        })?;
        for (_, simulation) in &mut self.cases {
            simulation
                .set_execution_policy(ExecutionPolicy::Payload { requested_bits })
                .map_err(admission)?;
        }
        self.payload_per_iuc = Some(amount);
        Ok(self)
    }

    /// Reads the original probe through RAVEN's existing bounded measurement projection.
    /// # Arguments
    /// * `start`, `count` - Original source-carrier range; zero count selects the full grid.
    /// # Returns
    /// Existing measured RxMER viewport with preserved missing positions and units.
    /// # Errors
    /// Propagates existing source-range and chart diagnostics.
    pub fn probe_chart(
        &self,
        start: usize,
        count: usize,
    ) -> Result<crate::capture::chart::ChartViewport, Diagnostic> {
        let (start, count) = if count == 0 {
            let DecodedPnm::CmtsUpstreamRxMer(capture) = self.probe.decoded()? else {
                return Err(Diagnostic::new(
                    "IucSource",
                    "Missing native CMTS observation.",
                ));
            };
            (0, capture.raw_values().len())
        } else {
            (start, count)
        };
        self.probe.chart_range(start, count)
    }
    /// Runs independently admitted IUC cases through native MERLIN processing.
    /// # Arguments
    /// * `control` - Cooperative stop handle shared with the current Qt worker only.
    /// # Returns
    /// Owned actual native reports and per-IUC summaries. Later cancelled cases remain
    /// not started; no FEC/BER counters are fabricated for absent observations.
    /// # Errors
    /// Per-case execution failures remain separate diagnostics in the returned result.
    pub fn run(&mut self, control: &engine::RunControl) -> IucResults {
        let mut entries = Vec::with_capacity(self.cases.len());
        for (iuc, simulation) in &mut self.cases {
            if control.is_cancelled() {
                entries.push(results::Case::not_started(*iuc));
                continue;
            }
            entries.push(results::Case::from_run(
                *iuc,
                simulation.run_with_control(control),
            ));
        }
        IucResults::new(
            self.setup_sha256.clone(),
            self.rxmer_sha256.clone(),
            self.pre_eq_sha256.clone(),
            self.ignored_pre_eq_sha256.clone(),
            self.payload_per_iuc,
            entries,
        )
    }
}
fn admission(error: engine::ApiError) -> Diagnostic {
    let (field, offset) = match &error {
        engine::ApiError::Capture { field, offset, .. } => (Some((*field).into()), Some(*offset)),
        engine::ApiError::SourceAssociation { field, .. } => (Some((*field).into()), None),
        engine::ApiError::Domain(
            engine::PhyError::InvalidInput { field }
            | engine::PhyError::Unsupported { field }
            | engine::PhyError::ResourceLimit { field }
            | engine::PhyError::Association { field },
        ) => (Some((*field).into()), None),
        _ => (None, None),
    };
    tracing::error!(code=error.code(), error=%error, "IUC admission failed");
    Diagnostic {
        code: error.code().into(),
        message: error.to_string(),
        field,
        offset,
    }
}
