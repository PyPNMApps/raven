/*
 * Copyright 2026 PNM Viewer contributors
 * SPDX-License-Identifier: GPL-3.0-only
 */
//! Independent upstream simulation state; workers call only the public RAVEN/MERLIN adapter.
#[cxx_qt::bridge]
mod bridge {
    unsafe extern "C++" {
        include!("cxx-qt-lib/qstring.h");
        type QString = cxx_qt_lib::QString;
        include!("cxx-qt-lib/qurl.h");
        type QUrl = cxx_qt_lib::QUrl;
        include!("cxx-qt-lib/qlist.h");
        type QList_QUrl = super::FileUrls;
    }
    extern "RustQt" {
        #[qobject]
        #[qml_element]
        #[qproperty(QString, inputs_json)]
        #[qproperty(QString, chart_json)]
        #[qproperty(QString, result_json)]
        #[qproperty(QString, error_message)]
        #[qproperty(bool, busy)]
        #[qproperty(bool, prepared)]
        #[qproperty(bool, running)]
        #[qproperty(bool, stopping)]
        type IucPerformanceBackend = super::IucPerformanceState;
        /// Loads one fixed native input role without running simulation.
        #[qinvokable]
        fn choose_file(self: Pin<&mut IucPerformanceBackend>, role: &QString, url: &QUrl);
        /// Classifies and imports the local files in one drop as a transaction.
        #[qinvokable]
        fn drop_files(
            self: Pin<&mut IucPerformanceBackend>,
            urls: &QList_QUrl,
            ignore_retained_bank: bool,
        );
        /// Preflights selected advertised IUCs and explicit association on a worker.
        #[qinvokable]
        fn prepare(
            self: Pin<&mut IucPerformanceBackend>,
            selected: &QString,
            ignore_pre_eq: bool,
            amount: &QString,
            unit: &QString,
        );
        /// Runs the accepted upstream cases on a worker.
        #[qinvokable]
        fn run(self: Pin<&mut IucPerformanceBackend>);
        /// Cooperatively stops a run or invalidates a pending preparation.
        #[qinvokable]
        fn cancel(self: Pin<&mut IucPerformanceBackend>);
        /// Projects an exact original probe-source range without rerunning FEC.
        #[qinvokable]
        fn show_range(self: Pin<&mut IucPerformanceBackend>, start: u32, count: u32);
        /// Writes full-carrier results/provenance to a new local JSON file.
        #[qinvokable]
        fn export_results(self: Pin<&mut IucPerformanceBackend>, url: &QUrl);
        /// Builds a native offline report from retained authoritative results.
        #[qinvokable]
        fn engineering_report(self: Pin<&mut IucPerformanceBackend>) -> QString;
    }
    impl cxx_qt::Threading for IucPerformanceBackend {}
}
use cxx_qt::{CxxQtType, Threading};
use cxx_qt_lib::{QString, QUrl};
use std::{
    pin::Pin,
    sync::{Arc, Mutex},
};
use viewer::{
    simulation::iuc::{
        engine,
        workspace::{InputRole, Inputs, MAX_IUC_INPUT_FILES},
        IucResults, IucSession, PayloadAmount, PayloadUnit,
    },
    Diagnostic,
};

type FileUrls = cxx_qt_lib::QList<QUrl>;

const MAX_IUC_SELECTION_BYTES: usize = 128;
// Keep the exact decimal text through the QML boundary, including non-byte lengths.
fn payload_request(amount: &str, unit: &str) -> Result<Option<PayloadAmount>, &'static str> {
    if unit == "allocation" && amount.is_empty() {
        return Ok(None);
    }
    let unit = match unit {
        "bits" => PayloadUnit::Bits,
        "bytes" => PayloadUnit::Bytes,
        "KiB" => PayloadUnit::KiB,
        "MiB" => PayloadUnit::MiB,
        _ => return Err("Choose configured grants or a supported payload unit."),
    };
    if amount.len() > 20 || !amount.bytes().all(|digit| digit.is_ascii_digit()) {
        return Err("Enter a positive whole payload amount.");
    }
    let value = amount
        .parse::<u64>()
        .ok()
        .filter(|&value| value > 0)
        .ok_or("Enter a positive whole payload amount within the 64-bit range.")?;
    Ok(Some(PayloadAmount { value, unit }))
}

