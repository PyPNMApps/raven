/*
 * Copyright 2026 PNM Viewer contributors
 * SPDX-License-Identifier: GPL-3.0-only
 */
//! Optional simulation adapters; scientific algorithms remain in their engines.
pub mod fec;
#[cfg(feature = "merlin-iuc")]
pub mod iuc;
