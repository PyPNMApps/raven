/*
 * Copyright 2026 RAVEN contributors
 * SPDX-License-Identifier: GPL-3.0-only
 */
//! One running worker and at most one pending request per viewer.
use super::*;
use std::sync::atomic::{AtomicBool, Ordering};
use viewer::measurements::spectrum_analysis::SidAnalysis;

#[derive(Default)]
pub(super) struct Session {
    active: Option<Arc<AtomicBool>>,
    pending: Option<f64>,
    pub(super) result: Option<Arc<SidAnalysis>>,
}
impl Session {
    fn cancel(&mut self) {
        if let Some(flag) = &self.active {
            flag.store(true, Ordering::Release);
        }
        self.pending = None;
        self.result = None;
    }
}
impl Drop for Session {
    fn drop(&mut self) {
        self.cancel();
    }
}

impl bridge::ViewerBackend {
    pub(super) fn clear_sid(mut self: Pin<&mut Self>) {
        self.as_mut().rust_mut().sid.cancel();
        self.set_sid_json(QString::from("{}"));
    }

    /// Discards queued requests and prevents a canceled result from publishing.
    /// # Returns
    /// Immediately, retaining the original chart.
    pub fn cancel_sid(mut self: Pin<&mut Self>) {
        self.as_mut().rust_mut().sid.cancel();
        self.set_sid_json(QString::from(r#"{"status":"canceled"}"#));
    }

    /// Schedules automatic or user-requested experimental analysis.
    /// # Arguments
    /// * `minimum` - Minimum change in dB.
    /// # Returns
    /// Immediately. Only the latest request may publish to Qt.
    pub fn run_sid(mut self: Pin<&mut Self>, minimum: f64) {
        self.as_mut().rust_mut().sid.cancel();
        if !self.rust().spectrum_workspace.supports_sid() {
            self.set_sid_json(QString::from(r#"{"status":"unsupported"}"#));
            return;
        }
        if self.rust().sid.active.is_some() {
            self.as_mut().rust_mut().sid.pending = Some(minimum);
            self.set_sid_json(QString::from(r#"{"status":"pending"}"#));
            return;
        }
        let Some(capture) = self.rust().capture.clone() else {
            return;
        };
        let flag = Arc::new(AtomicBool::new(false));
        self.as_mut().rust_mut().sid.active = Some(flag.clone());
        self.as_mut()
            .set_sid_json(QString::from(r#"{"status":"running"}"#));
        let thread = self.qt_thread();
        let spawned = std::thread::Builder::new()
            .name("qt-fbc-sid".into())
            .spawn(move || {
                let result = capture.analyze_sid_evidence(minimum, &flag);
                let _queued = thread.queue(move |mut backend| {
                    backend.as_mut().rust_mut().sid.active = None;
                    let pending = backend.as_mut().rust_mut().sid.pending.take();
                    if let Some(next) = pending {
                        backend.run_sid(next);
                    } else if !flag.load(Ordering::Acquire) {
                        match result {
                            Ok(report) => {
                                let json = QString::from(report.json());
                                backend.as_mut().rust_mut().sid.result = Some(Arc::new(report));
                                backend.set_sid_json(json);
                            }
                            Err(_) => backend.set_sid_json(QString::from(r#"{"status":"failed"}"#)),
                        }
                    }
                });
            });
        if spawned.is_err() {
            self.as_mut().rust_mut().sid.active = None;
            self.set_sid_json(QString::from(r#"{"status":"failed"}"#));
        }
    }

    /// Exports the same immutable result as the active overlays.
    /// # Arguments
    /// * `url` - New local file.
    /// # Returns
    /// Starts a no-clobber export if a result exists.
    pub fn export_sid(self: Pin<&mut Self>, url: &QUrl) {
        if let Some(report) = self.rust().sid.result.clone() {
            self.export_capture(url, Some(report));
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn replacement_and_teardown_invalidate_active_and_pending_work() {
        let flag = Arc::new(AtomicBool::new(false));
        let mut session = Session {
            active: Some(flag.clone()),
            pending: Some(6.),
            result: None,
        };
        session.cancel();
        assert!(flag.load(Ordering::Acquire));
        assert!(session.pending.is_none());
        assert!(session.active.is_some());
        let next = Arc::new(AtomicBool::new(false));
        session.active = Some(next.clone());
        drop(session);
        assert!(next.load(Ordering::Acquire));
    }
}