/// Worker state is independent of downstream settings, reports and cancellation.
pub struct IucPerformanceState {
    inputs_json: QString,
    chart_json: QString,
    result_json: QString,
    error_message: QString,
    busy: bool,
    prepared: bool,
    running: bool,
    stopping: bool,
    inputs: Inputs,
    session: Option<Arc<Mutex<IucSession>>>,
    results: Option<Arc<IucResults>>,
    generation: u64,
    control: engine::RunControl,
}
impl Default for IucPerformanceState {
    /// Creates idle upstream state with no I/O, provider or engine execution.
    /// # Returns
    /// Empty input/result projections and an independent cancellation handle.
    fn default() -> Self {
        Self {
            inputs_json: QString::from("{}"),
            chart_json: QString::from("{}"),
            result_json: QString::from("{}"),
            error_message: QString::default(),
            busy: false,
            prepared: false,
            running: false,
            stopping: false,
            inputs: Inputs::default(),
            session: None,
            results: None,
            generation: 0,
            control: engine::RunControl::new(),
        }
    }
}
impl Drop for IucPerformanceState {
    /// Stops owned upstream processing when its Qt object is destroyed.
    fn drop(&mut self) {
        self.control.cancel();
    }
}
impl bridge::IucPerformanceBackend {
    fn begin(mut self: Pin<&mut Self>) -> u64 {
        let generation = self.rust().generation.wrapping_add(1);
        self.as_mut().rust_mut().generation = generation;
        self.as_mut().set_error_message(QString::default());
        self.set_busy(true);
        generation
    }
    fn fail(mut self: Pin<&mut Self>, message: impl ToString) {
        self.as_mut()
            .set_error_message(QString::from(message.to_string()));
        self.as_mut().set_running(false);
        self.as_mut().set_stopping(false);
        self.set_busy(false);
    }
    /// Loads a fixed upstream role transactionally using the existing local-URL boundary.
    /// # Arguments
    /// * `role` - setup, rxmer or pre_eq; unknown roles reject.
    /// * `url` - Native-selected local regular file, never an HTTP resource.
    /// # Returns
    /// Starts bounded file work; bad replacement preserves prior inputs/results.
    pub fn choose_file(self: Pin<&mut Self>, role: &QString, url: &QUrl) {
        if self.rust().busy {
            return;
        }
        let path = match crate::backend::local_path(url) {
            Ok(value) => value,
            Err(error) => {
                self.fail(error.message);
                return;
            }
        };
        let role = match InputRole::try_from(role.to_string().as_str()) {
            Ok(value) => value,
            Err(error) => {
                self.fail(error.message);
                return;
            }
        };
        self.update_inputs(move |inputs| inputs.select(role, &path));
    }

    /// Accepts a copy of one local file per role from the native desktop.
    /// # Arguments
    /// * `urls` - Bounded native file URLs; role inference runs on the input worker.
    /// * `ignore_retained_bank` - Honors Ignore for a previously attached optional bank.
    /// # Errors
    /// Malformed selections preserve the previously published inputs and results.
    pub fn drop_files(mut self: Pin<&mut Self>, urls: &FileUrls, ignore_retained_bank: bool) {
        if self.rust().busy {
            return;
        }
        if !(1..=MAX_IUC_INPUT_FILES as isize).contains(&urls.len()) {
            self.fail("Drop one to three IUC input files.");
            return;
        }
        match urls
            .iter()
            .map(crate::backend::local_path)
            .collect::<Result<Vec<_>, _>>()
        {
            Ok(paths) => {
                self.update_inputs(move |inputs| inputs.select_files(&paths, ignore_retained_bank))
            }
            Err(error) => self.as_mut().fail(error.message),
        }
    }

