/*
 * Copyright 2026 PNM Viewer contributors
 * SPDX-License-Identifier: GPL-3.0-only
 */
//! Original input ownership and bounded selection; association remains a native engine operation.
use super::{IucId, IucSession, IucSetup, MAX_SETUP_BYTES};
use crate::{capture::MAX_INPUT_BYTES, Capture, Diagnostic};
use pnm::pnm::parser::pnm_file_type::{identify, PnmFileKind};
use serde::Serialize;
use sha2::{Digest, Sha256};
use std::{
    collections::BTreeMap,
    fs::File,
    io::{BufRead, BufReader, Read},
    path::{Path, PathBuf},
    sync::Arc,
};

/// One setup, one probe and one optional current Pre-EQ bank.
pub const MAX_IUC_INPUT_FILES: usize = 3;

/// Fixed native input roles; filenames do not decide an observation's purpose.
#[derive(Clone, Copy, PartialEq, Eq)]
pub enum InputRole {
    Setup,
    RxMer,
    PreEqualization,
}
#[derive(Clone)]
struct SetupSource {
    name: String,
    bytes: Vec<u8>,
    modulations: BTreeMap<IucId, String>,
}
/// Source check completed by the last accepted drop, independent of FEC execution.
#[derive(Clone, Copy, Serialize)]
#[serde(rename_all = "snake_case")]
enum DropCheck {
    AwaitingInputs,
    Compatible,
    CompatibleWithoutRetainedBank,
}
/// Independent upstream selection; replacement is transactional and never runs the engine.
#[derive(Clone, Default)]
pub struct Inputs {
    setup: Option<Arc<SetupSource>>,
    rxmer: Option<Arc<Capture>>,
    pre_eq: Option<Arc<Capture>>,
    drop_check: Option<DropCheck>,
}
#[derive(Serialize)]
struct InputSummary<'inputs> {
    setup: Option<&'inputs str>,
    rxmer: Option<String>,
    pre_eq: Option<String>,
    iucs: Vec<IucId>,
    #[serde(skip_serializing_if = "Option::is_none")]
    modulations: Option<&'inputs BTreeMap<IucId, String>>,
    #[serde(skip_serializing_if = "Option::is_none")]
    drop_check: Option<DropCheck>,
}
impl TryFrom<&str> for InputRole {
    type Error = Diagnostic;

    /// Validates a fixed IPC role before file I/O starts.
    /// # Arguments
    /// * `role` - setup, rxmer or pre_eq from the native input chooser.
    /// # Returns
    /// The semantic local input role, without any filesystem access.
    /// # Errors
    /// Rejects unknown roles; there is no fallback to a downstream decoder.
    fn try_from(role: &str) -> Result<Self, Self::Error> {
        match role {
            "setup" => Ok(Self::Setup),
            "rxmer" => Ok(Self::RxMer),
            "pre_eq" => Ok(Self::PreEqualization),
            _ => Err(Diagnostic::new(
                "IucInputRole",
                "Select a supported IUC input role.",
            )),
        }
    }
}

impl Inputs {
    /// Loads one explicit setup or observation role without changing a valid prior selection.
    /// # Arguments
    /// * `role` - setup, rxmer or pre_eq, supplied by the fixed native UI.
    /// * `path` - Native-selected local regular file, never a URL or provider resource.
    /// # Returns
    /// Updated bounded names and actual advertised IUCs; no source arrays in IPC.
    /// # Errors
    /// Rejects oversized/unsupported/malformed input and wrong roles before replacement.
    pub fn select(
        &mut self,
        role: InputRole,
        path: &Path,
    ) -> Result<serde_json::Value, Diagnostic> {
        self.load_file(path, Some(role))?;
        self.drop_check = None;
        self.summary()
    }

    /// Imports one drop as a transaction, retaining roles omitted from the drop.
    /// # Arguments
    /// * `paths` - One to three local regular files in any order.
    /// * `ignore_retained_bank` - Excludes an already attached, ignored bank. A newly
    ///   dropped bank always participates in a complete candidate's compatibility check.
    /// # Returns
    /// Updated names, advertised IUCs and source compatibility when required inputs exist.
    /// # Errors
    /// Unreadable, malformed, duplicate-role or unsupported files reject the batch.
    pub fn select_files(
        &mut self,
        paths: &[PathBuf],
        ignore_retained_bank: bool,
    ) -> Result<serde_json::Value, Diagnostic> {
        if !(1..=MAX_IUC_INPUT_FILES).contains(&paths.len()) {
            return Err(Diagnostic::new(
                "IucInputs",
                "Drop one to three IUC input files.",
            ));
        }
        let mut candidate = self.clone();
        let mut roles = Vec::with_capacity(paths.len());
        for path in paths {
            let role = candidate.load_file(path, None)?;
            if roles.contains(&role) {
                return Err(Diagnostic::new(
                    "IucDuplicateRole",
                    "Drop only one file for each IUC input role.",
                ));
            }
            roles.push(role);
        }
        candidate.drop_check = Some(match (&candidate.setup, &candidate.rxmer) {
            (Some(setup), Some(_)) => {
                let skip_bank = ignore_retained_bank
                    && candidate.pre_eq.is_some()
                    && !roles.contains(&InputRole::PreEqualization);
                candidate.prepare(setup.modulations.keys().copied().collect(), skip_bank)?;
                if skip_bank {
                    DropCheck::CompatibleWithoutRetainedBank
                } else {
                    DropCheck::Compatible
                }
            }
            _ => DropCheck::AwaitingInputs,
        });
        let summary = candidate.summary()?;
        *self = candidate;
        Ok(summary)
    }

