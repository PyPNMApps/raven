/*
 * Copyright 2026 PNM Viewer contributors
 * SPDX-License-Identifier: GPL-3.0-only
 */
//! Original input ownership and bounded selection; association remains a native engine operation.
use super::{IucId, IucSession, IucSetup, MAX_SETUP_BYTES};
use crate::{Capture, Diagnostic};
use pnm::pnm::parser::{
    pnm_file::DecodedPnm, pnm_file_type::PnmFileKind, pnm_header::HasPnmHeader,
};
use serde::Serialize;
use sha2::{Digest, Sha256};
use std::{fs::File, io::Read, path::Path, sync::Arc};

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
    iucs: Vec<IucId>,
}
/// Independent upstream selection; replacement is transactional and never runs the engine.
#[derive(Clone, Default)]
pub struct Inputs {
    setup: Option<Arc<SetupSource>>,
    rxmer: Option<Arc<Capture>>,
    pre_eq: Option<Arc<Capture>>,
}
#[derive(Serialize)]
struct InputSummary<'inputs> {
    setup: Option<&'inputs str>,
    rxmer: Option<String>,
    pre_eq: Option<String>,
    iucs: &'inputs [IucId],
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
        if role == InputRole::Setup {
            let metadata = std::fs::metadata(path).map_err(|error| Diagnostic::new("Io", error))?;
            if !metadata.is_file() {
                return Err(Diagnostic::new("IucSetup", "Select a regular setup file."));
            }
            let mut bytes = Vec::new();
            File::open(path)
                .map_err(|error| Diagnostic::new("Io", error))?
                .take(MAX_SETUP_BYTES as u64 + 1)
                .read_to_end(&mut bytes)
                .map_err(|error| Diagnostic::new("Io", error))?;
            let setup = IucSetup::from_json(&bytes)?;
            let source = SetupSource {
                name: path
                    .file_name()
                    .unwrap_or_default()
                    .to_string_lossy()
                    .into_owned(),
                iucs: setup.iucs()?,
                bytes,
            };
            self.setup = Some(Arc::new(source));
        } else {
            let capture = Arc::new(Capture::read(path)?);
            let valid = match (role, capture.decoded()?) {
                (InputRole::RxMer, DecodedPnm::CmtsUpstreamRxMer(_)) => true,
                (InputRole::PreEqualization, DecodedPnm::UpstreamPreEqualization(value)) => {
                    value.pnm_header().descriptor().kind == PnmFileKind::UpstreamPreEqualization
                }
                _ => false,
            };
            if !valid {
                return Err(Diagnostic::new(
                    "IucSource",
                    "Select the requested CMTS RxMER or current Pre-EQ capture.",
                ));
            }
            if role == InputRole::RxMer {
                self.rxmer = Some(capture);
            } else {
                self.pre_eq = Some(capture);
            }
        }
        self.summary()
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
            setup: self.setup.as_ref().map(|setup| setup.name.as_str()),
            rxmer: name(&self.rxmer),
            pre_eq: name(&self.pre_eq),
            iucs: self
                .setup
                .as_ref()
                .map(|setup| setup.iucs.as_slice())
                .unwrap_or(&[]),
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