    fn update_inputs(
        mut self: Pin<&mut Self>,
        load: impl FnOnce(&mut Inputs) -> Result<serde_json::Value, Diagnostic> + Send + 'static,
    ) {
        let mut inputs = self.rust().inputs.clone();
        let generation = self.as_mut().begin();
        let thread = self.qt_thread();
        let spawn = std::thread::Builder::new()
            .name("iuc-input".into())
            .spawn(move || {
                let result = load(&mut inputs);
                let _ = thread.queue(move |mut backend| {
                    if backend.rust().generation != generation {
                        return;
                    }
                    match result {
                        Ok(summary) => {
                            let mut state = backend.as_mut().rust_mut();
                            state.inputs = inputs;
                            state.session = None;
                            state.results = None;
                            backend
                                .as_mut()
                                .set_inputs_json(QString::from(summary.to_string()));
                            backend.as_mut().set_prepared(false);
                            backend.as_mut().set_chart_json(QString::from("{}"));
                            backend.as_mut().set_result_json(QString::from("{}"));
                            backend.set_busy(false);
                        }
                        Err(error) => backend.fail(error.message),
                    }
                });
            });
        if let Err(error) = spawn {
            self.fail(error);
        }
    }
    /// Preflights every selected upstream IUC without executing transmitter/receiver work.
    /// # Arguments
    /// * `selected` - Bounded JSON array of explicitly selected advertised IDs.
    /// * `ignore_pre_eq` - Per-run bypass; the original optional bank remains attached.
    /// * `amount`, `unit` - Exact per-IUC payload text and unit, or empty text with allocation.
    /// # Returns
    /// Publishes only a successfully associated session and bounded probe chart.
    /// Invalid/superseded candidates cannot replace prior usable state.
    pub fn prepare(
        mut self: Pin<&mut Self>,
        selected: &QString,
        ignore_pre_eq: bool,
        amount: &QString,
        unit: &QString,
    ) {
        if self.rust().busy {
            return;
        }
        let payload = match payload_request(&amount.to_string(), &unit.to_string()) {
            Ok(value) => value,
            Err(error) => {
                self.fail(error);
                return;
            }
        };
        let text = selected.to_string();
        if text.len() > MAX_IUC_SELECTION_BYTES {
            self.fail("Too many IUC selections.");
            return;
        }
        let selection = match serde_json::from_str::<Vec<u8>>(&text) {
            Ok(value) => value,
            Err(_) => {
                self.fail("Select valid advertised IUCs.");
                return;
            }
        };
        let inputs = self.rust().inputs.clone();
        let generation = self.as_mut().begin();
        let thread = self.qt_thread();
        let spawn = std::thread::Builder::new()
            .name("iuc-prepare".into())
            .spawn(move || {
                let result = inputs
                    .prepare(selection, ignore_pre_eq)
                    .and_then(|session| match payload {
                        Some(amount) => session.with_payload(amount),
                        None => Ok(session),
                    })
                    .and_then(|session| {
                        session
                            .performance_chart(0, 0)
                            .map(|chart| (Arc::new(Mutex::new(session)), chart))
                    });
                let _ = thread.queue(move |mut backend| {
                    if backend.rust().generation != generation {
                        return;
                    }
                    match result {
                        Ok((session, chart)) => {
                            let encoded = match serde_json::to_string(&chart) {
                                Ok(value) => value,
                                Err(error) => {
                                    backend.fail(error);
                                    return;
                                }
                            };
                            let mut state = backend.as_mut().rust_mut();
                            state.session = Some(session);
                            state.results = None;
                            backend.as_mut().set_chart_json(QString::from(encoded));
                            backend.as_mut().set_result_json(QString::from("{}"));
                            backend.as_mut().set_prepared(true);
                            backend.set_busy(false);
                        }
                        Err(error) => backend.fail(error.message),
                    }
                });
            });
        if let Err(error) = spawn {
            self.fail(error);
        }
    }
    /// Executes independently prepared IUC cases through the pinned native engine.
    /// # Returns
    /// Starts one worker; actual partial/failed reports remain associated with this generation.
    /// Busy/unprepared calls leave the current session untouched.
    pub fn run(mut self: Pin<&mut Self>) {
        if self.rust().busy || !self.rust().prepared {
            return;
        }
        let Some(session) = self.rust().session.clone() else {
            return;
        };
        self.as_mut().rust_mut().results = None;
        self.as_mut().set_result_json(QString::from("{}"));
        let control = engine::RunControl::new();
        self.as_mut().rust_mut().control = control.clone();
        let generation = self.as_mut().begin();
        self.as_mut().set_running(true);
        let thread = self.qt_thread();
        let spawn = std::thread::Builder::new()
            .name("iuc-performance".into())
            .spawn(move || {
                let result = session
                    .lock()
                    .map_err(|_| {
                        Diagnostic::new("IucSession", "The native IUC session is unavailable.")
                    })
                    .and_then(|mut session| {
                        let results = Arc::new(session.run(&control));
                        let summary = results.summary()?;
                        Ok((results, summary))
                    });
                let _ = thread.queue(move |mut backend| {
                    if backend.rust().generation != generation {
                        return;
                    }
                    match result {
                        Ok((results, summary)) => {
                            backend.as_mut().rust_mut().results = Some(results);
                            backend
                                .as_mut()
                                .set_result_json(QString::from(summary.to_string()));
                            backend.as_mut().set_running(false);
                            backend.as_mut().set_stopping(false);
                            backend.set_busy(false);
                        }
                        Err(error) => backend.fail(error.message),
                    }
                });
            });
        if let Err(error) = spawn {
            self.fail(error);
        }
    }
    /// Stops active processing cooperatively or discards a pending preparation callback.
    /// # Returns
    /// Running work stays busy until its actual partial report arrives. Idle cancellation
    /// invalidates queued generations without clearing the last accepted session.
    pub fn cancel(mut self: Pin<&mut Self>) {
        self.rust().control.cancel();
        if self.rust().running {
            self.set_stopping(true);
        } else {
            self.as_mut().rust_mut().generation = self.rust().generation.wrapping_add(1);
            self.set_busy(false);
        }
    }
    /// Projects the original probe range without touching native execution or counters.
    /// # Arguments
    /// * `start`, `count` - Original source positions; count zero restores full range.
    /// # Returns
    /// Bounded measured input chart; busy/missing sessions remain unchanged.
    pub fn show_range(mut self: Pin<&mut Self>, start: u32, count: u32) {
        if self.rust().busy {
            return;
        }
        let Some(session) = self.rust().session.clone() else {
            return;
        };
        let result = session
            .lock()
            .map_err(|_| Diagnostic::new("IucSession", "The native IUC session is unavailable."))
            .and_then(|session| session.performance_chart(start as usize, count as usize))
            .and_then(|chart| {
                serde_json::to_string(&chart).map_err(|error| Diagnostic::new("IucJson", error))
            });
        match result {
            Ok(value) => self.set_chart_json(QString::from(value)),
            Err(error) => self.as_mut().fail(error.message),
        }
    }
    /// Writes full-carrier results to a new native destination on a worker.
    /// # Arguments
    /// * `url` - User-selected local JSON path; existing files cannot be overwritten.
    /// # Returns
    /// Bounded complete performance/provenance export, or an explicit diagnostic.
    pub fn export_results(mut self: Pin<&mut Self>, url: &QUrl) {
        if self.rust().busy {
            return;
        }
        let Some(results) = self.rust().results.clone() else {
            self.fail("Run selected IUCs before exporting.");
            return;
        };
        let path = match crate::backend::local_path(url) {
            Ok(value) => value,
            Err(error) => {
                self.fail(error.message);
                return;
            }
        };
        let generation = self.as_mut().begin();
        let thread = self.qt_thread();
        let spawn = std::thread::Builder::new()
            .name("iuc-export".into())
            .spawn(move || {
                let result = results.write_json_new(&path);
                let _ = thread.queue(move |backend| {
                    if backend.rust().generation != generation {
                        return;
                    }
                    match result {
                        Ok(()) => backend.set_busy(false),
                        Err(error) => backend.fail(error.message),
                    }
                });
            });
        if let Err(error) = spawn {
            self.fail(error);
        }
    }
    /// Formats retained upstream outcomes with the shared native report renderer.
    /// # Returns
    /// Local report/prepared question only; no credentials or provider request.
    pub fn engineering_report(self: Pin<&mut Self>) -> QString {
        let result = self
            .rust()
            .results
            .as_ref()
            .ok_or_else(|| {
                Diagnostic::new("ReportCapture", "Run selected IUCs before opening Reports.")
            })
            .and_then(|results| {
                viewer::reports::adapter::from_iuc_results(results, self.rust().generation)
            });
        QString::from(match result {
            Ok(value) => value.to_string(),
            Err(error) => serde_json::json!({"error":error}).to_string(),
        })
    }
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn traffic_parser_preserves_whole_values_and_rejects_unknown_units() {
        assert_eq!(payload_request("", "allocation").unwrap(), None);
        assert_eq!(
            payload_request("9007199254740993", "bits")
                .unwrap()
                .unwrap()
                .value,
            9_007_199_254_740_993
        );
        for (text, unit) in [
            ("", "bytes"),
            ("-1", "bits"),
            ("1.5", "KiB"),
            ("0", "MiB"),
            ("1", "allocation"),
            ("1", "MB"),
            ("18446744073709551616", "bits"),
        ] {
            assert!(payload_request(text, unit).is_err());
        }
    }

    #[test]
    fn destroying_upstream_state_cancels_its_own_worker_handle() {
        let state = IucPerformanceState::default();
        let control = state.control.clone();
        let independent = engine::RunControl::new();
        drop(state);
        assert!(control.is_cancelled());
        assert!(!independent.is_cancelled());
    }
}