    // Use the same open file and validators for picker and drop. Inspect the PNM
    // signature first so a candidate setup always uses its smaller byte limit.
    fn load_file(
        &mut self,
        path: &Path,
        expected: Option<InputRole>,
    ) -> Result<InputRole, Diagnostic> {
        let io_error = |error| Diagnostic::new("Io", error);
        if !std::fs::metadata(path).map_err(io_error)?.is_file() {
            return Err(Diagnostic::new("IucInputs", "Select a regular input file."));
        }
        let mut source = BufReader::new(File::open(path).map_err(io_error)?);
        let descriptor = source
            .fill_buf()
            .map_err(io_error)?
            .get(..4)
            .and_then(|prefix| prefix.try_into().ok())
            .and_then(identify);
        let role = match descriptor.map(|file| file.kind) {
            Some(PnmFileKind::CmtsUpstreamRxMer) => InputRole::RxMer,
            Some(PnmFileKind::UpstreamPreEqualization) => InputRole::PreEqualization,
            Some(_) => {
                return Err(Diagnostic::new(
                    "IucSource",
                    "Select CMTS RxMER or current Pre-EQ for IUC Performance.",
                ))
            }
            None => InputRole::Setup,
        };
        if expected.is_some_and(|requested| requested != role) {
            return Err(Diagnostic::new(
                "IucSource",
                "This file does not match the selected IUC input role.",
            ));
        }
        let limit = if role == InputRole::Setup {
            MAX_SETUP_BYTES
        } else {
            MAX_INPUT_BYTES
        };
        let mut bytes = Vec::new();
        source
            .take(limit as u64 + 1)
            .read_to_end(&mut bytes)
            .map_err(io_error)?;
        let name = path
            .file_name()
            .unwrap_or_default()
            .to_string_lossy()
            .into_owned();
        match role {
            InputRole::Setup => {
                let setup = IucSetup::from_json(&bytes)?;
                self.setup = Some(Arc::new(SetupSource {
                    name,
                    modulations: setup.modulations()?,
                    bytes,
                }));
            }
            InputRole::RxMer => self.rxmer = Some(Arc::new(Capture::from_bytes(bytes, name)?)),
            InputRole::PreEqualization => {
                self.pre_eq = Some(Arc::new(Capture::from_bytes(bytes, name)?))
            }
        }
        Ok(role)
    }
    /// Projects filenames and profile choices; captures and setup bytes remain native.
    /// # Returns
    /// Bounded source labels with empty/unselected roles represented explicitly.
    /// # Errors
    /// Propagates metadata/JSON formatting failures without exposing source buffers.
    pub fn summary(&self) -> Result<serde_json::Value, Diagnostic> {
        let name = |capture: &Option<Arc<Capture>>| {
            capture
                .as_ref()
                .map(|capture| capture.original_source().0.to_owned())
        };
        serde_json::to_value(InputSummary {
            drop_check: self.drop_check,
            setup: self.setup.as_ref().map(|setup| setup.name.as_str()),
            rxmer: name(&self.rxmer),
            pre_eq: name(&self.pre_eq),
            iucs: self
                .setup
                .as_ref()
                .map(|setup| setup.modulations.keys().copied().collect())
                .unwrap_or_default(),
            modulations: self.setup.as_ref().map(|setup| &setup.modulations),
        })
        .map_err(|error| Diagnostic::new("IucJson", error))
    }
    /// Preflights source association and requested IUCs using original immutable inputs.
    /// # Arguments
    /// * `selected` - Explicit unique advertised IUCs, not inferred assignments.
    /// * `ignore_pre_eq` - Bypasses a retained optional bank for this run only.
    /// # Returns
    /// Independent idle native cases; no file read or execution occurs here.
    /// # Errors
    /// Rejects missing required setup/RxMER and native association/settings errors.
    pub fn prepare(
        &self,
        selected: Vec<IucId>,
        ignore_pre_eq: bool,
    ) -> Result<IucSession, Diagnostic> {
        let setup = self
            .setup
            .as_ref()
            .ok_or_else(|| Diagnostic::new("IucInputs", "Select a simulation setup."))?;
        let rxmer = self
            .rxmer
            .as_ref()
            .ok_or_else(|| Diagnostic::new("IucInputs", "Select a CMTS RxMER capture."))?;
        let mut session = IucSession::prepare(
            &setup.bytes,
            rxmer.clone(),
            if ignore_pre_eq {
                None
            } else {
                self.pre_eq.as_deref()
            },
            selected,
        )?;
        if ignore_pre_eq {
            session.ignored_pre_eq_sha256 = self
                .pre_eq
                .as_ref()
                .map(|capture| format!("{:x}", Sha256::digest(capture.original_source().1)));
        }
        Ok(session)
    }
}
