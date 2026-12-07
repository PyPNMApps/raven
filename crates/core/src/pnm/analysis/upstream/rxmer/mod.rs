/*
 * Copyright 2026 PNM Viewer contributors
 * SPDX-License-Identifier: Apache-2.0
 */
//! CMTS upstream probe RxMER analysis and compatible temporal collections.
pub mod aggregate;

// Reuse the established single-capture owner until the governed Phase 7 migration.
pub use crate::pnm::analysis::cmts_upstream_rxmer::{statistics, RxMerStatistics};
