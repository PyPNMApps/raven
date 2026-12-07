/*
 * Copyright 2026 PNM Viewer contributors
 * SPDX-License-Identifier: GPL-3.0-only
 */
//! Controlled temporal and incompatible inputs derived from the reviewed upstream baseline.
use super::{write_fixture, CodecDocument, CodecLimits, FixtureRecord, MeasurementFields};
use serde::Serialize;
use sha2::{Digest, Sha256};
use std::{fs, path::Path};

#[derive(Serialize)]
struct CollectionManifest {
    schema_version: u8,
    dataset_id: &'static str,
    source: &'static str,
    baseline_sha256: String,
    generator: &'static str,
    compatible_capture_count: usize,
    expected_usable_captures: usize,
    expected_groups: usize,
    expected_duplicates: usize,
    expected_unsupported_or_malformed_binaries: usize,
    expected_epochs: [u32; 4],
    always_unavailable_source_index: usize,
    final_frame_additional_missing_indices: [usize; 4],
    quarter_db_offsets: [i16; 4],
    files: Vec<FixtureRecord>,
}

/// Generates raw-preserving collection examples using the reviewed native codec.
/// # Arguments
/// * `output` - Newly created local-only directory, validated by the parent entry point.
/// # Returns
/// A manifest plus expanded captures; no archives or original files are modified.
/// # Errors
/// Propagates source/codec/I/O errors; generated partial output is retained on failure.
pub(super) fn generate(output: &Path) -> Result<(), Box<dyn std::error::Error>> {
    let root = Path::new(pnm_fixtures::UPSTREAM_FOUNDATION_DIRECTORY);
    let baseline = fs::read(root.join("rxmer-baseline.bin"))?;
    let original = CodecDocument::from_bytes(&baseline, CodecLimits::default())?;
    let capture_dir = output.join("captures");
    fs::create_dir(&capture_dir)?;
    let epochs = [1_800_000_000, 1_800_000_030, 1_800_000_060, 1_800_000_090];
    let offsets = [0, 1, -1, 2];
    let names = ["z-first.bin", "m-second.bin", "n-third.bin", "a-last.bin"];
    let mut files = Vec::new();
    for index in 0..4 {
        let mut document = original.clone();
        document.header.capture_time = Some(epochs[index]);
        if let MeasurementFields::Cmts(fields) = &mut document.measurement {
            for raw in &mut fields.raw_samples {
                if *raw != 255 {
                    *raw = u8::try_from(i16::from(*raw) + offsets[index])?;
                    assert!(*raw < 255);
                }
            }
            fields.raw_samples[70] = 255;
            if index == 3 {
                for missing in [5, 1000, 2000, 3799] {
                    fields.raw_samples[missing] = 255;
                }
            }
        }
        files.push(write_fixture(&capture_dir,names[index],&document,"Compatible source; header epoch order, quarter-dB offset and explicit missing positions determine expected results")?);
    }
    for (name,different_grid,expected) in [
        ("incompatible-grid.bin",true,"Separate compatible group: first index 149, 3799 carriers; never silently resample into baseline"),
        ("different-ccap.bin",false,"Separate source group: other-synthetic-ccap.invalid; never combine solely by modem/interface"),
    ] {
        let mut document = original.clone();
        document.header.capture_time = Some(if different_grid {
            1_800_000_120
        } else {
            1_800_000_150
        });
        if let MeasurementFields::Cmts(fields) = &mut document.measurement {
            if different_grid {
                fields.first_subcarrier_index = 149;
                fields.raw_samples.remove(0);
            } else {
                fields.ccap_id_raw.fill(0);
                let label = b"other-synthetic-ccap.invalid";
                fields.ccap_id_raw[..label.len()].copy_from_slice(label);
            }
        }
        files.push(write_fixture(&capture_dir,name,&document,expected)?);
    }
    let raw_samples = match &original.measurement {
        MeasurementFields::Cmts(fields) => fields.raw_samples.clone(),
        _ => return Err("Reviewed baseline must be CMTS RxMER".into()),
    };
    let wrong_type = super::document(
        4,
        1,
        1_800_000_000,
        MeasurementFields::RxMer(super::GridSamples {
            grid: super::CarrierGrid {
                channel_id: 5,
                mac_address: [0, 0xca, 0, 0, 0, 1],
                zero_frequency_hz: 631_100_000,
                first_subcarrier_index: 356,
                spacing_khz: 25,
            },
            raw_samples,
        }),
    );
    files.push(write_fixture(
        &capture_dir,
        "wrong-source-pnn4.bin",
        &wrong_type,
        "Unsupported for CMTS collection: downstream PNN4",
    )?);
    let duplicate = fs::read(capture_dir.join(names[0]))?;
    files.push(write_fixture(
        &capture_dir,
        "duplicate-first.bin",
        &CodecDocument::from_bytes(&duplicate, CodecLimits::default())?,
        "Duplicate content; only one observation contributes",
    )?);
    let mut malformed = baseline.clone();
    malformed.pop();
    fs::write(capture_dir.join("truncated-pnn105.bin"), &malformed)?;
    files.push(FixtureRecord {
        path: "truncated-pnn105.bin".into(),
        pnm_type: "PNN105",
        major: 2,
        minor: 0,
        capture_time: 1_800_000_000,
        byte_count: malformed.len(),
        sha256: format!("{:x}", Sha256::digest(&malformed)),
        expected: "Malformed length: skipped with an import diagnostic; never treated as a partial measurement",
    });
    for record in &mut files {
        record.path = format!("captures/{}", record.path);
    }
    let manifest = CollectionManifest {
        schema_version: 1,
        dataset_id: "cmts-rxmer-temporal-v1",
        source: "Synthetic Rust-generated collection, derived from the reviewed upstream-4k-25khz-36db-v1 baseline; no field captures",
        baseline_sha256: format!("{:x}", Sha256::digest(&baseline)),
        generator: "apps/viewer/examples/upstream_fixtures.rs --collection",
        compatible_capture_count: 4,
        expected_usable_captures: 6,
        expected_groups: 3,
        expected_duplicates: 1,
        expected_unsupported_or_malformed_binaries: 2,
        expected_epochs: epochs,
        always_unavailable_source_index: 70,
        final_frame_additional_missing_indices: [5, 1000, 2000, 3799],
        quarter_db_offsets: offsets,
        files,
    };
    fs::write(
        output.join("manifest.json"),
        serde_json::to_string_pretty(&manifest)? + "\n",
    )?;
    println!(
        "Generated synthetic CMTS collection at {}",
        output.display()
    );
    Ok(())
}
