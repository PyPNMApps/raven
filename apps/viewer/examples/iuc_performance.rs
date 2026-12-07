/*
 * Copyright 2026 PNM Viewer contributors
 * SPDX-License-Identifier: GPL-3.0-only
 */
//! Explicit synthetic IUC setup over reviewed upstream PNM observations.
use pnm::pnm::parser::{cmts_us_ofdma_rxmer::CmtsUsOfdmaRxMer, parse_limits::ParseLimits};
use std::{fs, path::PathBuf, sync::Arc};
use viewer::{
    simulation::iuc::{engine, IucSession, IucSetup},
    Capture,
};

/// Generates a new local-only setup and executes two independent native IUC cases.
/// # Returns
/// A setup, original fixture references and complete native JSON; no installer or remote action.
/// # Errors
/// Rejects existing/outside-local destinations and reports native admission/execution failures.
fn main() -> Result<(), String> {
    let mut arguments = std::env::args_os().skip(1);
    let requested = PathBuf::from(
        arguments
            .next()
            .ok_or("Supply a NEW output directory under local/")?,
    );
    if arguments.next().is_some() {
        return Err("Only one output directory is accepted".into());
    }
    let root = PathBuf::from(env!("CARGO_MANIFEST_DIR"))
        .join("../..")
        .canonicalize()
        .map_err(|e| e.to_string())?;
    let parent = requested
        .parent()
        .ok_or("Missing output parent")?
        .canonicalize()
        .map_err(|e| e.to_string())?;
    if !parent.starts_with(root.join("local")) {
        return Err("Output must be inside this checkout's local/".into());
    }
    let output = parent.join(requested.file_name().ok_or("Missing output name")?);
    fs::create_dir(&output).map_err(|e| e.to_string())?;
    let basic=engine::BasicOfdmaConfiguration::from_json(br#"{
      "format":"merlin.ofdma","schema_version":1,
      "channel":{"lower_frequency_hz":13700000,"upper_frequency_hz":108700000,"subcarrier_zero_hz":10000000,"subcarrier_spacing_khz":25,"symbols_per_frame":6,"unused_bands":[{"lower_frequency_hz":108500000,"upper_frequency_hz":108700000}]},
      "iuc_profiles":[{"iuc":12,"default_modulation":"256qam","default_pilot_pattern":8},{"iuc":13,"default_modulation":"16qam","default_pilot_pattern":8}],
      "simulation":{"selected_iuc":12,"frames":1}
    }"#).map_err(|e|e.to_string())?;
    let mut configuration = basic.document().clone();
    configuration.simulation.retained_points = 4096;
    configuration.simulation.retained_taps = vec!["TxOutput".into(), "RxEqualized".into()];
    let preset = &mut configuration.presets[0];
    preset.channel.upstream_channel_id = 5;
    preset.assignment.cm_mac = [0, 0xca, 0, 0, 0, 1];
    let foundation = PathBuf::from(pnm_fixtures::UPSTREAM_FOUNDATION_DIRECTORY);
    let bytes = fs::read(foundation.join("rxmer-baseline.bin")).map_err(|e| e.to_string())?;
    let decoded =
        CmtsUsOfdmaRxMer::parse(&bytes, ParseLimits::default()).map_err(|e| e.to_string())?;
    let metadata = decoded.metadata();
    let association=engine::inputs::CaptureAssociation {
        ccap_id_raw:Some(metadata.ccap_id_raw.to_vec()),if_index:Some(metadata.if_index),rpd_id:Some(metadata.rpd_id),rpd_port:Some(metadata.rpd_port),
        cmts_mac:[0,0xca,0,0,0,1],earliest_epoch_seconds:1_800_000_000,latest_epoch_seconds:1_800_000_008,
        adapter_evidence:"Synthetic example only: explicit CM channel 5 to ifIndex 16909060 association and CMTS alias. Use the MERLIN MS-octet-first / Boolean 0/1 model by explicit simulation assumption; this is not normative exporter evidence or a measured IUC assignment.".into(),
    };
    let setup = IucSetup {
        format: "raven.upstream.iuc-setup".into(),
        schema_version: 1,
        configuration,
        association,
    };
    let serialized = serde_json::to_vec_pretty(&setup).map_err(|e| e.to_string())?;
    fs::write(output.join("setup.json"), &serialized).map_err(|e| e.to_string())?;
    let rxmer =
        Arc::new(Capture::from_bytes(bytes, "synthetic-rxmer.bin".into()).map_err(|e| e.message)?);
    let pre_eq = Capture::read(&foundation.join("pre-eq-a-current.bin")).map_err(|e| e.message)?;
    let mut session = IucSession::prepare(&serialized, rxmer, Some(&pre_eq), vec![12, 13])
        .map_err(|e| format!("{}: {}", e.code, e.message))?;
    let result = session.run(&engine::RunControl::new());
    result
        .write_json_new(&output.join("results.json"))
        .map_err(|e| e.message)?;
    println!(
        "{}",
        serde_json::to_string_pretty(&result.summary().map_err(|e| e.message)?)
            .map_err(|e| e.to_string())?
    );
    if result.entries().any(|entry| {
        !matches!(entry.status, Some(engine::RunStatus::Completed)) || entry.error.is_some()
    }) {
        return Err("A native IUC case failed; inspect the retained reports".into());
    }
    Ok(())
}
